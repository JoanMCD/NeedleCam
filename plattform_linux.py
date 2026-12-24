"""Linux-Teil: WLAN über NetworkManager (nmcli, iw), Bluetooth-Suche über bleak, Wecken direkt per ATT.

Die Kamera hat immer 192.168.1.1. Damit das nicht mit dem Heimnetz kollidiert, führt das NetworkManager-Profil "NeedleCam"
(wird selbst angelegt) nur die Pakete dieses Programms über eine eigene Routing-Tabelle zur Kamera.
"""
import os, re, shutil, socket, subprocess, time

import plattform
from plattform import WlanAus, ist_kamera

PROFIL, TABELLE = "NeedleCam", "1921"


def nm(*a, t=30):
    try:
        r = subprocess.run(["nmcli", *a], capture_output=True, text=True, timeout=t, env={**os.environ, "LC_ALL": "C"})
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return 1, "timeout"


def wlan_kameras(o):
    """nmcli-Zeilen SIGNAL:SSID:BSSID -> {SSID: Passwort}, stärkste zuerst. Passwort = Funkadresse ohne Doppelpunkte."""
    g = []
    for z in o.splitlines():
        t = z.replace("\\:", "").split(":")
        if len(t) == 3 and ist_kamera(t[1], t[2].lower()):
            g.append((int(t[0]), t[1], t[2].lower()))
    d = {}
    for _, n, b in sorted(g, reverse=True):
        d.setdefault(n, b)
    return d


class Bluetooth(plattform.Bluetooth):
    def __init__(self, log):
        super().__init__(log); self.sock = None

    def verbunden(self, adresse, versuche=5):
        """Offener ATT-Kanal. Bei schwachem Funk scheitert der Aufbau oft sofort (ENOSYS), deshalb mehrere Versuche."""
        for i in range(versuche):
            s = self.sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_SEQPACKET, socket.BTPROTO_L2CAP)
            try:
                s.bind((socket.BDADDR_ANY, 0, 4, 1)); s.settimeout(6)
                s.connect((adresse, 0, 4, 1)); s.settimeout(3)
                return s
            except OSError as e:
                s.close(); self.sock = None
                if i == versuche - 1:
                    raise
                self.log("BT Versuch", i + 1, repr(e)); time.sleep(0.3)

    def wecken(self, dev):
        """Direkt per ATT, weil BlueZ die Dienste mancher Kameras nicht findet. Verbindung bleibt bis zu() offen."""
        self.suchen(False); self.zu(); self.gesehen.clear()
        try:
            s = self.verbunden(dev.address)

            def frage(d):
                s.send(d)
                while True:
                    r = s.recv(600)
                    if not r:
                        raise OSError("getrennt")
                    if r[0] == 0x02:                         # MTU-Anfrage der Gegenseite
                        s.send(b"\x03\x17\x00")
                    elif r[0] in (0x04, 0x08, 0x0a, 0x10):   # andere Anfragen: nichts vorhanden
                        s.send(bytes([1, r[0]]) + r[1:3] + b"\x0a")
                    elif r[0] not in (0x1b, 0x1d):
                        return r
            h = 1
            while True:
                r = frage(b"\x08" + h.to_bytes(2, "little") + b"\xff\xff\x03\x28")
                if r[0] != 0x09:
                    self.log("BT: Wert 0099 nicht gefunden", r.hex()); return False
                n = r[1]
                for i in range(2, len(r) - n + 1, n):
                    h = int.from_bytes(r[i:i + 2], "little") + 1
                    if n == 7 and r[i + 5:i + 7] == b"\x99\x00":
                        self.log("BT gelesen:", frage(b"\x0a" + r[i + 3:i + 5]).hex()); return True
        except OSError as e:
            self.log("BT wecken:", repr(e)); self.zu()
        return False

    def zu(self):
        if self.sock:
            self.sock.close(); self.sock = None


