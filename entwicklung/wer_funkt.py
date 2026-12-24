#!/usr/bin/env python3
"""Zeigt, welches Gerät per WLAN mit der Kamera verbunden ist (nur Linux).
Aufruf: sudo python3 wer_funkt.py 08:e8:91:xx:xx:xx wlan0   (WLAN-Adresse der Kamera, eigener WLAN-Adapter)
Hört nur zu, sendet nichts. Der WLAN-Adapter ist etwa eine Minute getrennt, danach wird er wieder verbunden.
Ein Netzwerkkabel bleibt unberührt."""
import collections, os, socket, struct, subprocess, sys, time

if len(sys.argv) != 3:
    sys.exit(__doc__)
KAMERA, DEV = bytes.fromhex(sys.argv[1].replace(":", "")), sys.argv[2]
MON, KANAELE, DAUER = "needlemon0", (6, 1, 11), 50


def signal(d, n):
    """Signalstärke aus dem Radiotap-Kopf oder None"""
    p, worte = 4, []
    while True:
        w = struct.unpack_from("<I", d, p)[0]; worte.append(w); p += 4
        if not w >> 31:
            break
    for bit, (groesse, ausr) in enumerate(((8, 8), (1, 1), (1, 1), (4, 2), (2, 2), (1, 1))):
        if worte[0] >> bit & 1:
            p = (p + ausr - 1) // ausr * ausr
            if bit == 5:
                return struct.unpack_from("b", d, p)[0]
            p += groesse
    return None


def auswerten(d):
    """Paket -> (Gegenstelle, sendet sie?, Datenpaket?, Signal) oder None"""
    if len(d) < 8:
        return None
    n = struct.unpack_from("<H", d, 2)[0]; f = d[n:]
    if len(f) < 16:
        return None
    typ, a1, a2 = f[0] >> 2 & 3, f[4:10], f[10:16]
    if KAMERA not in (a1, a2) or a1 == a2:
        return None
    g = a2 if a1 == KAMERA else a1
    if g[0] & 1:                              # an alle
        return None
    return g, a1 == KAMERA, typ == 2, signal(d, n)


def hersteller(m):
    if m[0] & 2:
        return "zufällige Adresse, typisch für Handy oder Windows"
    try:
        z = open("/usr/lib/udev/hwdb.d/20-OUI.hwdb").read().split(f"OUI:{m[:3].hex().upper()}*", 1)[1]
        return z.split("=", 1)[1].split("\n", 1)[0]
    except (OSError, IndexError):
        return "unbekannt"


def lauf(*a):
    return subprocess.run(a, capture_output=True, text=True)


def main():
    if os.geteuid():
        sys.exit("Bitte mit sudo starten.")
    st = collections.defaultdict(lambda: [0, 0, []]); kam, je_kanal, fehler = 0, collections.Counter(), set()
    try:
        lauf("nmcli", "dev", "set", DEV, "managed", "no"); time.sleep(1)   # sonst holt NetworkManager den Adapter zurück
        r = lauf("iw", "dev", DEV, "interface", "add", MON, "type", "monitor")
        if r.returncode:
            sys.exit("Mithören geht mit diesem Adapter nicht: " + r.stderr)
        lauf("nmcli", "dev", "set", MON, "managed", "no"); lauf("ip", "link", "set", DEV, "down")
        r = lauf("ip", "link", "set", MON, "up")
        if r.returncode:
            sys.exit("Mithören geht nicht: " + r.stderr)
        s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(3)); s.bind((MON, 0)); s.settimeout(0.3)
        print(f"Höre {DAUER} Sekunden zu ...", flush=True)
        ende, i = time.time() + DAUER, 0
        while time.time() < ende:
            r = lauf("iw", "dev", MON, "set", "channel", str(KANAELE[i % 3])); k = KANAELE[i % 3]; i += 1
            if r.returncode:
                fehler.add(f"Kanal {k}: {r.stderr.strip()}")
            bis = time.time() + 4
            while time.time() < bis:
                try:
                    d = s.recv(4096)
                except socket.timeout:
                    continue
                je_kanal[k] += 1; kam += KAMERA in d[:80]
                a = auswerten(d)
                if a:
                    e = st[a[0]]; e[0] += 1; e[1] += a[2]
                    if a[1] and a[3] is not None:
                        e[2].append(a[3])
    finally:
        lauf("iw", "dev", MON, "del"); lauf("nmcli", "dev", "set", DEV, "managed", "yes")
        for _ in range(10):                   # der Dienst braucht etwas, bis er den Adapter wieder kennt
            time.sleep(1)
            if lauf("nmcli", "dev", "connect", DEV).returncode == 0:
                break
        else:
            fehler.add("WLAN nicht wieder verbunden")
    text = [f"Pakete von oder an die Kamera: {kam}, insgesamt je Kanal: {dict(je_kanal)}", *sorted(fehler)]
    for g, (n, dat, sig) in sorted(st.items(), key=lambda x: -x[1][0]):
        text.append(f"{g.hex(':')}  {hersteller(g)}  Pakete {n}, davon Daten {dat}"
                    + (f", Signal {sorted(sig)[len(sig) // 2]} dBm" if sig else ""))
    if not st:
        text.append("Kein Gerät gehört." if kam else "Keine Kamera gehört." if je_kanal else "Mithören hat nicht funktioniert.")
    print("\n".join(text))


if __name__ == "__main__":
    main()
