#!/usr/bin/env python3
"""NeedleCam: Viewer für WLAN-Nadelkameras (Inspektionskameras) mit Chip Taixin TXW810, WLAN-Name z. B. softish-xxxxxx.
Läuft unter Windows und Linux, macOS ist vorbereitet.

Ablauf: Kamera per Bluetooth wecken, mit ihrem WLAN verbinden, JPEG-Bilder per UDP empfangen.
Es werden nur gesendet: 10 01 Info, 10 03 Licht, 20 01 Start, 20 02 Stopp. Keine Firmware-Befehle.
  python needlecam.py             normal
  python needlecam.py --test IP   ohne WLAN, gegen eine nachgebildete Kamera
"""
import datetime, io, json, os, pathlib, random, select, shutil, signal, socket, subprocess, sys, threading, time
from PIL import Image, ImageOps
from PySide6.QtCore import QFileSystemWatcher, QFile, QLocale, QLockFile, QMimeData, QRectF, QSize, QStandardPaths, Qt, QTimer, QUrl, Signal, qVersion
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QImage, QKeySequence, QPainter, QPixmap, QShortcut, QTransform
from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QInputDialog, QLabel, QMenu, QMessageBox, QPushButton, QSlider, QToolButton,
                               QVBoxLayout, QWidget)

from plattform import KeineOrtung, WlanAus
from texte import uebersetzer

NAME = "NeedleCam"
ORDNER = pathlib.Path(__file__).resolve().parent

TEST = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--test" else None
CAM = TEST or "192.168.1.1"
ANZAHL = 6            # so viele letzte Fotos zeigt die Leiste
DATEN = pathlib.Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericConfigLocation)) / NAME
FOTOS = pathlib.Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.PicturesLocation)) / NAME
LOG, LOG_MAX = ORDNER / "log.txt", 200_000      # Byte, danach fällt die ältere Hälfte weg
logsperre = threading.Lock()
VERSION = "0.2.1"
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


class Assembler:
    """24-Byte-Kopf: [0] Bildnummer, [1] Teil, [2] Anzahl Teile; danach JPEG-Daten."""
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
        return b[i:j + 2] if 0 <= i < j else None


class Net(threading.Thread):
    def __init__(self, ui, pl, led, wahl, bekannt):
        super().__init__(daemon=True)
        self.ui, self.pl, self.led, self.led_neu, self.wahl, self.bekannt = ui, pl, led, True, wahl, bekannt
        self.fremd, self.aktiv, self.local, self.ohne_kabel = set(), None, "", None   # ohne_kabel None = nicht gefragt
        self.stop, self.frames, self.geweckt, self.ortung = threading.Event(), 0, 0, False; self.weckname = None; self.aus = False; self.ohne_wlan = 0

    def run(self):
        while not self.stop.is_set():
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
        self.led_neu = True

        def send(s, d, p):
            try:
                s.sendto(d, (CAM, p))
            except OSError as e:
                log("send:", e)
        self.ui.s_status.emit(t("Verbunden, warte auf Bild …"))
        try:
            while not self.stop.is_set():
                jetzt = time.time()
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
                        self.frames += 1; fps_n += 1; self.ui.bild(j)
                if jetzt - fps_t >= 2:
                    if fps_n:
                        self.ui.s_status.emit(f"{self.ui.anzeige(self.aktiv or info.get('ssid', ''))}   {fps_n / (jetzt - fps_t):.0f} " + t("Bilder/s"))
                    fps_t, fps_n = jetzt, 0
                if jetzt - letzt > 8:
                    log("kein Bild mehr"); self.ui.s_status.emit(t("Kamera antwortet nicht mehr.")); break
            for _ in range(2):
                send(vid, b"\x20\x02", 61501)
        finally:
            ctl.close(); vid.close(); self.ui.s_akku.emit(None, False)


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
    """Livebild. Einfacher Klick = Foto (Bild vom Moment des Klicks), Doppelklick = Vollbild."""
    def __init__(self, ui):
        super().__init__(); self.ui, self.img, self.blitz, self.merk = ui, None, False, None
        self.setMinimumSize(320, 240)
        self.t = QTimer(self, singleShot=True); self.t.timeout.connect(lambda: ui.sichern(*self.merk))

    def paintEvent(self, _):
        p = QPainter(self); p.fillRect(self.rect(), Qt.GlobalColor.black)
        if self.img:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            g = self.img.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
            r = QRectF((self.width() - g.width()) / 2, (self.height() - g.height()) / 2, g.width(), g.height())
            p.drawImage(r, self.img)
            if self.blitz:
                pen = p.pen(); pen.setColor(QColor("white")); pen.setWidth(12); p.setPen(pen); p.drawRect(r)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and not self.t.isActive():
            self.merk = (self.ui.jpeg, self.ui.bild_t); self.t.start(QApplication.doubleClickInterval() + 50)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.t.stop(); self.ui.vollbild()


