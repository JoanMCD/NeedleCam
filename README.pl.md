<img src="icon.png" width="96" align="right" alt="NeedleCam">

# NeedleCam

[English](README.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md) · **Polski**

Podgląd z niedrogich igłowych kamer Wi-Fi dla Windows i Linuksa (macOS eksperymentalnie), przeznaczony do inspekcji elektroniki: luty, złącza, miejsca pod elementami. Bez telefonu, bez aplikacji, bez chmury.

**[⬇ Pobierz NeedleCam: Windows (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam-Windows.zip)** · **[Linux, macOS (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam.zip)** – rozpakować i uruchomić, jak opisano niżej

## Do czego to służy
| Odczytywanie drobnych oznaczeń na elementach | Szukanie zwarć lutowniczych między nóżkami układów | Zaglądanie pod elementy |
|:-:|:-:|:-:|
| <img src="bilder/foto_beschriftung_1.jpg" width="270" alt="Odczytywanie drobnych oznaczeń na elementach"> | <img src="bilder/foto_pins_1.jpg" width="270" alt="Szukanie zwarć lutowniczych między nóżkami układów"> | <img src="bilder/foto_darunter_1.jpg" width="270" alt="Zaglądanie pod elementy"> |
| <img src="bilder/foto_beschriftung_2.jpg" width="270" alt="Odczytywanie drobnych oznaczeń na elementach"> | <img src="bilder/foto_pins_2.jpg" width="270" alt="Szukanie zwarć lutowniczych między nóżkami układów"> | <img src="bilder/foto_darunter_2.jpg" width="270" alt="Zaglądanie pod elementy"> |

<sub>Oryginalne zdjęcia z kamery, bez obróbki, 640 × 480 pikseli.</sub>

![NeedleCam](bilder/pl.png)

<img src="bilder/pl_neu.png" width="420" alt=""> <img src="bilder/pl_einstellungen.png" width="380" alt="">

## Obsługiwane kamery
Kamery Wi-Fi z układem **Taixin TXW810**, których sieć nazywa się `softish-xxxxxx`. Zwykle są sprzedawane jako kamery do uszu z aplikacją „EarVision”. Sprawdzono z dwiema kamerami (firmware 111 i 125). Ten sam sprzęt pod inną nazwą powinien zostać rozpoznany, ale tego nie sprawdzono.

**To nie jest wyrób medyczny.** Program jest przeznaczony do inspekcji technicznej.

## Funkcje
- Znajduje kamerę, wybudza ją przez Bluetooth, sam się łączy, a potem przywraca zwykłe Wi-Fi
- Zdjęcie spacją lub kliknięciem w obraz na żywo, dźwięk migawki (można wyłączyć), pełny ekran podwójnym kliknięciem
- Pasek ostatnich zdjęć, prawy przycisk: obróć, odbij, zmień nazwę, wytnij, kopiuj, usuń
- Kilka kamer, każda z własną nazwą i własnym obrotem obrazu
- Utrzymywanie obrazu w pionie dzięki czujnikowi położenia kamery (menu ☰, domyślnie wyłączone; nieprzydatne przy patrzeniu pionowo w dół)
- Automatyczne zdjęcie, gdy obraz jest nieruchomy przez 3 sekundy, tylko dla nowego motywu; mała strzałka wskazująca położenie przycisku (oba w menu ☰)
- Wyłączanie kamery z programu, na życzenie także automatycznie, gdy leży nieruchomo
- Regulacja światła i stan baterii
- Polski, angielski, niemiecki, hiszpański, francuski, rosyjski

## Obsługa
| | |
|---|---|
| Spacja lub kliknięcie w obraz | Zrobienie zdjęcia |
| Podwójne kliknięcie, Esc | Pełny ekran, wyjście |
| Kliknięcie / prawy przycisk na zdjęciu w pasku | Pokaż w dużym widoku do poruszenia kamerą, zrobienia zdjęcia, kliknięcia lub Esc / otwórz, obróć, odbij, zmień nazwę, wytnij, kopiuj, usuń |
| „Obróć” | Obraca obraz o 90°, zapisywane dla każdej kamery |
| „Wyłącz kamerę” / „Połącz” | Rozłącza kamerę, która potem sama wyłącza się po około 3 minutach. Program ponownie szuka kamery po kliknięciu „Połącz” lub samoczynnie po 3,5 minuty. |
| ☰ Ustawienia: Utrzymuj obraz w pionie | Obraz pozostaje prosty przy obracaniu kamery wokół osi. Przy patrzeniu pionowo w dół czujnik nie wie, gdzie jest góra, wtedy lepiej wyłączyć. |
| ☰ Ustawienia: Strzałka położenia | Strzałka w prawym górnym rogu: pokazuje, w którą stronę skierowany jest przycisk kamery |
| ☰ Ustawienia: Wyłącz, gdy leży nieruchomo | Rozłącza kamerę po 2 do 30 minutach bez ruchu (czujnik położenia). Domyślnie wyłączone. Przy patrzeniu pionowo w dół zawodne, bo wartość czujnika tam skacze. |
| ☰ Automatyczne zdjęcie | Robi zdjęcie, gdy obraz jest nieruchomy przez 3 sekundy, potem dopiero przy wyraźnie innym motywie. Po każdym uruchomieniu wyłączone. |

## Kamera
- **Przycisk:** przytrzymaj około 2 sekund, aby włączyć. Gdy przycisk jest u góry, obraz stoi prosto.
- **Wyłącza się sama** po około 3 minutach bez połączenia z programem.
- Tak zachowują się nasze dwie kamery, inne modele mogą działać inaczej.

| Światło | Znaczenie |
|---|---|
| Nie świeci | Kamera jest wyłączona |
| Powoli miga na niebiesko (około 0,5 s świeci, 0,5 s nie) | Włączona, czeka na połączenie |
| Świeci na niebiesko | Połączona |
| Szybko miga na niebiesko (około 0,1 s świeci, 0,1 s nie) | Bateria prawie rozładowana |
| Czerwone | Ładowanie. Razem z niebieskim wygląda na różowe: włączona i ładuje się. |

Wszystkie zmiany: [CHANGELOG](CHANGELOG.md) (po angielsku)

## Wymagania
- **Windows** 10 (od 1903) lub 11, 64 bity, z [Pythonem](https://www.python.org/downloads/windows/) 3.10+ i programem `py`
- **Linux** z NetworkManagerem, BlueZ, `iw` i Pythonem 3.10+. Debian/Ubuntu/Mint: `sudo apt install python3-venv iw libxcb-cursor0`
- **macOS** (eksperymentalnie, **nigdy nie sprawdzono na prawdziwym Macu**) z Pythonem 3.10+. Zezwól na dostęp do Bluetooth i sieci lokalnej.
- Wi-Fi i Bluetooth. Zalecany jest kabel sieciowy: bez niego komputer nie ma sieci podczas pracy kamery (program najpierw zapyta).

## Uruchomienie
Windows: kliknij dwukrotnie `start.bat`. Linux: `./start.sh`. macOS: `start.command`. Za pierwszym razem pobierane są pakiety Pythona, a w Windows i Linuksie powstaje ikona na pulpicie. Potem nie przenoś folderu.

Przytrzymaj przycisk kamery przez około 2 sekundy i raz potwierdź nową kamerę. Nazwy nie trzeba znać: jeśli właśnie ją włączono, to jest Twoja.

## Gdy coś nie działa
- **Kamera obsługuje tylko jedno urządzenie.** Zamknij aplikację w telefonie i odłącz inne komputery. Po zerwaniu połączenia wyłącz i włącz kamerę.
- Windows 11 pokazuje listę sieci Wi-Fi tylko programom z dostępem do lokalizacji. Program wskaże, gdzie go włączyć.
- Dziennik znajduje się w pliku `log.txt` w folderze programu. Zawiera adres Wi-Fi kamery, który jest też jej hasłem.

## Licencja
[PolyForm Noncommercial 1.0.0](LICENSE.md): bezpłatnie do użytku prywatnego i innego niekomercyjnego, użytek komercyjny jest niedozwolony. Bez związku z producentem kamery lub aplikacji.
