"""Windows-Teil: WLAN über wlanapi.dll.

Es wird kein WLAN-Profil gespeichert, die Kamera wird mit einem temporären Profil verbunden. Adminrechte sind nicht nötig.
"""
import ctypes, socket, struct, threading, time
from ctypes import byref, c_int32, c_ubyte, c_uint16, c_uint32, c_uint64, c_void_p, c_wchar_p

from plattform import Bluetooth, KeineOrtung, WlanAus, ist_kamera

U32, PTR = c_uint32, c_void_p
VERBUNDEN, GETRENNT = 1, 4                    # WLAN_INTERFACE_STATE
KEIN_ZUGRIFF = 5
FUNK_AUS = 0x80342002                       # ERROR_NDIS_DOT11_POWER_STATE_INVALID


def pruefe(rc):
    if rc == KEIN_ZUGRIFF:
        raise KeineOrtung
    if rc == FUNK_AUS:
        raise WlanAus


class SSID(ctypes.Structure):
    _fields_ = [("len", U32), ("b", c_ubyte * 32)]


class BSS(ctypes.Structure):                  # WLAN_BSS_ENTRY
    _fields_ = [("ssid", SSID), ("phy", U32), ("bssid", c_ubyte * 6), ("typ", U32), ("phytyp", U32), ("rssi", c_int32),
                ("guete", U32), ("reg", c_ubyte), ("beacon", c_uint16), ("ts", c_uint64), ("host_ts", c_uint64),
                ("cap", c_uint16), ("freq", U32), ("n_raten", U32), ("raten", c_uint16 * 126), ("ie_off", U32), ("ie_len", U32)]


class Karte(ctypes.Structure):                # WLAN_INTERFACE_INFO
    _fields_ = [("guid", c_ubyte * 16), ("name", c_uint16 * 256), ("state", U32)]


class ConPar(ctypes.Structure):               # WLAN_CONNECTION_PARAMETERS
    _fields_ = [("modus", U32), ("profil", c_wchar_p), ("ssid", PTR), ("bssids", PTR), ("typ", U32), ("flags", U32)]


class Unicast(ctypes.Structure):              # Anfang von IP_ADAPTER_UNICAST_ADDRESS
    _fields_ = [("len", U32), ("flags", U32), ("next", PTR), ("sa", PTR), ("salen", c_int32)]


class Adapter(ctypes.Structure):              # Anfang von IP_ADAPTER_ADDRESSES
    _fields_ = [("len", U32), ("index", U32), ("next", PTR), ("name", ctypes.c_char_p), ("unicast", PTR), ("anycast", PTR),
                ("multicast", PTR), ("dns", PTR), ("suffix", PTR), ("beschr", PTR), ("freund", PTR), ("mac", c_ubyte * 8),
                ("maclen", U32), ("flags", U32), ("mtu", U32), ("typ", U32), ("oper", U32), ("index6", U32),
                ("zonen", U32 * 16), ("prefix", PTR), ("tx", c_uint64), ("rx", c_uint64), ("wins", PTR), ("gateway", PTR)]


def profil_xml(ssid, psk, wpa2=True):
    auth, enc = ("WPA2PSK", "AES") if wpa2 else ("WPAPSK", "TKIP")
    return ('<?xml version="1.0"?><WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">'
            f'<name>NeedleCam</name><SSIDConfig><SSID><hex>{ssid.encode().hex().upper()}</hex></SSID></SSIDConfig>'
            '<connectionType>ESS</connectionType><connectionMode>manual</connectionMode><MSM><security>'
            f'<authEncryption><authentication>{auth}</authentication><encryption>{enc}</encryption><useOneX>false</useOneX>'
            '</authEncryption><sharedKey><keyType>passPhrase</keyType><protected>false</protected>'
            f'<keyMaterial>{psk}</keyMaterial></sharedKey></security></MSM></WLANProfile>')


