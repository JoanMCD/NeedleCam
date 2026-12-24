"""Erzeugt die Bildschirmfotos in bilder/ mit einem gezeichneten Platinenbild. Aufruf im Projektordner:
QT_QPA_PLATFORM=offscreen .venv/bin/python entwicklung/bildschirmfotos.py"""
import io, os, pathlib, random, sys, tempfile, time
sys.dont_write_bytecode = True
ORDNER = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ORDNER))
sys.argv = ["x", "--test", "127.0.0.9"]
from PIL import Image, ImageDraw, ImageFilter
import needlecam as o

def platine(seed, zoom=1.0):
    """Gelötete Bauteile unter der Lupe, 4-fach gezeichnet und verkleinert"""
    z = random.Random(seed); W, H, k = 640, 480, 3; im = Image.new("RGB", (W * k, H * k), "#0d5a3c"); d = ImageDraw.Draw(im)
    R = lambda x, y, b, h, f, r=0: d.rounded_rectangle([int(v * k * zoom) for v in (x, y, x + b, y + h)], int(r * k * zoom), f)
    def bahn(p, b=10):
        d.line([tuple(int(v * k * zoom) for v in q) for q in p], "#187a52", int(b * k * zoom), "curve")
    for i in range(7):
        y = 40 + i * 62 + z.randint(-6, 6); bahn([(0, y), (120 + z.randint(0, 40), y), (190, y + 40), (640, y + 40)])
    def lot(x, y, b, h):
        R(x - 3, y - 3, b + 6, h + 6, "#b98b3c", 5); R(x, y, b, h, "#aeb6bb", 6); R(x + b * .18, y + h * .14, b * .4, h * .22, "#f4f8fa", 3)
    for i in range(8):                        # IC mit Beinchen
        lot(232 + i * 31, 92, 17, 44); lot(232 + i * 31, 300, 17, 44)
        R(235 + i * 31, 122, 11, 30, "#d3d9dc", 2); R(235 + i * 31, 284, 11, 30, "#d3d9dc", 2)
    R(218, 146, 262, 144, "#23272b", 6); R(224, 152, 250, 132, "#2c3136", 5); d.ellipse([int(v * k * zoom) for v in (238, 256, 254, 272)], "#1a1d20")
    f = o_font(int(24 * k * zoom)); d.text((270 * k * zoom, 190 * k * zoom), "NC 0201\n2652", "#9aa3a9", font=f, spacing=8 * k)
    for x, y, t in ((60, 110, "103"), (60, 220, "472"), (60, 330, None), (530, 150, "101"), (530, 270, None)):   # Widerstände, Kondensatoren
        lot(x - 6, y, 24, 46); lot(x + 62, y, 24, 46); R(x + 12, y + 3, 56, 40, "#1d1f22" if t else "#b8946a", 2)
        if t:
            d.text(((x + 21) * k * zoom, (y + 10) * k * zoom), t, "#e8e8e8", font=o_font(int(20 * k * zoom)))
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.7))
    v = Image.new("L", (W, H), 70); ImageDraw.Draw(v).ellipse((-40, -70, 680, 550), fill=255); v = v.filter(ImageFilter.GaussianBlur(70))
    im = Image.composite(im, Image.new("RGB", (W, H), "#04140e"), v)
    return Image.blend(im, Image.effect_noise((W, H), 60).convert("RGB"), .05)

def o_font(n):
    from PIL import ImageFont
    return ImageFont.load_default(size=n)

T = pathlib.Path(tempfile.mkdtemp()); o.LOG = None; o.DATEN, o.FOTOS = T / "d", T / "f"; o.FOTOS.mkdir()
for i in range(6):
    im = platine(i, 1 + i * .22); p = o.FOTOS / f"{i}.jpg"; im.save(p, quality=90); os.utime(p, (1e9 + i, 1e9 + i))
b = io.BytesIO(); platine(9, 1.15).save(b, "JPEG", quality=92)
app = o.QApplication([])
for l in ("de",) + o.uebersetzer.__globals__["SPRACHEN"]:
    o.uebersetzt = o.uebersetzer(l); u = o.UI(None); u.net.stop.set(); u.net.join(3); u.resize(960, 760)
    u.je_kamera["softish-332211"] = {"name": {"de": "Werkbank", "es": "Taller", "fr": "Atelier", "ru": "Мастерская", "pl": "Warsztat"}.get(l, "Workbench")}
    u.net.bekannt[:] = ["softish-332211"]; u.net.wahl = "softish-332211"; u.liste(); app.processEvents()
    u.neu = b.getvalue(); u.zeigen(); u.akku(87, False); u.zeige_status(f"{u.anzeige('softish-332211')}   19 " + o.t("Bilder/s"))
    for _ in range(5):
        app.processEvents(); time.sleep(.02)
    u.grab().save(str(ORDNER / f"bilder/{l}.png"))
    m = u.foto_menue(o.fotos_neueste()[0]); m.ensurePolished(); m.adjustSize(); m.grab().save(str(T / f"m_{l}.png"))
    a = Image.open(ORDNER / f"bilder/{l}.png").convert("RGB"); k = Image.open(T / f"m_{l}.png").convert("RGB")
    r = Image.new("RGB", (k.width + 2, k.height + 2), "#888"); r.paste(k, (1, 1)); y = a.height - 95 - r.height; a.paste(r, (95, y))
    a.convert("P", palette=Image.ADAPTIVE, colors=256).save(ORDNER / f"bilder/{l}.png", optimize=True)
    u.net.pl = type("P", (), {"bt": type("B", (), {"staerke": {"softish-665544": -48}})()})()
    u.neue_kamera("softish-665544"); app.processEvents()
    q = [x for x in u.findChildren(o.QMessageBox) if x.isVisible()][-1]; q.grab().save(str(ORDNER / f"bilder/{l}_neu.png"))
os._exit(0)