class UI(QWidget):
    s_status, s_neu, s_kabel, s_ortung, s_bild = Signal(str), Signal(str), Signal(), Signal(), Signal()
    s_akku, s_aus = Signal(object, bool), Signal()

    def __init__(self, pl):
        super().__init__(); self.setWindowTitle(NAME); self.resize(960, 760)
        try:
            c = json.loads((DATEN / "einstellungen.json").read_text("utf-8"))
        except (OSError, ValueError):
            c = {}
        self.jpeg, self.neu, self.bild_t = None, None, 0
        self.je_kamera = c.get("je_kamera", {n: {"dreh": c.get("dreh", 0)} for n in c.get("kameras", [])})
        self.ton = c.get("ton", True)
        self.net = Net(self, pl, c.get("led", 100), c.get("wahl"), c.get("kameras", []))
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(4)
        self.area = Bild(self); v.addWidget(self.area, 1)
        self.leiste = QWidget(); self.fotos = QHBoxLayout(self.leiste); self.fotos.setContentsMargins(6, 0, 6, 0)
        self.fotos.setAlignment(Qt.AlignmentFlag.AlignLeft); v.addWidget(self.leiste)
        self.bar = QWidget(); h = QHBoxLayout(self.bar); h.setContentsMargins(6, 0, 6, 0); v.addWidget(self.bar)
        for x, f in (("Foto (Leertaste)", self.foto), ("Verzeichnis öffnen", self.verzeichnis), ("Drehen", self.drehen), ("Vollbild", self.vollbild)):
            b = QPushButton(t(x)); b.setFocusPolicy(Qt.FocusPolicy.NoFocus); b.clicked.connect(lambda _=False, f=f: f()); h.addWidget(b)
        self.combo = QComboBox(); self.combo.setFocusPolicy(Qt.FocusPolicy.NoFocus); self.liste()
        self.combo.activated.connect(self.wechseln); h.addWidget(self.combo)
        self.akku_lab = QLabel(t("Akku –")); h.addWidget(self.akku_lab)
        h.addWidget(QLabel(t("Licht")))
        s = self.regler = QSlider(Qt.Orientation.Horizontal); s.setFocusPolicy(Qt.FocusPolicy.NoFocus); s.setRange(0, 100)
        s.setFixedWidth(150); s.setValue(self.net.led); s.valueChanged.connect(self.licht); h.addWidget(s)
        self.menue = QMenu(self); self.menue.aboutToShow.connect(self.menue_fuellen)
        b = QPushButton("☰"); b.setFocusPolicy(Qt.FocusPolicy.NoFocus); b.setMenu(self.menue); h.addWidget(b)
        h.addStretch(1)
        self.lab = QLabel(""); self.lab.setWordWrap(True); self.lab.setContentsMargins(8, 0, 8, 6); v.addWidget(self.lab)
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, self.foto)
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, lambda: self.isFullScreen() and self.vollbild())
        self.s_status.connect(self.zeige_status); self.letzter = ""; self.s_neu.connect(self.neue_kamera); self.s_bild.connect(self.zeigen)
        self.s_kabel.connect(self.frage_kabel); self.s_ortung.connect(self.frage_ortung)
        self.s_akku.connect(self.akku); self.s_aus.connect(self.frage_wlan)
        FOTOS.mkdir(parents=True, exist_ok=True)
        self.laden = QTimer(self, singleShot=True, interval=300); self.laden.timeout.connect(self.fotos_zeigen)
        self.wache = QFileSystemWatcher([str(FOTOS)], self); self.wache.directoryChanged.connect(lambda _: self.laden.start())
        self.warte = QTimer(self, interval=100); self.warte.timeout.connect(self.beenden)
        self.fotos_zeigen(); self.show(); self.net.start()

    def von(self, n=None):
        """Eigene Einstellungen (dreh, name) einer Kamera, ohne Angabe die der verbundenen"""
        return self.je_kamera.setdefault(n or self.net.aktiv or "", {})

    @property
    def dreh(self):
        return self.von().get("dreh", 0)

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

    def frage(self, titel, text, ja):
        m = QMessageBox(QMessageBox.Icon.Question, NAME, titel, parent=self); m.setInformativeText(text)
        j = m.addButton(t("Ja"), QMessageBox.ButtonRole.YesRole); m.addButton(t("Nein"), QMessageBox.ButtonRole.NoRole)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        m.buttonClicked.connect(lambda b: ja() if b is j else None); m.open()

    def neue_kamera(self, n):
        def ja():
            self.net.bekannt.append(n); self.liste(); self.speichern()
        text = t("Hast du gerade deine Kamera eingeschaltet? Dann ist sie das. Den Namen musst du nicht kennen, er steht nicht auf dem Gerät.")
        dbm = self.net.pl.bt.staerke.get(n) if self.net.pl else None
        if dbm is not None:
            text += "\n\n" + (t("Signal: stark, sie liegt ganz in der Nähe.") if dbm > -60 else t("Signal: mittel.") if dbm > -80 else
                               t("Signal: schwach, sie ist weiter weg. Vielleicht gehört sie jemand anderem."))
        text += "\n\n" + t("Bei Ja wird sie verbunden und gemerkt. Im Menü ☰ kannst du ihr einen Namen geben oder sie wieder vergessen.")
        self.frage(t("Neue Kamera gefunden: {}", n), text, ja)

    def menue_fuellen(self):
        """Menü ☰: gilt für die gewählte, sonst die verbundene, sonst die einzige Kamera"""
        m, net = self.menue, self.net; m.clear()
        n = net.wahl or net.aktiv or (net.bekannt[0] if len(net.bekannt) == 1 else None)
        if n in net.bekannt:
            m.addSection(self.anzeige(n))
            m.addAction(t("Kamera benennen …"), lambda: self.kamera_benennen(n))
            m.addAction(t("Kamera vergessen"), lambda: self.kamera_vergessen(n))
            m.addSeparator()
        a = m.addAction(t("Ton beim Foto")); a.setCheckable(True); a.setChecked(self.ton); a.toggled.connect(self.ton_schalten)
        m.addSeparator(); m.addAction(t("Über NeedleCam …"), self.info)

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
        b = m.addButton(t("Lizenz anzeigen"), QMessageBox.ButtonRole.ActionRole); m.addButton(QMessageBox.StandardButton.Ok)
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
            q = qbild(Image.open(io.BytesIO(j)))
        except (OSError, ValueError, SyntaxError) as e:
            log("Bild defekt:", e); return
        self.jpeg, self.bild_t = j, time.time()
        self.area.img = q.transformed(QTransform().rotate(-self.dreh)) if self.dreh else q
        self.area.update()

    def speichern(self):
        DATEN.mkdir(parents=True, exist_ok=True)
        (DATEN / "einstellungen.json").write_text(json.dumps(
            {"led": self.net.led, "wahl": self.net.wahl, "kameras": self.net.bekannt, "ton": self.ton, "je_kamera": self.je_kamera},
            ensure_ascii=False, indent=1), "utf-8")

    def drehen(self):
        self.von()["dreh"] = (self.dreh + 270) % 360; self.speichern()

    def licht(self, w):
        self.net.led, self.net.led_neu = w, True; self.speichern()

    def foto(self):
        self.sichern(self.jpeg, self.bild_t)

    def sichern(self, jpeg, zeit):
        if not jpeg or time.time() - zeit > 3:
            self.lab.setText(t("Kein Livebild, kein Foto.")); return
        f = FOTOS / datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f.jpg")
        try:
            FOTOS.mkdir(parents=True, exist_ok=True)
            if self.dreh:
                Image.open(io.BytesIO(jpeg)).rotate(self.dreh, expand=True).save(f, quality=95)
            else:
                f.write_bytes(jpeg)
        except OSError as e:
            self.lab.setText(t("Foto nicht gespeichert: {}", e)); return
        self.lab.setText(t("Gespeichert: {}", f.name)); self.fotos_zeigen(); self.klick()
        self.area.blitz = True; self.area.update(); QTimer.singleShot(150, self.blitz_aus)

    def blitz_aus(self):
        self.area.blitz = False; self.area.update()

    def fotos_zeigen(self):
        """Die letzten Fotos, neuestes links. Klick öffnet das Foto."""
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
            b.clicked.connect(lambda _=False, f=f: self.oeffnen(f))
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
