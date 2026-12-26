#!/usr/bin/env python3
"""NeedleCam: Viewer für WLAN-Nadelkameras (Inspektionskameras) mit Chip Taixin TXW810, WLAN-Name z. B. softish-xxxxxx.
Läuft unter Windows und Linux, macOS ist vorbereitet.

Ablauf: Kamera per Bluetooth wecken, mit ihrem WLAN verbinden, JPEG-Bilder per UDP empfangen.
Es werden nur gesendet: 10 01 Info, 10 03 Licht, 20 01 Start, 20 02 Stopp. Keine Firmware-Befehle.
  python needlecam.py             normal
  python needlecam.py --test IP   ohne WLAN, gegen eine nachgebildete Kamera
"""
import datetime, io, json, os, pathlib, random, select, shutil, signal, socket, struct, subprocess, sys, threading, time
from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageStat
from PySide6.QtCore import QFileSystemWatcher, QFile, QLocale, QLockFile, QMimeData, QPointF, QRectF, QSize, QStandardPaths, Qt, QTimer, QUrl, Signal, qVersion
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QImage, QKeySequence, QPainter, QPixmap, QPolygonF, QShortcut, QTransform
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QGroupBox, QHBoxLayout, QInputDialog, QLabel, QListWidget,
                               QMenu, QMessageBox, QPushButton, QSlider, QToolButton, QVBoxLayout, QWidget)

from plattform import KeineOrtung, WlanAus
from texte import uebersetzer

NAME = "NeedleCam"
ORDNER = pathlib.Path(__file__).resolve().parent

TEST = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--test" else None
CAM = TEST or "192.168.1.1"
ANZAHL = 6            # so viele letzte Fotos zeigt die Leiste
DATEN = pathlib.Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericConfigLocation)) / NAME
FOTOS = pathlib.Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.PicturesLocation)) / NAME
PAUSE = 210           # Sekunden nach „Kamera aus“, dann ist sie aus und das Programm wartet wieder auf sie
LOG, LOG_MAX = ORDNER / "log.txt", 200_000      # Byte, danach fällt die ältere Hälfte weg
logsperre = threading.Lock()
VERSION = "0.5.0"
uebersetzt = uebersetzer((QLocale.system().uiLanguages() or ["en"])[0][:2])     # Sprache des Systems


def t(s, *a):
    s = uebersetzt(s)
    return s.format(*a) if a else s


