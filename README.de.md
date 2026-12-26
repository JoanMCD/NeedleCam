<img src="icon.png" width="96" align="right" alt="NeedleCam">

# NeedleCam

[English](README.md) · **Deutsch** · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md) · [Polski](README.pl.md)

Viewer für günstige WLAN-Nadelkameras unter Windows und Linux (macOS experimentell), gemacht für die Inspektion in der Elektronik: Lötstellen, Stecker, Stellen unter Bauteilen. Ohne Handy, ohne App, ohne Cloud.

**[⬇ NeedleCam herunterladen: Windows (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam-Windows.zip)** · **[Linux, macOS (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam.zip)** – entpacken, dann starten wie unten beschrieben

## Wofür das gut ist
| Kleine Beschriftungen auf Bauteilen lesen | Lötbrücken an IC-Pins suchen | Unter Bauteile schauen |
|:-:|:-:|:-:|
| <img src="bilder/foto_beschriftung_1.jpg" width="270" alt="Kleine Beschriftungen auf Bauteilen lesen"> | <img src="bilder/foto_pins_1.jpg" width="270" alt="Lötbrücken an IC-Pins suchen"> | <img src="bilder/foto_darunter_1.jpg" width="270" alt="Unter Bauteile schauen"> |
| <img src="bilder/foto_beschriftung_2.jpg" width="270" alt="Kleine Beschriftungen auf Bauteilen lesen"> | <img src="bilder/foto_pins_2.jpg" width="270" alt="Lötbrücken an IC-Pins suchen"> | <img src="bilder/foto_darunter_2.jpg" width="270" alt="Unter Bauteile schauen"> |

<sub>Originalfotos mit der Kamera, unbearbeitet, 640 × 480 Pixel.</sub>

![NeedleCam](bilder/de.png)

<img src="bilder/de_neu.png" width="420" alt=""> <img src="bilder/de_einstellungen.png" width="380" alt="">

## Unterstützte Kameras
WLAN-Kameras mit dem Chip **Taixin TXW810**, deren Netz `softish-xxxxxx` heißt. Verkauft werden sie meist als Ohrkamera mit der App „EarVision“. Getestet mit zwei Kameras (Firmware 111 und 125). Baugleiche Geräte mit anderem Namen sollten erkannt werden, das ist ungetestet.

**Kein Medizinprodukt.** Die Software ist für technische Inspektion gedacht.

## Funktionen
- Findet die Kamera, weckt sie per Bluetooth, verbindet sich selbst und stellt danach dein normales WLAN wieder her
- Foto mit Leertaste oder Klick ins Livebild, Auslöseton (abschaltbar), Vollbild mit Doppelklick
- Leiste mit den letzten Fotos, Rechtsklick: drehen, spiegeln, umbenennen, ausschneiden, kopieren, löschen
- Mehrere Kameras, jede mit eigenem Namen und eigener Bilddrehung
- Drehungsausgleich: hält das Bild mit dem Lagesensor der Kamera aufrecht (Menü ☰, ab Werk aus; senkrecht nach unten nicht sinnvoll)
- Automatikfoto, wenn das Bild 3 Sekunden ruhig ist, nur bei neuem Motiv; kleiner Lagezeiger für die Stellung des Tasters (beides im Menü ☰)
- Kamera aus dem Programm ausschalten, auf Wunsch auch automatisch, wenn sie still liegt
- Lichtregler und Akkustand
- Deutsch, Englisch, Spanisch, Französisch, Russisch, Polnisch

## Bedienung
| | |
|---|---|
| Leertaste oder Klick ins Bild | Foto machen |
| Doppelklick, Esc | Vollbild an, aus |
| Klick / Rechtsklick auf ein Foto in der Leiste | Groß zeigen, bis du die Kamera bewegst, ein Foto machst, klickst oder Esc drückst / öffnen, drehen, spiegeln, umbenennen, ausschneiden, kopieren, löschen |
| „Drehen“ | Dreht das Bild um 90°, je Kamera gespeichert |
| „Kamera aus“ / „Verbinden“ | Trennt die Kamera, sie schaltet sich dann in etwa 3 Minuten selbst aus. Das Programm verbindet erst wieder nach Klick auf „Verbinden“ oder nach 3,5 Minuten, sobald du die Kamera einschaltest. |
| ☰ Einstellungen: Drehungsausgleich | Das Bild bleibt aufrecht, wenn du die Kamera rollst. Senkrecht nach unten kennt der Sensor kein „oben“, dort besser ausschalten. |
| ☰ Einstellungen: Lagezeiger | Pfeil oben rechts: zeigt, wohin der Taster der Kamera zeigt |
| ☰ Einstellungen: Ausschalten bei Stillstand | Trennt die Kamera nach 2 bis 30 Minuten ohne Bewegung (Lagesensor). Ab Werk aus. Senkrecht nach unten nicht zuverlässig, weil der Sensorwert dort springt. |
| ☰ Automatikfoto | Macht ein Foto, wenn das Bild 3 Sekunden ruhig ist, danach erst wieder bei deutlich anderem Motiv. Nach jedem Start aus. |

## Die Kamera
- **Taster:** zum Einschalten etwa 2 Sekunden drücken. Zeigt der Taster nach oben, steht das Bild aufrecht.
- **Schaltet sich selbst aus** nach etwa 3 Minuten ohne Verbindung zu einem Programm.
- So beobachtet an unseren zwei Kameras, andere Modelle können abweichen.

| Licht | Bedeutung |
|---|---|
| Aus | Kamera ist aus |
| Blinkt langsam blau (etwa 0,5 s an, 0,5 s aus) | An, wartet auf Verbindung |
| Leuchtet blau | Verbunden |
| Blinkt schnell blau (etwa 0,1 s an, 0,1 s aus) | Akku fast leer |
| Rot | Akku lädt. Zusammen mit Blau wirkt es pink: an und lädt. |

Alle Änderungen: [CHANGELOG](CHANGELOG.md) (englisch)

## Voraussetzungen
- **Windows** 10 (ab 1903) oder 11, 64 Bit, mit [Python](https://www.python.org/downloads/windows/) ab 3.10 samt Starter `py`
- **Linux** mit NetworkManager, BlueZ, `iw` und Python ab 3.10. Debian/Ubuntu/Mint: `sudo apt install python3-venv iw libxcb-cursor0`
- **macOS** (experimentell, **nie auf einem echten Mac getestet**) mit Python ab 3.10. Zugriff auf Bluetooth und lokales Netzwerk erlauben.
- WLAN und Bluetooth. Ein Netzwerkkabel ist zu empfehlen: Ohne ist der Rechner offline, solange die Kamera läuft (das Programm fragt vorher).

## Start
Windows: `start.bat` doppelklicken. Linux: `./start.sh`. macOS: `start.command`. Beim ersten Mal werden die Python-Pakete geladen und unter Windows und Linux ein Desktop-Symbol angelegt. Danach den Ordner nicht mehr verschieben.

Kamerataster etwa 2 Sekunden drücken und die neue Kamera einmal bestätigen. Den Namen musst du nicht kennen: Hast du sie gerade eingeschaltet, ist es deine.

## Wenn es nicht geht
- **Die Kamera nimmt nur ein Gerät an.** Handy-App schließen, andere Rechner trennen. Nach einem Verbindungsabbruch die Kamera aus- und einschalten.
- Windows 11 zeigt Programmen die WLAN-Liste nur mit Standortfreigabe. Das Programm sagt dir, wo du sie einschaltest.
- Das Protokoll steht in `log.txt` im Programmordner. Es enthält die WLAN-Adresse der Kamera, und die ist zugleich ihr Passwort.

## Lizenz
[PolyForm Noncommercial 1.0.0](LICENSE.md): kostenlos für private und andere nicht gewerbliche Nutzung, gewerbliche Nutzung ist nicht erlaubt. Keine Verbindung zum Hersteller der Kamera oder der App.