def hat_rsn(ies):
    """True, wenn das Netz WPA2 anbietet (Informationselement 48)."""
    i = 0
    while i + 2 <= len(ies):
        if ies[i] == 48:
            return True
        i += 2 + ies[i + 1]
    return False


def guid_text(b):
    a, c, d = struct.unpack("<IHH", b[:8])
    return f"{{{a:08X}-{c:04X}-{d:04X}-{b[8:10].hex().upper()}-{b[10:].hex().upper()}}}"


def bss_liste(adr):
    """WLAN_BSS_LIST im Speicher -> [(Signal, Name, Funkadresse, Zeitstempel, WPA2)]"""
    n, g = U32.from_address(adr + 4).value, []
    for i in range(n):
        p = adr + 8 + i * ctypes.sizeof(BSS)
        e = BSS.from_address(p)
        name = bytes(e.ssid.b[:min(e.ssid.len, 32)]).decode("utf-8", "replace")
        g.append((e.rssi, name, bytes(e.bssid).hex(), e.host_ts, hat_rsn(ctypes.string_at(p + e.ie_off, e.ie_len))))
    return g


ACM = {9: "Verbindung beginnt", 10: "Verbindung abgeschlossen", 11: "Verbindungsversuch gescheitert", 21: "getrennt"}
MSM = {1: "anmelden", 2: "angemeldet", 3: "Schlüssel prüfen", 4: "verbunden", 9: "abmelden", 10: "abgemeldet"}


def meldung(adr):
    """WLAN_NOTIFICATION_DATA -> (Quelle, Text, Grundcode) oder None für Uninteressantes"""
    quelle, code = U32.from_address(adr).value, U32.from_address(adr + 4).value
    text, off = (ACM.get(code), 560) if quelle == 8 else (MSM.get(code), 576) if quelle == 16 else (None, 0)
    n, p = U32.from_address(adr + 24).value, PTR.from_address(adr + 32).value
    return (quelle, text, U32.from_address(p + off).value if p and n >= off + 4 else 0) if text else None