def log(*a):
    z = " ".join([datetime.datetime.now().strftime("%H:%M:%S"), *map(str, a)])
    if sys.stdout:                            # pythonw hat keine Ausgabe
        print(z, flush=True)
    if LOG:
        with logsperre:
            try:
                if LOG.exists() and LOG.stat().st_size > LOG_MAX:
                    LOG.write_bytes(LOG.read_bytes()[-LOG_MAX // 2:].split(b"\n", 1)[-1])
                with open(LOG, "a", encoding="utf-8") as f:
                    f.write(z + "\n")
            except OSError:                   # Ordner nicht beschreibbar oder Netzlaufwerk weg
                pass


class Jpeg(bytes):
    """Ein Kamerabild mit dem Lagewinkel des Sensors in Grad (None = keiner). Um -winkel gedreht steht es aufrecht."""
    winkel = None


class Glatt:
    """Beruhigt den Lagewinkel. Zeigt die Kamera senkrecht nach unten, springt er: Einzelne Sprünge werden abgewartet."""
    def __init__(self):
        self.wert, self.sprung = None, 0

    def neu(self, w):
        if self.wert is None:
            self.wert = w
        d = (w - self.wert + 180) % 360 - 180          # kürzester Weg
        self.sprung = self.sprung + 1 if abs(d) > 40 else 0
        if self.sprung in (0, 4):                      # vierter Wert in Folge: Die Kamera wurde wirklich schnell gedreht
            self.wert += d * (1 if self.sprung else 0.4 if abs(d) > 2 else 0.15); self.sprung = 0
        return self.wert


class Ruhe:
    """Automatikfoto: meldet, wenn das Bild DAUER Sekunden ruhig war und das Motiv deutlich anders ist als beim letzten Mal.
    Abstand = mittlerer Unterschied, geteilt durch den Kontrast. Gemessen: ruhige Hand meist unter 0.35, anderes Motiv über 0.5."""
    DAUER, TAKT, ANDERS = 3.0, 0.4, 0.5
    RUHIG, UNRUHIG, GRAD = 0.55, 0.35, 8       # Bildgrenze bei ruhigem und bei bewegtem Lagewinkel (senkrecht nach unten springt er auch in Ruhe)

    def __init__(self):
        self.ref, self.foto, self.seit, self.letzt, self.fertig, self.winkel = None, None, 0, 0, False, None
        self.bewegt = False                    # hat sich seit dem Anfang etwas bewegt?

    @staticmethod
    def abstand(a, b):
        return ImageStat.Stat(ImageChops.difference(a, b)).mean[0] / max(8, ImageStat.Stat(a).stddev[0])

    def neu(self, im, zeit, winkel=None):
        if zeit - self.letzt < self.TAKT:
            return False
        if zeit - self.letzt > 2:              # Aussetzer: neu anfangen
            self.ref = None
        self.letzt = zeit; k = im.convert("L").resize((64, 48), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(1))
        m = ImageStat.Stat(k).mean[0]          # Helligkeitsregelung der Kamera soll nicht stören
        k = k.point([max(0, min(255, round(i + 128 - m))) for i in range(256)])
        dreht = None not in (winkel, self.winkel) and abs((winkel - self.winkel + 180) % 360 - 180) > self.GRAD
        if self.ref is None or self.abstand(k, self.ref) > (self.UNRUHIG if dreht else self.RUHIG):
            self.bewegt = self.bewegt or self.ref is not None
            self.ref, self.seit, self.fertig, self.winkel = k, zeit, False, winkel
        if self.fertig or zeit - self.seit < self.DAUER or (self.foto and self.abstand(k, self.foto) < self.ANDERS):
            return False
        self.foto, self.fertig = k, True; return True


class Still:
    """Wie lange liegt die Kamera schon still? Nur nach Lagesensor. Gemessen: liegend unter 2 Grad Schwankung.
    Einzelne Ausreißer zählen nicht. Ohne Sensorwert gilt sie als bewegt."""
    GRAD, FOLGE = 4, 3

    def __init__(self):
        self.ref, self.anders, self.seit = None, 0, time.time()

    def bewegt(self):
        self.ref, self.anders, self.seit = None, 0, time.time()

    def neu(self, w):
        if w is None:
            self.bewegt()
        elif self.ref is None:
            self.ref = w
        else:
            self.anders = self.anders + 1 if abs((w - self.ref + 180) % 360 - 180) > self.GRAD else 0
            if self.anders >= self.FOLGE:
                self.bewegt(); self.ref = w

    def dauer(self):
        return time.time() - self.seit


class Assembler:
    """24-Byte-Kopf: [0] Bildnummer, [1] Teil, [2] Anzahl Teile, [3-6] Lagewinkel (float32, Grad); danach JPEG-Daten."""
    def __init__(self):
        self.frames = {}

    def add(self, d):
        if len(d) <= 24 or d[2] == 0 or d[1] >= d[2]:
            return None
        parts = self.frames.setdefault(d[0], {})
        if d[1] in parts:                      # Bildnummer läuft um: alter Rest
            parts.clear()
        parts[d[1]] = d[24:]
        if len(parts) < d[2]:
            while len(self.frames) > 3:
                self.frames.pop(next(iter(self.frames)))
            return None
        self.frames.pop(d[0])
        b = b"".join(parts[i] for i in sorted(parts))
        i, j = b.find(b"\xff\xd8"), b.rfind(b"\xff\xd9")
        if not 0 <= i < j:
            return None
        bild, w = Jpeg(b[i:j + 2]), struct.unpack("<f", d[3:7])[0]
        if abs(w) < 1e5:                       # zählt evtl. über mehrere Umdrehungen weiter; schließt auch NaN aus
            bild.winkel = w % 360
        return bild


class Net(threading.Thread):
    def __init__(self, ui, pl, led, wahl, bekannt):
        super().__init__(daemon=True)
        self.ui, self.pl, self.led, self.led_neu, self.wahl, self.bekannt = ui, pl, led, True, wahl, bekannt
        self.fremd, self.aktiv, self.local, self.ohne_kabel = set(), None, "", None   # ohne_kabel None = nicht gefragt
        self.stop, self.frames, self.geweckt, self.ortung = threading.Event(), 0, 0, False; self.weckname = None; self.aus = False; self.ohne_wlan = 0
        self.pause, self.pause_bis, self.still, self.aus_nach = None, 0, Still(), 0    # pause: Text, warum getrennt ist; aus_nach: Minuten Stillstand, 0 = nie

    def run(self):
        while not self.stop.is_set():
            if self.pause:                     # nicht suchen und nicht verbinden, sonst bleibt die Kamera an
                if time.time() > self.pause_bis:
                    log("Pause zu Ende"); self.pause = None; self.ui.s_an.emit(False)
                self.stop.wait(0.2); continue
            try:
                if TEST or self.verbinden():
                    self.stream()
            except Exception as e:
                log("Fehler:", repr(e)); self.ui.s_status.emit(t("Fehler: {}", e)); self.stop.wait(3)
            try:
                if self.pl:
                    self.pl.trennen()          # zurück ins normale WLAN
            except Exception as e:
                log("Trennen:", repr(e))
            self.stop.wait(1)
        if self.pl:
            self.pl.bt.suchen(False); self.pl.bt.zu()

    def trennen(self, grund=""):
        """Kamera loslassen. Einen Ausschaltbefehl kennt sie nicht, ohne Verbindung geht sie nach etwa 3 Minuten selbst aus."""
        self.pause_bis = time.time() + PAUSE
        self.pause = (grund + " " + t("Getrennt. Die Kamera schaltet sich in etwa 3 Minuten selbst aus. Weiter geht es mit „Verbinden“ oder von selbst nach 3,5 Minuten.")).strip()

    def waehlen(self, namen):
        """Passende Kamera aus den sichtbaren; neue werden dem Nutzer gemeldet."""
        for n in namen:
            if n not in self.bekannt and n not in self.fremd:
                self.fremd.add(n); log("neue Kamera", n); self.ui.s_neu.emit(n)
        return next((n for n in namen if n in self.bekannt and self.wahl in (None, n)), None)

    def wlan_aus(self):
        self.ui.s_status.emit(t("WLAN ist ausgeschaltet. Bitte einschalten."))
        if not self.aus:
            self.aus = True; self.ui.s_aus.emit()
        self.stop.wait(2); return False

    def verbinden(self):
        self.aktiv = None
        try:
            da, einzige = self.pl.adapter()
        except WlanAus:
            return self.wlan_aus()
        if not da:
            self.ui.s_status.emit(t("Kein WLAN-Adapter gefunden oder WLAN ausgeschaltet.")); self.stop.wait(3); return False
        if einzige and not self.ohne_kabel:
            if self.ohne_kabel is None:
                self.ohne_kabel = False; self.ui.s_kabel.emit()
            self.ui.s_status.emit(t("Kein Netzwerkkabel. Ohne Zustimmung wird das WLAN nicht getrennt.")); return False
        if time.time() - self.geweckt >= 30:
            self.ui.s_status.emit(t("Warte auf {}. Bitte den Taster ca. 2 Sekunden drücken.", self.ui.anzeige(self.wahl) if self.wahl else t("eine Kamera")))
            funk = self.pl.bt.finden()         # sucht im Hintergrund, während das WLAN durchsucht wird
        try:
            netze = self.pl.netze(self.stop, self.weckname if time.time() - self.geweckt < 30 else None)
        except KeineOrtung:
            self.ui.s_status.emit(t("Windows gibt die WLAN-Liste nicht frei (Standortfreigabe fehlt)."))
            if not self.ortung:
                self.ortung = True; self.ui.s_ortung.emit()
            self.stop.wait(3); return False
        except WlanAus:
            return self.wlan_aus()
        self.aus = False
        if self.stop.is_set():
            return False
        ssid = self.waehlen(netze)
        if not ssid:
            if time.time() - self.geweckt < 30:
                self.ui.s_status.emit(t("Kamera geweckt, warte auf ihr WLAN. Ist noch ein Handy oder anderer Rechner mit ihr verbunden?")); return False
            self.pl.bt.zu()
            funk = self.pl.bt.finden(); k = self.waehlen(funk)
            self.ohne_wlan += 1
            if self.ohne_wlan < 2:             # manche Kameras funken von selbst und nehmen nach Bluetooth kein WLAN mehr an
                return False
            if k:
                log("Bluetooth sieht", k); self.ui.s_status.emit(t("{} per Bluetooth gefunden, WLAN wird geweckt …", self.ui.anzeige(k)))
                if self.pl.bt.wecken(funk[k]):
                    self.geweckt, self.weckname = time.time(), k
                else:
                    self.ui.s_status.emit(t("Wecken per Bluetooth fehlgeschlagen, neuer Versuch …")); self.stop.wait(2)
            return False
        self.pl.bt.suchen(False); self.pl.bt.zu(); self.geweckt = self.ohne_wlan = 0
        self.ui.s_status.emit(t("Kamera gefunden, verbinde …")); log("AP gefunden:", ssid)
        self.local = self.pl.verbinden(ssid, netze[ssid], self.stop)
        if not self.local:
            self.ui.s_status.emit(t("Verbindung fehlgeschlagen, neuer Versuch … Die Kamera nimmt nur ein Gerät an. Hilft nichts: andere Apps schließen, Kamera aus- und einschalten.")); return False
        log("verbunden, eigene Adresse", self.local); self.aktiv = ssid
        return True

    def sock(self, base):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 << 20)
        if self.pl:
            self.pl.binden(s)                  # vor bind(), sonst kann es fehlschlagen
        s.bind((self.local, base + random.randrange(500)))
        return s

    def stream(self):
        ctl, vid = self.sock(40000), self.sock(41000)
        asm = Assembler(); letzt = time.time(); n_ctl = n_vid = 0; fps_t, fps_n, info = time.time(), 0, {}
        self.led_neu = True; self.still = Still()

        def send(s, d, p):
            try:
                s.sendto(d, (CAM, p))
            except OSError as e:
                log("send:", e)
        self.ui.s_status.emit(t("Verbunden, warte auf Bild …"))
        self.ui.s_an.emit(True)
        try:
            while not self.stop.is_set() and not self.pause:
                jetzt = time.time(); rest = self.aus_nach * 60 - self.still.dauer() if self.aus_nach else 999
                if rest <= 0:
                    self.trennen(t("Die Kamera lag {} Minuten still.", self.aus_nach)); break
                if self.aktiv and (self.wahl not in (None, self.aktiv) or self.aktiv not in self.bekannt):
                    log("wechsle zu", self.wahl or "automatisch"); break
                if jetzt >= n_ctl:
                    send(ctl, b"\x10\x01", 61500); n_ctl = jetzt + 2
                if jetzt >= n_vid and jetzt - letzt > 0.4:
                    send(vid, b"\x20\x01", 61501); n_vid = jetzt + 0.5
                if self.led_neu and info:
                    self.led_neu = False
                    send(ctl, b"\x10\x03" + int(self.led).to_bytes(2, "little"), 61500)
                for s in select.select([ctl, vid], [], [], 0.1)[0]:
                    try:
                        d, a = s.recvfrom(65535)
                    except OSError as e:       # Windows meldet hier auch "Port nicht erreichbar"
                        log("recv:", e); time.sleep(0.05); continue
                    if a[0] != CAM:
                        continue
                    if s is ctl:
                        if d[:1] == b"\x01":
                            try:
                                neu = json.loads(d[1:].split(b"\0")[0])
                                if not info:
                                    log("Info:", neu)
                                info = neu
                                self.ui.s_akku.emit(info.get("battery_percentage"), bool(info.get("battery_charging")))
                            except ValueError:
                                log("Info unlesbar", d[:40])
                        continue
                    letzt = time.time()
                    j = asm.add(d)
                    if j:
                        if not self.frames:
                            log("erstes Bild", len(j), "Byte")
                        self.frames += 1; fps_n += 1; self.still.neu(j.winkel); self.ui.bild(j)
                if jetzt - fps_t >= 2:
                    if rest < 30:
                        self.ui.s_status.emit(t("Die Kamera liegt still und wird gleich getrennt. Zum Weitermachen kurz bewegen."))
                    elif fps_n:
                        self.ui.s_status.emit(f"{self.ui.anzeige(self.aktiv or info.get('ssid', ''))}   {fps_n / (jetzt - fps_t):.0f} " + t("Bilder/s"))
                    fps_t, fps_n = jetzt, 0
                if jetzt - letzt > 8:
                    log("kein Bild mehr"); self.ui.s_status.emit(t("Kamera antwortet nicht mehr.")); break
            for _ in range(2):
                send(ctl, b"\x10\x03\x00\x00", 61500); send(vid, b"\x20\x02", 61501)      # Licht aus, Video aus
        finally:
            ctl.close(); vid.close(); self.ui.s_akku.emit(None, False); self.ui.s_an.emit(False)


def qbild(im):
    im = im.convert("RGB")
    return QImage(im.tobytes(), im.width, im.height, im.width * 3, QImage.Format.Format_RGB888).copy()


def fotos_neueste():
    """Fotos nach Aufnahmezeit, neuestes zuerst (nicht nach Name, der kann geändert sein)"""
    def zeit(f):
        try:
            return f.stat().st_mtime_ns
        except OSError:                       # gerade gelöscht
            return 0
    return sorted(FOTOS.glob("*.jpg"), key=zeit, reverse=True)


class Bild(QWidget):
    """Livebild. Einfacher Klick = Foto (Bild vom Moment des Klicks), Doppelklick = Vollbild.
    Ist foto gesetzt, zeigt es dieses gespeicherte Foto statt des Livebilds. Klick = zurück."""
    def __init__(self, ui):
        super().__init__(); self.ui, self.img, self.winkel, self.taster, self.blitz, self.merk = ui, None, None, None, False, None
        self.foto, self.foto_text = None, ""
        self.setMinimumSize(320, 240)
        self.t = QTimer(self, singleShot=True); self.t.timeout.connect(lambda: ui.sichern(*self.merk) if self.merk else ui.ansicht_ende())

    def paintEvent(self, _):
        p = QPainter(self); p.fillRect(self.rect(), Qt.GlobalColor.black)
        if self.foto:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            g = self.foto.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
            p.drawImage(QRectF((self.width() - g.width()) / 2, (self.height() - g.height()) / 2, g.width(), g.height()), self.foto)
            z = QRectF(p.fontMetrics().boundingRect(self.foto_text)).adjusted(-8, -5, 8, 5); z.moveTo(8, 8)
            p.fillRect(z, QColor(0, 0, 0, 170)); p.setPen(QColor("white")); p.drawText(z, Qt.AlignmentFlag.AlignCenter, self.foto_text)
        elif self.img:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            if self.winkel is not None:        # Drehungsausgleich: feste Größe, damit das Bild beim Drehen nicht pumpt
                b, h = self.img.width(), self.img.height(); k = min(self.width(), self.height()) / max(b, h)
                p.save(); p.translate(self.width() / 2, self.height() / 2); p.rotate(-self.winkel); p.scale(k, k)
                p.drawImage(QRectF(-b / 2, -h / 2, b, h), self.img); p.restore()
                r = QRectF(self.rect())
            else:
                g = self.img.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
                r = QRectF((self.width() - g.width()) / 2, (self.height() - g.height()) / 2, g.width(), g.height())
                p.drawImage(r, self.img)
            if self.taster is not None:
                self.zeiger(p)
            if self.blitz:
                pen = p.pen(); pen.setColor(QColor("white")); pen.setWidth(12); p.setPen(pen); p.drawRect(r)

    def zeiger(self, p):
        """Kleiner Lagezeiger oben rechts: Der Pfeil zeigt, wohin der Taster der Kamera zeigt (von hinten gesehen)."""
        p.save(); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.translate(self.width() - 46, 46)
        p.setPen(QColor(255, 255, 255, 160)); p.setBrush(QColor(0, 0, 0, 130)); p.drawEllipse(QPointF(0, 0), 34, 34)
        p.rotate(self.taster); p.setPen(Qt.PenStyle.NoPen)          # zwei Hälften, hell und dunkel, wirken räumlich
        for x, f in ((-13, "#ffb347"), (13, "#c96a00")):
            p.setBrush(QColor(f)); p.drawPolygon(QPolygonF([QPointF(0, -28), QPointF(x, 18), QPointF(0, 9)]))
        p.restore()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and not self.t.isActive():
            self.merk = None if self.foto else (self.ui.jpeg, self.ui.bild_t, self.ui.bild_d); self.t.start(QApplication.doubleClickInterval() + 50)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.t.stop(); self.ui.vollbild()


class UI(QWidget):
    s_status, s_neu, s_kabel, s_ortung, s_bild = Signal(str), Signal(str), Signal(), Signal(), Signal()
    s_akku, s_aus, s_an = Signal(object, bool), Signal(), Signal(bool)

    def __init__(self, pl):
        super().__init__(); self.setWindowTitle(NAME); self.resize(960, 760)
        try:
            c = json.loads((DATEN / "einstellungen.json").read_text("utf-8"))
        except (OSError, ValueError):
            c = {}
        self.jpeg, self.neu, self.bild_t, self.bild_d, self.glatt = None, None, 0, 0, Glatt()   # bild_d: Drehung des gezeigten Bilds
        self.je_kamera = c.get("je_kamera", {n: {"dreh": c.get("dreh", 0)} for n in c.get("kameras", [])})
        self.ton, self.ausgleich = c.get("ton", True), c.get("ausgleich", False)
        self.ansicht, self.ansicht_ruhe = None, None              # gespeichertes Foto im großen Bild
        self.lage, self.ruhe = c.get("lage", False), None         # ruhe: Automatikfoto, nach dem Start immer aus
        self.net = Net(self, pl, c.get("led", 100), c.get("wahl"), c.get("kameras", []))
        self.net.aus_nach = c.get("aus_nach", 0)
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(4)
        self.area = Bild(self); v.addWidget(self.area, 1)
        self.leiste = QWidget(); self.fotos = QHBoxLayout(self.leiste); self.fotos.setContentsMargins(6, 0, 6, 0)
        self.fotos.setAlignment(Qt.AlignmentFlag.AlignLeft); v.addWidget(self.leiste)
        self.bar = QWidget(); h = QHBoxLayout(self.bar); h.setContentsMargins(6, 0, 6, 0); v.addWidget(self.bar)
        self.knoepfe = {}
        for x, f in (("Foto (Leertaste)", self.foto), ("Verzeichnis öffnen", self.verzeichnis), ("Drehen", self.drehen), ("Vollbild", self.vollbild)):
            b = QPushButton(t(x)); b.setFocusPolicy(Qt.FocusPolicy.NoFocus); b.clicked.connect(lambda _=False, f=f: f()); h.addWidget(b); self.knoepfe[x] = b
        self.combo = QComboBox(); self.combo.setFocusPolicy(Qt.FocusPolicy.NoFocus); self.liste()
        self.combo.activated.connect(self.wechseln); h.addWidget(self.combo)
        b = self.an_aus = QPushButton(t("Kamera aus")); b.setFocusPolicy(Qt.FocusPolicy.NoFocus); b.setEnabled(False)
        b.setToolTip(t("Trennt die Kamera. Sie schaltet sich dann in etwa 3 Minuten selbst aus.")); b.clicked.connect(lambda: self.schalten()); h.addWidget(b)
        self.akku_lab = QLabel(t("Akku –")); h.addWidget(self.akku_lab)
        h.addWidget(QLabel(t("Licht")))
        s = self.regler = QSlider(Qt.Orientation.Horizontal); s.setFocusPolicy(Qt.FocusPolicy.NoFocus); s.setRange(0, 100)
        s.setFixedWidth(150); s.setValue(self.net.led); s.valueChanged.connect(self.licht); h.addWidget(s)
        self.menue = QMenu(self); self.menue.aboutToShow.connect(self.menue_fuellen)
        b = QPushButton("☰"); b.setFocusPolicy(Qt.FocusPolicy.NoFocus); b.setMenu(self.menue); h.addWidget(b)
        h.addStretch(1)
        self.lab = QLabel(""); self.lab.setWordWrap(True); self.lab.setContentsMargins(8, 0, 8, 6); v.addWidget(self.lab)
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, self.foto)
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, self.esc)
        self.s_status.connect(self.zeige_status); self.letzter = ""; self.s_neu.connect(self.neue_kamera); self.s_bild.connect(self.zeigen)
        self.s_kabel.connect(self.frage_kabel); self.s_ortung.connect(self.frage_ortung)
        self.s_akku.connect(self.akku); self.s_aus.connect(self.frage_wlan); self.s_an.connect(self.verbunden)
        FOTOS.mkdir(parents=True, exist_ok=True)
        self.laden = QTimer(self, singleShot=True, interval=300); self.laden.timeout.connect(self.fotos_zeigen)
        self.wache = QFileSystemWatcher([str(FOTOS)], self); self.wache.directoryChanged.connect(lambda _: self.laden.start())
        self.warte = QTimer(self, interval=100); self.warte.timeout.connect(self.beenden)
        self.fotos_zeigen(); self.show(); self.net.start()

    def von(self, n=None):
        """Eigene Einstellungen (dreh, name) einer Kamera, ohne Angabe die der verbundenen"""
        return self.je_kamera.setdefault(n or self.net.aktiv or "", {})

    @property
    def dreh_name(self):
        """Mit Drehungsausgleich gilt eine eigene Drehung von Hand, zusätzlich zum Sensor"""
        return "dreh_ausgleich" if self.ausgleich else "dreh"

    @property
    def dreh(self):
        return self.von().get(self.dreh_name, 0)

    def anzeige(self, n):
        """Vom Nutzer vergebener Name, sonst der WLAN-Name"""
        return self.je_kamera.get(n, {}).get("name") or n

    def liste(self):
        self.combo.clear(); self.combo.addItem(t("Automatisch"), None)
        for n in self.net.bekannt:
            self.combo.addItem(self.anzeige(n), n)
        i = self.combo.findData(self.net.wahl) if self.net.wahl else 0
        if i < 0:
            self.net.wahl, i = None, 0
        self.combo.setCurrentIndex(i)

    def wechseln(self, _):
        self.net.wahl = self.combo.currentData(); self.speichern()
        if self.net.pause:                     # Kamera gewählt = wieder verbinden
            self.schalten()

    def schalten(self):
        """Knopf „Kamera aus“ / „Verbinden“"""
        if self.net.pause:
            self.net.pause = None; self.an_aus.setText(t("Kamera aus")); self.an_aus.setEnabled(False)
        else:
            self.an_aus.setEnabled(False); self.net.trennen()

    def verbunden(self, an):
        """Verbindung zur Kamera steht (an) oder ist zu Ende"""
        pause = not an and self.net.pause
        self.an_aus.setText(t("Verbinden") if pause else t("Kamera aus")); self.an_aus.setEnabled(bool(an or pause))
        if pause:
            self.neu = self.area.img = self.area.taster = None; self.area.update(); self.zeige_status(pause)

    def frage(self, titel, text, ja):
        m = QMessageBox(QMessageBox.Icon.Question, NAME, titel, parent=self); m.setInformativeText(text)
        j = m.addButton(t("Ja"), QMessageBox.ButtonRole.YesRole); m.addButton(t("Nein"), QMessageBox.ButtonRole.NoRole)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.buttonClicked.connect(lambda b: ja() if b is j else None); m.open()

    def neue_kamera(self, n):
        def ja():
            self.net.bekannt.append(n); self.von(n).setdefault("dreh", 270); self.liste(); self.speichern()    # 270: Taster oben = Bild aufrecht
        text = t("Hast du gerade deine Kamera eingeschaltet? Dann ist sie das. Den Namen musst du nicht kennen, er steht nicht auf dem Gerät.")
        dbm = self.net.pl.bt.staerke.get(n) if self.net.pl else None
        if dbm is not None:
            text += "\n\n" + (t("Signal: stark, sie liegt ganz in der Nähe.") if dbm > -60 else t("Signal: mittel.") if dbm > -80 else
                               t("Signal: schwach, sie ist weiter weg. Vielleicht gehört sie jemand anderem."))
        text += "\n\n" + t("Bei Ja wird sie verbunden und gemerkt. Unter ☰ Einstellungen kannst du ihr einen Namen geben oder sie wieder vergessen.")
        self.frage(t("Neue Kamera gefunden: {}", n), text, ja)

    def menue_fuellen(self):
        m = self.menue; m.clear()
        a = m.addAction(t("Automatikfoto, wenn das Bild 3 Sekunden ruhig ist")); a.setCheckable(True); a.setChecked(bool(self.ruhe)); a.toggled.connect(self.automatik)
        m.addAction(t("Einstellungen …"), self.einstellungen)
        m.addSeparator(); m.addAction(t("Über NeedleCam …"), self.info)

    def einstellungen(self):
        """Alle Einstellungen auf einer Seite. Sie gelten sofort, es gibt kein Übernehmen."""
        d = QDialog(self); d.setWindowTitle(t("Einstellungen …").rstrip(" …")); d.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); v = QVBoxLayout(d)

        def gruppe(titel):
            g = QGroupBox(titel); v.addWidget(g); return QVBoxLayout(g)

        def haken(wo, text, an, f):
            c = QCheckBox(text); c.setChecked(an); c.toggled.connect(f); wo.addWidget(c)
        g = gruppe(t("Bild und Foto"))
        haken(g, t("Drehungsausgleich (Lagesensor)"), self.ausgleich, self.ausgleich_schalten)
        haken(g, t("Lagezeiger (Stellung des Tasters)"), self.lage, self.lage_schalten)
        haken(g, t("Ton beim Foto"), self.ton, self.ton_schalten)
        g = gruppe(t("Kamera ausschalten, wenn sie still liegt")); c = QComboBox(); g.addWidget(c)
        for m in sorted({0, 2, 3, 5, 10, 15, 30, self.net.aus_nach}):
            c.addItem(t("nach {} Minuten", m) if m else t("nie"), m)
        c.setCurrentIndex(c.findData(self.net.aus_nach)); c.activated.connect(lambda _: self.aus_nach_setzen(c.currentData()))
        x = QLabel(t("Der Lagesensor erkennt, ob die Kamera bewegt wird. Fotos, Licht und Drehen zählen auch als Benutzung. In einer Halterung besser „nie“ wählen.")); x.setWordWrap(True); g.addWidget(x)
        g = gruppe(t("Meine Kameras")); li = QListWidget(); li.setMaximumHeight(110); g.addWidget(li); z = QHBoxLayout(); g.addLayout(z); kn = []

        def fuellen():
            li.clear()
            for n in self.net.bekannt:
                li.addItem(self.anzeige(n) + (f"  ({n})" if self.anzeige(n) != n else "")); li.item(li.count() - 1).setData(Qt.ItemDataRole.UserRole, n)
            li.setCurrentRow(0)
            for b in kn:
                b.setEnabled(li.count() > 0)
        for text, f in ((t("Kamera benennen …"), self.kamera_benennen), (t("Kamera vergessen"), self.kamera_vergessen)):
            b = QPushButton(text); b.setAutoDefault(False); z.addWidget(b); kn.append(b)
            b.clicked.connect(lambda _=False, f=f: li.currentItem() and (f(li.currentItem().data(Qt.ItemDataRole.UserRole)), fuellen()))
        fuellen()
        k = QDialogButtonBox(); k.addButton(t("Schließen"), QDialogButtonBox.ButtonRole.RejectRole); k.rejected.connect(d.close); v.addWidget(k)
        d.setMinimumWidth(460); d.open()

    def aus_nach_setzen(self, minuten):
        self.net.still.bewegt(); self.net.aus_nach = minuten; self.speichern()

    def info(self):
        """Info-Dialog mit Version und Lizenz"""
        m = QMessageBox(self); m.setWindowTitle(t("Über NeedleCam …").rstrip(" …"))
        m.setIconPixmap(QPixmap(str(ORDNER / "icon.png")).scaled(96, 96, mode=Qt.TransformationMode.SmoothTransformation))
        m.setText(f"<h3>NeedleCam {VERSION}</h3>")
        m.setInformativeText("\n\n".join((
            t("Viewer für WLAN-Nadelkameras zur technischen Inspektion. Kein Medizinprodukt."),
            t("Kostenlos für private und andere nicht gewerbliche Nutzung. Gewerbliche Nutzung ist nicht erlaubt.")
            + "\n" + t("Lizenz: {}", "PolyForm Noncommercial 1.0.0"),
            f"Python {sys.version.split()[0]}, Qt {qVersion()} (LGPL), Pillow, bleak")))
        b = m.addButton(t("Lizenz anzeigen"), QMessageBox.ButtonRole.ActionRole); m.setEscapeButton(m.addButton(QMessageBox.StandardButton.Ok))    # sonst gehen (x) und Esc nicht
        b.clicked.connect(lambda: self.oeffnen(ORDNER / "LICENSE.md"))
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose); m.open()

    def kamera_benennen(self, n):
        neu, ok = QInputDialog.getText(self, NAME, t("Name für {}:", n), text=self.anzeige(n))
        if ok:
            self.von(n)["name"] = neu.strip(); self.liste(); self.speichern()

    def kamera_vergessen(self, n):
        self.net.fremd.add(n); self.net.bekannt.remove(n); self.je_kamera.pop(n, None)     # fragt erst nach Neustart wieder
        if self.net.wahl == n:
            self.net.wahl = None
        self.liste(); self.speichern()

    def ton_schalten(self, an):
        self.ton = an; self.speichern()

    def ausgleich_schalten(self, an):
        self.ausgleich, self.glatt = an, Glatt(); self.speichern()

    def lage_schalten(self, an):
        self.lage = an; self.speichern()

    def automatik(self, an):
        self.ruhe = Ruhe() if an else None
        self.knoepfe["Foto (Leertaste)"].setText(t("Foto (Automatik an)") if an else t("Foto (Leertaste)"))

    def frage_kabel(self):
        self.frage(t("WLAN für die Kamera benutzen?"), t("Dieser Rechner ist nur über WLAN verbunden. Solange das Kamerabild läuft, ist er nicht im Internet und nicht im Heimnetz. Danach wird das WLAN wieder verbunden."),
                   lambda: setattr(self.net, "ohne_kabel", True))

    def frage_ortung(self):
        self.frage(t("Windows-Einstellungen öffnen?"), t("Windows zeigt Programmen die WLAN-Liste nur mit Standortfreigabe. Bitte dort „Standortdienste“ und „Desktop-Apps den Zugriff auf den Standort erlauben“ einschalten. Der Standort selbst wird nicht benutzt."),
                   lambda: QDesktopServices.openUrl(QUrl("ms-settings:privacy-location")))

    def zeige_status(self, s):
        self.lab.setText(s)
        if s != self.letzter and t("Bilder/s") not in s:
            self.letzter = s; log("Status:", s)

    def akku(self, prozent, laden):
        """Akkustand hinter der Kameraliste, ab 20 % rot."""
        self.akku_lab.setText(t("Akku –") if prozent is None else t("Akku {} %", int(prozent)) + (" ⚡" if laden else ""))
        self.akku_lab.setStyleSheet("color: #d00000; font-weight: bold" if prozent is not None and prozent <= 20 and not laden else "")

    def frage_wlan(self):
        if sys.platform != "win32":
            return                             # unter Linux reicht der Hinweis in der Statuszeile
        self.frage(t("WLAN ist ausgeschaltet"), t("Die Kamera wird über WLAN verbunden. Windows-Einstellungen öffnen, um es einzuschalten?"),
                   lambda: QDesktopServices.openUrl(QUrl("ms-settings:network-wifi")))

    def bild(self, j):
        """Aus dem Netz-Thread: immer nur das neueste Bild zeigen."""
        leer, self.neu = self.neu is None, j
        if leer:
            self.s_bild.emit()

    def zeigen(self):
        j, self.neu = self.neu, None
        try:
            im = Image.open(io.BytesIO(j)); q = qbild(im)
        except (OSError, ValueError, SyntaxError) as e:
            log("Bild defekt:", e); return
        self.jpeg, self.bild_t = j, time.time()
        w = lage = getattr(j, "winkel", None)
        if w is not None:
            lage = self.glatt.neu(w); w = lage if self.ausgleich else None
        self.bild_d = self.dreh if w is None else self.dreh + lage
        self.area.taster = -90 - lage if self.lage and lage is not None else None     # -90 Grad = Taster oben
        self.area.winkel = None if w is None else self.bild_d
        self.area.img = q.transformed(QTransform().rotate(-self.dreh)) if w is None and self.dreh else q
        self.area.update()
        if self.ansicht:                       # Kamera bewegt: zurück zum Livebild
            self.ansicht_ruhe.neu(im, self.bild_t, getattr(j, "winkel", None))
            if self.ansicht_ruhe.bewegt:
                self.ansicht_ende()
        if self.ruhe and self.ruhe.neu(im, self.bild_t, getattr(j, "winkel", None)):
            self.foto()

    def speichern(self):
        DATEN.mkdir(parents=True, exist_ok=True)
        (DATEN / "einstellungen.json").write_text(json.dumps(
            {"led": self.net.led, "wahl": self.net.wahl, "kameras": self.net.bekannt, "ton": self.ton, "ausgleich": self.ausgleich, "lage": self.lage,
             "aus_nach": self.net.aus_nach, "je_kamera": self.je_kamera},
            ensure_ascii=False, indent=1), "utf-8")

    def drehen(self):
        self.ansicht_ende(); self.net.still.bewegt()
        self.von()[self.dreh_name] = (self.dreh + 270) % 360; self.speichern()

    def licht(self, w):
        self.net.still.bewegt()
        self.net.led, self.net.led_neu = w, True; self.speichern()

    def foto(self):
        self.sichern(self.jpeg, self.bild_t, self.bild_d)

    def sichern(self, jpeg, zeit, dreh):
        self.ansicht_ende(); self.net.still.bewegt()
        if not jpeg or time.time() - zeit > 3:
            self.lab.setText(t("Kein Livebild, kein Foto.")); return
        f = FOTOS / datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f.jpg")
        try:
            FOTOS.mkdir(parents=True, exist_ok=True)
            if dreh % 360:
                Image.open(io.BytesIO(jpeg)).rotate(dreh, Image.Resampling.BICUBIC, expand=True).save(f, quality=95)
            else:
                f.write_bytes(jpeg)
        except OSError as e:
            self.lab.setText(t("Foto nicht gespeichert: {}", e)); return
        self.lab.setText(t("Gespeichert: {}", f.name)); self.fotos_zeigen(); self.klick()
        self.area.blitz = True; self.area.update(); QTimer.singleShot(150, self.blitz_aus)

    def blitz_aus(self):
        self.area.blitz = False; self.area.update()

    def ansehen(self, f):
        """Klick auf ein kleines Foto: im großen Bild zeigen, noch ein Klick darauf: zurück"""
        self.net.still.bewegt()
        if f == self.ansicht:
            self.ansicht_ende()
        else:
            self.ansicht, self.ansicht_ruhe = f, Ruhe(); self.ansicht_laden()

    def ansicht_laden(self):
        try:
            with Image.open(self.ansicht) as im:
                self.area.foto = qbild(ImageOps.exif_transpose(im))
            self.area.foto_text = t("Foto {}   Klick oder Esc: zurück zum Livebild", self.ansicht.stem); self.area.update()
        except (OSError, SyntaxError, ValueError):       # gelöscht, umbenannt oder defekt
            self.ansicht_ende()

    def ansicht_ende(self):
        if self.ansicht:
            self.ansicht = self.ansicht_ruhe = self.area.foto = None; self.area.update()

    def esc(self):
        if self.ansicht:
            self.ansicht_ende()
        elif self.isFullScreen():
            self.vollbild()

    def fotos_zeigen(self):
        """Die letzten Fotos, neuestes links. Klick zeigt das Foto groß."""
        if self.ansicht:                       # vielleicht gerade gedreht oder gelöscht
            self.ansicht_laden()
        while self.fotos.count():
            w = self.fotos.takeAt(0).widget(); w.hide(); w.deleteLater()
        for f in fotos_neueste():
            try:
                with Image.open(f) as im:
                    im.thumbnail((128, 96)); q = qbild(im)
            except (OSError, SyntaxError, ValueError):
                continue                        # gelöscht oder noch nicht fertig geschrieben
            b = QToolButton(); b.setAutoRaise(True); b.setFocusPolicy(Qt.FocusPolicy.NoFocus); b.setToolTip(f.name)
            b.setIcon(QIcon(QPixmap.fromImage(q))); b.setIconSize(QSize(128, 96))
            b.clicked.connect(lambda _=False, f=f: self.ansehen(f))
            b.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            b.customContextMenuRequested.connect(lambda p, b=b, f=f: self.foto_menue(f).exec(b.mapToGlobal(p))); self.fotos.addWidget(b)
            if self.fotos.count() == ANZAHL:
                break
        self.leiste.setVisible(self.fotos.count() > 0 and not self.isFullScreen())

    def klick(self):
        """Auslöseton, ohne zu warten"""
        if not self.ton:
            return
        wav = str(ORDNER / "klick.wav")
        try:
            if sys.platform == "win32":
                import winsound
                winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            else:
                prog = next((p for p in ("afplay", "pw-play", "paplay", "aplay") if shutil.which(p)), None)
                if prog:
                    p = subprocess.Popen([prog, wav], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    threading.Thread(target=p.wait, daemon=True).start()
        except (OSError, RuntimeError) as e:
            log("Ton:", repr(e))

    def foto_menue(self, f):
        """Kontextmenü eines Fotos in der Leiste"""
        m = QMenu(self); m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        T = Image.Transpose
        for e in (("Öffnen", lambda: self.oeffnen(f)), None,
                      ("Nach links drehen", lambda: self.foto_aendern(f, T.ROTATE_90)),
                      ("Nach rechts drehen", lambda: self.foto_aendern(f, T.ROTATE_270)),
                      ("Spiegeln", lambda: self.foto_aendern(f, T.FLIP_LEFT_RIGHT)), None,
                      ("Ausschneiden", lambda: self.foto_ablage(f, True)), ("Kopieren", lambda: self.foto_ablage(f, False)), None,
                      ("Umbenennen …", lambda: self.foto_umbenennen(f)), ("Löschen", lambda: self.foto_loeschen(f))):
            m.addAction(t(e[0]), e[1]) if e else m.addSeparator()
        return m

    def foto_aendern(self, f, wie):
        """Drehen oder spiegeln. Die Aufnahmezeit bleibt, damit die Reihenfolge stimmt."""
        neu = f.with_suffix(".tmp")
        try:
            st = f.stat()
            with Image.open(f) as im:
                ImageOps.exif_transpose(im).transpose(wie).save(neu, "JPEG", quality=95)
            os.utime(neu, ns=(st.st_atime_ns, st.st_mtime_ns)); os.replace(neu, f)
        except (OSError, ValueError, SyntaxError) as e:
            neu.unlink(missing_ok=True); self.lab.setText(t("Fehler: {}", e))
        self.fotos_zeigen()

    def foto_umbenennen(self, f):
        name, ok = QInputDialog.getText(self, NAME, t("Neuer Name:"), text=f.stem)
        name = "".join(c for c in name if c not in '<>:"/\\|?*' and ord(c) > 31).strip(" .")
        if not ok or not name or name == f.stem:
            return
        ziel = f.with_name(name + ".jpg")
        if ziel.exists() and not ziel.samefile(f):
            self.lab.setText(t("Den Namen gibt es schon: {}", ziel.name)); return
        try:
            f.rename(ziel)
        except OSError as e:
            self.lab.setText(t("Fehler: {}", e))
        self.fotos_zeigen()

    def foto_loeschen(self, f):
        """In den Papierkorb, nicht endgültig"""
        ok = QFile.moveToTrash(str(f))
        ok = ok[0] if isinstance(ok, tuple) else ok
        self.lab.setText(t("Im Papierkorb: {}", f.name) if ok else t("Löschen ging nicht: {}", f.name)); self.fotos_zeigen()

    def foto_ablage(self, f, aus):
        """Datei in die Zwischenablage. Der Dateimanager verschiebt oder kopiert sie beim Einfügen."""
        d, url = QMimeData(), QUrl.fromLocalFile(str(f)); d.setUrls([url])
        if sys.platform == "win32":
            d.setData('application/x-qt-windows-mime;value="Preferred DropEffect"', (2 if aus else 5).to_bytes(4, "little"))
        else:
            d.setData("x-special/gnome-copied-files", (("cut" if aus else "copy") + "\n" + url.toString(QUrl.ComponentFormattingOption.FullyEncoded)).encode())
            d.setData("application/x-kde-cutselection", b"1" if aus else b"0")
        if not aus:
            d.setImageData(QImage(str(f)))
        QApplication.clipboard().setMimeData(d)
        self.lab.setText(t("Ausgeschnitten: {}. Jetzt im Zielordner einfügen.", f.name) if aus else t("Kopiert: {}", f.name))

    def oeffnen(self, pfad):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(pfad)))

    def verzeichnis(self):
        FOTOS.mkdir(parents=True, exist_ok=True); self.oeffnen(FOTOS)

    def vollbild(self):
        voll = not self.isFullScreen()
        (self.showFullScreen if voll else self.showNormal)()
        self.bar.setVisible(not voll); self.lab.setVisible(not voll); self.leiste.setVisible(not voll and self.fotos.count() > 0)

    def closeEvent(self, e):
        """Erst Kamera stoppen und altes WLAN verbinden, dann beenden."""
        e.ignore(); self.hide(); self.net.stop.set(); self.warte.start()

    def beenden(self):
        if not self.net.is_alive():
            QApplication.quit()


