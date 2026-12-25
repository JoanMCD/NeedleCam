"""Erzeugt die Bildschirmfotos in bilder/ mit den echten Kamerafotos bilder/foto_*.jpg. Aufruf im Projektordner:
QT_QPA_PLATFORM=offscreen .venv/bin/python entwicklung/bildschirmfotos.py"""
import os, pathlib, shutil, sys, tempfile, time
sys.dont_write_bytecode = True
ORDNER = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ORDNER))
sys.argv = ["x", "--test", "127.0.0.9"]
from PIL import Image
import needlecam as o

ECHT = [ORDNER / f"bilder/foto_{n}.jpg" for n in ("darunter_2", "darunter_1", "pins_2", "beschriftung_2", "pins_1", "beschriftung_1")]
T = pathlib.Path(tempfile.mkdtemp()); o.LOG = None; o.DATEN, o.FOTOS = T / "d", T / "f"; o.FOTOS.mkdir()
for i, e in enumerate(ECHT):
    p = o.FOTOS / f"{i}.jpg"; shutil.copy(e, p); os.utime(p, (1e9 + i, 1e9 + i))
app = o.QApplication([])
for l in ("de",) + o.uebersetzer.__globals__["SPRACHEN"]:
    o.uebersetzt = o.uebersetzer(l); u = o.UI(None); u.net.stop.set(); u.net.join(3); u.resize(960, 760)
    u.je_kamera["softish-332211"] = {"name": {"de": "Werkbank", "es": "Taller", "fr": "Atelier", "ru": "Мастерская", "pl": "Warsztat"}.get(l, "Workbench")}
    u.net.bekannt[:] = ["softish-332211"]; u.net.wahl = "softish-332211"; u.liste(); app.processEvents()
    u.neu = ECHT[-1].read_bytes(); u.zeigen(); u.akku(87, False); u.verbunden(True); u.zeige_status(f"{u.anzeige('softish-332211')}   19 " + o.t("Bilder/s"))
    for _ in range(5):
        app.processEvents(); time.sleep(.02)
    u.grab().save(str(ORDNER / f"bilder/{l}.png"))
    m = u.foto_menue(o.fotos_neueste()[0]); m.ensurePolished(); m.adjustSize(); m.grab().save(str(T / f"m_{l}.png"))
    a = Image.open(ORDNER / f"bilder/{l}.png").convert("RGB"); k = Image.open(T / f"m_{l}.png").convert("RGB")
    r = Image.new("RGB", (k.width + 2, k.height + 2), "#888"); r.paste(k, (1, 1)); y = a.height - 95 - r.height; a.paste(r, (95, y))
    a.convert("P", palette=Image.ADAPTIVE, colors=256).save(ORDNER / f"bilder/{l}.png", optimize=True)
    u.einstellungen(); app.processEvents()
    q = [x for x in u.findChildren(o.QDialog) if x.isVisible()][-1]; q.grab().save(str(ORDNER / f"bilder/{l}_einstellungen.png")); q.close(); app.processEvents()
    print(l, "Mindestbreite", u.minimumSizeHint().width())
    u.net.pl = type("P", (), {"bt": type("B", (), {"staerke": {"softish-665544": -48}})()})()
    u.neue_kamera("softish-665544"); app.processEvents()
    q = [x for x in u.findChildren(o.QMessageBox) if x.isVisible()][-1]; q.grab().save(str(ORDNER / f"bilder/{l}_neu.png"))
os._exit(0)