class Wlan:
    def __init__(self, log):
        self.log, self.guid, self.vorher, self.h, self.grund = log, None, None, PTR(), None
        self.api = ctypes.WinDLL("wlanapi"); self.ip = ctypes.WinDLL("iphlpapi")
        f = {"WlanOpenHandle": [U32, PTR, PTR, PTR], "WlanEnumInterfaces": [PTR, PTR, PTR], "WlanFreeMemory": [PTR],
             "WlanScan": [PTR, PTR, PTR, PTR, PTR], "WlanConnect": [PTR, PTR, PTR, PTR], "WlanDisconnect": [PTR, PTR, PTR],
             "WlanRegisterNotification": [PTR, U32, c_int32, PTR, PTR, PTR, PTR], "WlanReasonCodeToString": [U32, U32, PTR, PTR],
             "WlanGetNetworkBssList": [PTR, PTR, PTR, U32, c_int32, PTR, PTR],
             "WlanQueryInterface": [PTR, PTR, U32, PTR, PTR, PTR, PTR]}
        for n, a in f.items():
            getattr(self.api, n).argtypes = a; getattr(self.api, n).restype = U32
        self.ip.GetAdaptersAddresses.argtypes = [U32, U32, PTR, PTR, PTR]; self.ip.GetAdaptersAddresses.restype = U32

    def melden(self, adr, _):
        """Wird von Windows aus einem fremden Thread aufgerufen."""
        try:
            m = meldung(adr)
            if m:
                b = ctypes.create_unicode_buffer(256)
                if m[2]:
                    self.api.WlanReasonCodeToString(m[2], 256, b, None)
                self.log("Windows:", m[1], f"Grund {m[2]:#x} {b.value}" if m[2] else "")
                if m[2] and m[0] == 8:
                    self.grund = b.value or hex(m[2])
        except Exception as e:
            self.log("Meldung:", repr(e))

    def oeffnen(self):
        if not self.h:
            v = U32()
            rc = self.api.WlanOpenHandle(2, None, byref(v), byref(self.h))
            if rc:
                self.log("WlanOpenHandle", rc); return False
            self.ruf = ctypes.WINFUNCTYPE(None, PTR, PTR)(self.melden)       # Referenz halten
            self.log("Meldungen", self.api.WlanRegisterNotification(self.h, 8 | 16, 1, self.ruf, None, None, None))
        return True

    def karten(self):
        """[(GUID-Bytes, Zustand)] der WLAN-Adapter"""
        p = PTR()
        if not self.oeffnen() or self.api.WlanEnumInterfaces(self.h, None, byref(p)) or not p:
            return []
        try:
            n = U32.from_address(p.value).value
            k = [Karte.from_address(p.value + 8 + i * ctypes.sizeof(Karte)) for i in range(n)]
            return [(bytes(x.guid), x.state) for x in k]
        finally:
            self.api.WlanFreeMemory(p)

    def adapter(self):
        """[dict] aller aktiven Netzwerkadapter mit IPv4-Adressen"""
        n = U32(32768)
        for _ in range(3):
            buf = ctypes.create_string_buffer(n.value)
            rc = self.ip.GetAdaptersAddresses(2, 0x80 | 0x2 | 0x4 | 0x8, None, buf, byref(n))   # IPv4, mit Gateways
            if rc != 111:                     # ERROR_BUFFER_OVERFLOW
                break
        g, p = [], ctypes.addressof(buf) if rc == 0 else None
        while p:
            a, ips = Adapter.from_address(p), []
            u = a.unicast
            while u:
                x = Unicast.from_address(u)
                if x.sa and c_uint16.from_address(x.sa).value == 2:
                    ips.append(socket.inet_ntoa(ctypes.string_at(x.sa + 4, 4)))
                u = x.next
            if a.oper == 1:
                g.append({"guid": a.name.decode().upper(), "index": a.index, "typ": a.typ, "ips": ips, "gateway": bool(a.gateway)})
            p = a.next
        return g

    def waehlen(self):
        """Adapter wählen, möglichst einen freien. -> (gefunden, einzige Verbindung?)"""
        k = sorted(((s == VERBUNDEN, g) for g, s in self.karten() if s != 0))
        if not k:
            self.guid = None; return False, False
        belegt, self.guid = k[0]
        ich = guid_text(self.guid)
        return True, belegt and not any(a["gateway"] and a["guid"] != ich for a in self.adapter())

    def zustand(self):
        return next((s for g, s in self.karten() if g == self.guid), 0)

    def scan(self, name=None):
        b = (name or "").encode()
        s = SSID(len(b), (c_ubyte * 32)(*b))
        rc = self.api.WlanScan(self.h, self.guid, byref(s) if b else None, None, None)
        pruefe(rc)
        if rc:
            self.log("WlanScan", hex(rc))

    def liste(self):
        p = PTR()
        rc = self.api.WlanGetNetworkBssList(self.h, self.guid, None, 3, 0, None, byref(p))
        pruefe(rc)
        if rc or not p:
            self.log("WlanGetNetworkBssList", hex(rc)); return []
        try:
            return bss_liste(p.value)
        finally:
            self.api.WlanFreeMemory(p)

    def profilname(self):
        """Name des gerade verbundenen WLAN-Profils"""
        n, p = U32(), PTR()
        rc = self.api.WlanQueryInterface(self.h, self.guid, 7, None, byref(n), byref(p), None)
        if rc or not p:
            return None
        try:
            return ctypes.string_at(p.value + 8, 512).decode("utf-16-le").split("\0")[0]
        finally:
            self.api.WlanFreeMemory(p)

    def warten(self, ziel, sek, stop):
        ende = time.time() + sek
        while time.time() < ende and not stop.wait(0.2):
            if self.zustand() == ziel:
                return True
            if ziel == VERBUNDEN and self.grund:
                return False                  # Windows hat aufgegeben
        return False

    def verbinden(self, ssid, psk, wpa2, stop):
        """-> (eigene Adresse, Schnittstellennummer) oder None"""
        if self.zustand() == VERBUNDEN:
            if self.vorher is None:
                self.vorher = self.profilname(); self.log("vorher:", self.vorher)
            self.api.WlanDisconnect(self.h, self.guid, None); self.warten(GETRENNT, 5, stop)
        xml = profil_xml(ssid, psk, wpa2); self.grund = None
        rc = self.api.WlanConnect(self.h, self.guid, byref(ConPar(1, xml, None, None, 1, 0)), None)
        self.log("WlanConnect", rc, "WPA2" if wpa2 else "WPA")
        if rc or not self.warten(VERBUNDEN, 12, stop):
            self.log("nicht verbunden, Zustand", self.zustand()); return None
        ende, ich = time.time() + 15, guid_text(self.guid)
        while time.time() < ende and not stop.wait(0.2):
            for a in self.adapter():
                ip = next((i for i in a["ips"] if i.startswith("192.168.1.")), None)
                if a["guid"] == ich and ip:
                    return ip, a["index"]
        self.log("keine Adresse von der Kamera")
        return None

    def trennen(self):
        self.api.WlanDisconnect(self.h, self.guid, None)
        if self.vorher:
            self.warten(GETRENNT, 5, threading.Event())
            self.log("altes WLAN", self.api.WlanConnect(self.h, self.guid, byref(ConPar(0, self.vorher, None, None, 1, 0)), None))
            self.vorher = None


