"""Zeigt und schreibt den Lagewinkel der Kamera mit (Kopfbytes 3 bis 6, float32, Grad). NeedleCam muss dafür beendet sein.
Aufruf: python entwicklung/winkel_messen.py ZIELORDNER [Sekunden]     links Rohbild, rechts mit Drehungsausgleich"""
import json, pathlib, struct, sys, time
sys.dont_write_bytecode = True
ORDNER = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ORDNER))
import needlecam as o
from PySide6.QtCore import QLockFile, QObject, Qt, QTimer, Signal
from PySide6.QtGui import QPixmap, QTransform
from PySide6.QtWidgets import QApplication, QGridLayout, QLabel, QWidget

ZIEL = pathlib.Path(sys.argv[1]); ZIEL.mkdir(parents=True, exist_ok=True); DAUER = float(sys.argv[2]) if len(sys.argv) > 2 else 240
o.LOG = None
csv = open(ZIEL / "winkel.csv", "w", buffering=1); csv.write("zeit;bild;winkel;kopf\n")


class Kopf(o.Assembler):
    letzter = b""

    def add(self, d):
        if len(d) >= 24:
            Kopf.letzter = d[:24]
        return super().add(d)


o.Assembler = Kopf


class UI(QObject):
    s_status = Signal(str); s_neu = Signal(str); s_aus = Signal(); s_kabel = Signal(); s_ortung = Signal(); s_akku = Signal(object, bool)
    s_bild = Signal(bytes, float)

    def anzeige(self, n):
        return n or ""

    def bild(self, j):
        k = Kopf.letzter; w = struct.unpack("<f", k[3:7])[0]; jetzt = time.time(); self.n = getattr(self, "n", 0) + 1
        csv.write(f"{jetzt:.3f};{self.n};{w:.2f};{k.hex()}\n")
        if self.n % 8 == 1:
            (ZIEL / f"{self.n:05d}.jpg").write_bytes(j)
        self.s_bild.emit(j, w)


app = QApplication(sys.argv[:1]); o.DATEN.mkdir(parents=True, exist_ok=True); sperre = QLockFile(str(o.DATEN / "laeuft.lock"))
f = QWidget(); f.setWindowTitle("NeedleCam Winkel-Messung"); g = QGridLayout(f); text = QLabel("Bitte NeedleCam schließen."); gross = QLabel(" ")
gross.setStyleSheet("font-size:40px;font-weight:bold"); text.setStyleSheet("font-size:18px"); a, b = QLabel(), QLabel()
for x in (a, b):
    x.setFixedSize(560, 560); x.setAlignment(Qt.AlignmentFlag.AlignCenter); x.setStyleSheet("background:black")
g.addWidget(text, 0, 0, 1, 2); g.addWidget(gross, 1, 0, 1, 2); g.addWidget(QLabel("Rohbild"), 2, 0); g.addWidget(QLabel("mit Ausgleich"), 2, 1)
g.addWidget(a, 3, 0); g.addWidget(b, 3, 1); f.show()
ui = UI(); ui.s_status.connect(text.setText); ende = [None]; netz = [None]


def zeigen(j, w):
    if ende[0] is None:
        ende[0] = time.time() + DAUER
    p = QPixmap(); p.loadFromData(j); p = p.scaledToWidth(448, Qt.TransformationMode.SmoothTransformation)
    a.setPixmap(p); b.setPixmap(p.transformed(QTransform().rotate(-w), Qt.TransformationMode.SmoothTransformation)); gross.setText(f"Winkel {w:7.1f}°      noch {ende[0] - time.time():.0f} s")


def takt():
    if not netz[0]:
        if sperre.tryLock(50):
            from plattform_linux import Plattform
            try:
                c = json.loads((o.DATEN / "einstellungen.json").read_text())
            except OSError:
                c = {}
            netz[0] = o.Net(ui, Plattform(o.log), 100, None, c.get("kameras", [])); netz[0].start()
    elif ende[0] and time.time() > ende[0]:
        f.close()


ui.s_bild.connect(zeigen); u = QTimer(interval=500); u.timeout.connect(takt); u.start(); app.exec()
if netz[0]:
    netz[0].stop.set(); netz[0].join(25)      # stoppt den Stream und stellt das WLAN wieder her
print("fertig", getattr(ui, "n", 0), "Bilder", flush=True)