def main():
    if sys.platform == "win32":                # eigenes Symbol in der Taskleiste statt dem von Python
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(NAME)
    app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
    app.setApplicationName(NAME); app.setDesktopFileName("needlecam"); app.setWindowIcon(QIcon(str(ORDNER / "icon.png")))
    DATEN.mkdir(parents=True, exist_ok=True)
    sperre = QLockFile(str(DATEN / "laeuft.lock"))
    if not sperre.tryLock(100):
        QMessageBox.information(None, NAME, t("NeedleCam läuft schon.")); return 1
    log("=== Start, Version", VERSION, datetime.date.today(), sys.platform, sys.version.split()[0],
        sys.getwindowsversion().build if sys.platform == "win32" else "")
    pl = None
    if not TEST:
        try:
            if sys.platform == "win32":
                from plattform_windows import Plattform
            elif sys.platform == "linux":
                from plattform_linux import Plattform
            elif sys.platform == "darwin":
                from plattform_mac import Plattform
            else:
                raise RuntimeError(sys.platform)
            pl = Plattform(log)
        except (ImportError, OSError, RuntimeError) as e:
            log("Fehler:", repr(e)); QMessageBox.critical(None, NAME, t("Es fehlt etwas auf diesem System: {}", e)); return 1
    ui = UI(pl)                                # Referenz halten
    signal.signal(signal.SIGTERM, lambda *_: ui.close()); signal.signal(signal.SIGINT, lambda *_: ui.close())
    takt = QTimer(interval=300); takt.timeout.connect(lambda: None); takt.start()   # damit Python Signale bearbeitet
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
