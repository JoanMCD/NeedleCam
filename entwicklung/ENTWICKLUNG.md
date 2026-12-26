# Entwicklungsnotizen NeedleCam

## Dateien
| Datei | Inhalt |
|---|---|
| `needlecam.py` | Oberfläche (Qt), Netz-Thread, Fotos, Einstellungen |
| `plattform.py` | Kameraerkennung, Bluetooth-Suche und Wecken (bleak) |
| `plattform_windows.py` | WLAN über `wlanapi.dll` (ctypes), Adapterbindung über `IP_UNICAST_IF` |
| `plattform_linux.py` | NetworkManager-Profil mit eigener Routing-Tabelle 1921, Wecken direkt per ATT |
| `plattform_mac.py` | `networksetup`/CoreWLAN, **nie auf einem Mac getestet** |
| `texte.py` | Übersetzungen, Schlüssel ist der deutsche Text |
| `entwicklung/` | Tests, nachgebildete Kamera, Mithör-Werkzeug, Symbol |

Jede Plattform hat dieselben Funktionen: `adapter`, `netze`, `verbinden`, `binden`, `trennen` und `bt` (`finden`, `wecken`, `suchen`, `zu`).

## Tests (unter Linux)
```
QT_QPA_PLATFORM=offscreen .venv/bin/python entwicklung/test_oberflaeche.py
QT_QPA_PLATFORM=offscreen .venv/bin/python entwicklung/test_teile.py
```

## Erkenntnisse über die Kameras
- Lagesensor: Kopfbytes 3 bis 6 jedes Bildpakets = Winkel in Grad (float32, little endian, gesehen -270 bis 442). Rohbild um -Winkel gedreht steht aufrecht (Qt rotate(-w), PIL rotate(+w)).
  Gemessen am 24.12.2026 (Firmware 111 und 125, winkel_messen.py): Taster oben = -84 bis -93 Grad bei beiden, daher Startwert "dreh": 270. Neigung wird nicht übertragen: Kopfbytes 7 bis 23 sind lageunabhängige Füllmuster. Senkrecht nach unten springt der Winkel (bis 42 Grad je Bild).
- Name endet auf die letzten drei Bytes der WLAN-Adresse in umgekehrter Reihenfolge. Passwort = WLAN-Adresse ohne Doppelpunkte.
- Bluetooth-Herstellerdaten 0x270f: 6 Byte fest, danach die WLAN-Adresse.
- Das WLAN startet erst, nachdem per Bluetooth der Wert 0099 gelesen wurde. Die gelesenen Werte wechseln, Bedeutung unbekannt.
- **Nur ein Gerät gleichzeitig.** Ist der Platz belegt, lehnt die Kamera mit Statuscode 17 ab, unter Windows Grund 0x38002. Auch nach einem Funkabriss kann der alte Platz noch eine Weile belegt sein: Kamera aus- und einschalten. Wer ihn belegt, zeigt `wer_funkt.py`.
- Ohne Stream schaltet sie sich nach etwa 3 Minuten ab.
- Einen Ausschaltbefehl gibt es nicht (weder in der App noch im bekannten Protokoll). "Kamera aus" trennt deshalb nur. `Net.pause` verhindert, dass das Programm sie gleich wieder weckt, und endet nach 3,5 Minuten (`PAUSE`).
- Stillstand (`Still`): Winkel in Ruhe unter 2 Grad Schwankung, Grenze 4 Grad. Senkrecht nach unten springt der Winkel und gilt als Bewegung.
- Der Taster lässt sich nicht als Foto-Auslöser nutzen, beim Drücken kommt kein Signal.
- BlueZ findet den Bluetooth-Dienst nicht, daher unter Linux der direkte Weg. Schlägt der Aufbau mit ENOSYS fehl, ist meist der Funk schwach.
- Windows 11 ab 24H2 gibt die WLAN-Liste nur mit Standortfreigabe heraus. Fehler 0x80342002 = WLAN ausgeschaltet.
- Keine Firmware-Befehle senden: Update-Weg vorhanden, aber kein Rettungsweg.

## Stand 26.12.2026 (0.5.0)
- 0.5.0 mit echter Kamera unter Linux geprüft (Kamera aus, Stillstand). Ohne Verbindung blieb sie gemessen 3 Minuten an.
- Linux: Bild mit echter Kamera OK, 6 Minuten ohne Abbruch.
- Windows 11: Bild mit 0.1.0 und 0.2.0 OK. Danach noch nicht gestartet, Ton und Ausschneiden nicht bestätigt.
- macOS: ungetestet.
- Übersetzungen es, fr, ru, pl: von niemandem gegengelesen, der die Sprache spricht.
