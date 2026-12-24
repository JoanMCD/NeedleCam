"""Gemeinsamer Teil für Windows, Linux und macOS: Kameraerkennung und Bluetooth (bleak)."""
import asyncio, threading, time

DIENST, WERT = "00009900-0000-1000-8000-00805f9b34fb", "00000099-0000-1000-8000-00805f9b34fb"


class KeineOrtung(Exception):
    """Windows gibt Programmen ohne Standortfreigabe keine WLAN-Liste (seit Windows 11 24H2)."""


class WlanAus(Exception):
    """WLAN ist ausgeschaltet (Schalter oder Flugmodus)."""


def ist_kamera(name, mac):
    """Der Name endet auf die letzten drei Bytes der Funkadresse in umgekehrter Reihenfolge (…:11:22:33 -> …332211)."""
    return len(mac) == 12 and name.endswith(mac[10:12] + mac[8:10] + mac[6:8])


class Bluetooth:
    """Weckt das Kamera-WLAN: verbinden und Wert 0099 lesen. bleak läuft in einer eigenen Ereignisschleife."""
    def __init__(self, log):
        self.log, self.gesehen, self.scanner, self.client = log, {}, None, None
        self.wlan, self.staerke = {}, {}      # je Kamera: WLAN-Adresse (= Passwort) und Signal in dBm
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()

    def ruf(self, coro, t):
        f = asyncio.run_coroutine_threadsafe(coro, self.loop)
        try:
            return f.result(t)
        except Exception as e:                # bleak meldet je nach Windows-Version sehr verschiedene Fehler
            f.cancel(); self.log("BT:", repr(e)); return None

    def treffer(self, dev, adv):
        name = adv.local_name or dev.name or ""
        # Herstellerdaten 0x270f: 6 Byte fest, danach die WLAN-Adresse
        mac = bytes(adv.manufacturer_data.get(0x270f, b""))[6:12].hex()
        if ist_kamera(name, mac):
            self.wlan[name], self.staerke[name] = mac, adv.rssi
            self.gesehen[name] = (time.time(), adv.rssi, dev)

    async def _suchen(self, an):
        if an and not self.scanner:
            from bleak import BleakScanner
            s = BleakScanner(self.treffer); await s.start(); self.scanner = s
        elif not an and self.scanner:
            s, self.scanner = self.scanner, None; await s.stop()

    def suchen(self, an):
        if an != bool(self.scanner):
            self.ruf(self._suchen(an), 10)

    def finden(self):
        """{Name: Gerät} der gerade sendenden Kameras, stärkste zuerst"""
        self.suchen(True)
        g = sorted(((r, n) for n, (t, r, _) in list(self.gesehen.items()) if time.time() - t < 6), reverse=True)
        return {n: self.gesehen[n][2] for _, n in g}

    async def _wecken(self, dev):
        from bleak import BleakClient
        for dienste in (None, [DIENST]):      # gezielte Abfrage lehnt die Kamera teils ab, daher nur als Ersatz
            c = BleakClient(dev, services=dienste, timeout=12, winrt={"use_cached_services": False})
            try:
                await c.connect()
                w = c.services.get_characteristic(WERT)
                if w:
                    self.log("BT gelesen:", bytes(await c.read_gatt_char(w)).hex()); self.client = c; return True
                self.log("BT: Wert 0099 fehlt, Dienste:", [s.uuid for s in c.services])
            except Exception as e:
                self.log("BT wecken:", repr(e))
            try:
                await c.disconnect()
            except Exception as e:
                self.log("BT trennen:", repr(e))
        return False

    def wecken(self, dev):
        self.suchen(False); self.zu()
        self.gesehen.clear()
        return bool(self.ruf(self._wecken(dev), 40))

    def zu(self):
        if self.client:
            c, self.client = self.client, None
            self.ruf(c.disconnect(), 8)