class Plattform:
    def __init__(self, log):
        self.wlan, self.bt = Wlan(log), Bluetooth(log)
        self.log, self.index, self.wpa2, self.offen, self.alt, self.karten = log, 0, {}, False, None, None

    def adapter(self):
        """-> (Adapter gefunden, ist er die einzige Netzwerkverbindung?)"""
        r, k = self.wlan.waehlen(), [z for _, z in self.wlan.karten()]
        if k != self.karten:
            self.karten = k; self.log("WLAN-Karten (1 = verbunden, 4 = getrennt):", k, "einzige Verbindung:", r[1])
        return r

    def kameras(self):
        return {(n, m): (ts, w) for _, n, m, ts, w in sorted(self.wlan.liste(), reverse=True) if ist_kamera(n, m)}

    def netze(self, stop, name=None):
        """{Name: Passwort} der Kameras, die gerade senden. name = gezielt nach dieser fragen.
        Windows listet auch schon abgeschaltete. Es zählt, was laut Zeitstempel gerade erst gesehen wurde, vorher fehlte
        oder einen anderen Zeitstempel hat (manche Treiber liefern falsche Zeiten)."""
        if self.alt is None:
            self.alt = self.kameras()
        start = time.time(); self.wlan.scan(name)
        while time.time() - start < 5 and not stop.wait(0.5):
            k, jetzt = self.kameras(), (time.time() + 11644473600) * 1e7
            d = {n: m for (n, m), w in k.items() if self.alt.get((n, m), (None,))[0] != w[0] or w[0] == 0
                 or abs(jetzt - w[0]) < 8e7}
            if d:
                self.wpa2.update({n: w[1] for (n, _), w in k.items()}); self.alt = k
                return d
        self.log("Scan: Netze", len(self.wlan.liste()), "Kameras", k if (k := self.kameras()) else "keine")
        return {}

    def verbinden(self, ssid, psk, stop):
        """-> eigene Adresse im Kameranetz oder None"""
        self.offen = True
        r = self.wlan.verbinden(ssid, psk, self.wpa2.get(ssid, True), stop)
        if not r:
            return None
        self.index = r[1]
        return r[0]

    def binden(self, s):
        """Pakete dieses Sockets nur über den Kamera-Adapter senden (192.168.1.1 gibt es evtl. auch im Heimnetz)."""
        s.setsockopt(socket.IPPROTO_IP, 31, struct.pack("!I", self.index))   # IP_UNICAST_IF

    def trennen(self):
        if self.offen:
            self.offen = False; self.wlan.trennen(); self.alt = None
