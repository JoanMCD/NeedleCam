"""macOS-Teil: WLAN über networksetup und CoreWLAN, Bluetooth über bleak. An einem echten Mac noch nicht getestet.

macOS verrät Programmen ohne Ortungsfreigabe keine WLAN-Namen. Deshalb kommen Name und Passwort aus dem Bluetooth-Signal
der Kamera (es enthält ihre WLAN-Adresse, und die ist das Passwort).
"""
import re, socket, subprocess, time

from plattform import Bluetooth, WlanAus


def lauf(*a, t=40):
    try:
        r = subprocess.run(a, capture_output=True, text=True, timeout=t)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, repr(e)


def wlan_geraet(o):
    """Ausgabe von networksetup -listallhardwareports -> z. B. en0"""
    m = re.search(r"Hardware Port: (?:Wi-Fi|AirPort)\nDevice: (\S+)", o)
    return m and m.group(1)


class Plattform:
    def __init__(self, log):
        self.log, self.bt, self.offen, self.ssid = log, Bluetooth(log), False, None
        self.dev = wlan_geraet(lauf("networksetup", "-listallhardwareports")[1])

    def adapter(self):
        """-> (Adapter gefunden, ist er die einzige Netzwerkverbindung?)"""
        if not self.dev:
            return False, False
        if lauf("networksetup", "-getairportpower", self.dev)[1].endswith("Off"):
            raise WlanAus
        m = re.search(r"interface: (\S+)", lauf("route", "-n", "get", "default")[1])
        return True, bool(m) and m.group(1) == self.dev

    def sichtbar(self, name):
        """Gezielte Suche. Den Namen liefert macOS evtl. nicht mit, ein Treffer genügt."""
        try:
            from CoreWLAN import CWWiFiClient
            n, fehler = CWWiFiClient.sharedWiFiClient().interface().scanForNetworksWithName_error_(name, None)
            if fehler:
                self.log("WLAN-Suche:", fehler)
            return bool(n)
        except Exception as e:                # je nach macOS-Version verschiedene Fehler
            self.log("WLAN-Suche:", repr(e)); return False

    def netze(self, stop, name=None):
        """{Name: Passwort} der Kameras, deren WLAN gerade da ist"""
        d = {n: p for n, p in list(self.bt.wlan.items()) if name in (None, n) and self.sichtbar(n)}
        stop.wait(2)
        return d

    def verbinden(self, ssid, psk, stop):
        """-> eigene Adresse im Kameranetz oder None"""
        self.offen, self.ssid = True, ssid
        o = lauf("networksetup", "-setairportnetwork", self.dev, ssid, psk)[1]   # meldet Fehler nur als Text
        self.log("Verbindung", o or "ok")
        ende = time.time() + (3 if o else 15)
        while time.time() < ende and not stop.wait(0.3):
            ip = lauf("ipconfig", "getifaddr", self.dev)[1]
            if not o and ip.startswith("192.168.1."):
                return ip
        return None

    def binden(self, s):
        """Pakete nur über den WLAN-Adapter senden (192.168.1.1 gibt es evtl. auch im Heimnetz)."""
        s.setsockopt(socket.IPPROTO_IP, 25, socket.if_nametoindex(self.dev))      # IP_BOUND_IF

    def trennen(self):
        """Kamera vergessen und WLAN neu starten, dann verbindet macOS das gewohnte Netz."""
        if self.offen:
            self.offen = False
            self.log("trenne", lauf("networksetup", "-removepreferredwirelessnetwork", self.dev, self.ssid)[1])
            lauf("networksetup", "-setairportpower", self.dev, "off"); time.sleep(1)
            lauf("networksetup", "-setairportpower", self.dev, "on"); time.sleep(3)