class Plattform:
    def __init__(self, log):
        self.log, self.bt, self.dev, self.vorher, self.offen = log, Bluetooth(log), None, None, False
        self.iw = shutil.which("iw", path=os.environ.get("PATH", "") + ":/usr/sbin:/sbin")
        fehlt = [p for p, da in (("nmcli (NetworkManager)", shutil.which("nmcli")), ("iw", self.iw)) if not da]
        if fehlt:
            raise RuntimeError(", ".join(fehlt))

    def adapter(self):
        """-> (Adapter gefunden, ist er die einzige Netzwerkverbindung?). Nimmt möglichst einen freien."""
        _, o = nm("-t", "-f", "DEVICE,TYPE,STATE", "dev")
        g = [z.split(":")[:3] for z in o.splitlines() if z.count(":") >= 2]
        w = sorted((z.startswith("connected"), d) for d, t, z in g if t == "wifi" and z not in ("unmanaged", "unavailable"))
        if not w:
            if any(t == "wifi" for _, t, _ in g) and nm("-t", "radio", "wifi")[1].strip() == "disabled":
                raise WlanAus
            return False, False
        belegt, self.dev = w[0]
        return True, belegt and not any(z == "connected" and t in ("ethernet", "wifi") and d != self.dev for d, t, z in g)

    def frische(self, ms):
        """Funkadressen, die der Scan gerade wirklich gesehen hat. NetworkManager listet auch schon abgeschaltete."""
        o = subprocess.run([self.iw, "dev", self.dev, "scan", "dump"], capture_output=True, text=True, timeout=10).stdout
        g = re.findall(r"^BSS ([0-9a-f:]{17}).*?last seen: (\d+) ms ago", o, re.M | re.S)
        return {b.replace(":", "") for b, t in g if int(t) < ms}

    def netze(self, stop, name=None):
        """{Name: Passwort} der Kameras, die gerade senden. name = gezielt nach dieser fragen."""
        start = time.time()
        nm("dev", "wifi", "rescan", "ifname", self.dev, *(("ssid", name) if name else ()))
        while time.time() - start < 4 and not stop.wait(0.5):
            frisch = self.frische((time.time() - start) * 1000)
            _, o = nm("-t", "-f", "SIGNAL,SSID,BSSID", "dev", "wifi", "list", "ifname", self.dev, "--rescan", "no")
            d = {n: b for n, b in wlan_kameras(o).items() if b in frisch}
            if d:
                return d
        return {}

    def profil(self, ssid, psk):
        """NetworkManager-Profil anlegen oder anpassen -> eigene Adresse oder None"""
        eigene = subprocess.run(["ip", "-4", "-o", "addr"], capture_output=True, text=True).stdout
        ip = next(a for a in (f"192.168.1.{i}" for i in range(200, 250)) if f" {a}/" not in eigene)
        werte = ["connection.interface-name", self.dev, "connection.autoconnect", "no", "wifi.ssid", ssid,
                 "wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", psk, "ipv4.method", "manual",
                 "ipv4.addresses", ip + "/32", "ipv4.never-default", "yes", "ipv4.ignore-auto-dns", "yes",
                 "ipv4.routes", f"192.168.1.1/32 table={TABELLE}",
                 "ipv4.routing-rules", f"priority {TABELLE} from {ip} table {TABELLE}", "ipv6.method", "disabled"]
        if nm("con", "show", PROFIL)[0]:
            rc, o = nm("con", "add", "type", "wifi", "con-name", PROFIL, "ifname", self.dev, "ssid", ssid, *werte)
            self.log("Profil angelegt", rc)
        else:
            rc, o = nm("con", "mod", PROFIL, *werte)
        if rc:
            self.log("Profil:", o.strip()); return None
        return ip

    def verbinden(self, ssid, psk, stop):
        """-> eigene Adresse im Kameranetz oder None"""
        ip = self.profil(ssid, psk)
        if not ip:
            return None
        if self.vorher is None:
            _, o = nm("-t", "-f", "UUID,DEVICE,NAME", "con", "show", "--active")
            for z in o.splitlines():
                u, d, n = z.split(":", 2)
                if d == self.dev and n != PROFIL:
                    self.vorher = u
        self.offen = True
        rc, o = nm("--wait", "10", "con", "up", PROFIL, "ifname", self.dev)
        self.log("Verbindung", rc, o.strip())
        return None if rc else ip

    def binden(self, s):
        """Nichts nötig: Die Routing-Regel des Profils gilt für die eigene Adresse."""

    def trennen(self):
        if self.offen:
            self.offen = False
            self.log("trenne", nm("con", "down", PROFIL)[0])
            if self.vorher:
                self.log("altes WLAN", nm("con", "up", self.vorher)[0]); self.vorher = None
