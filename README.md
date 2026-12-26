<img src="icon.png" width="96" align="right" alt="NeedleCam">

# NeedleCam

**English** · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md) · [Polski](README.pl.md)

Viewer for cheap Wi-Fi needle cameras on Windows and Linux (macOS experimental), made for close-up inspection in electronics: solder joints, connectors, spots under components. No phone, no app, no cloud.

**[⬇ Download NeedleCam: Windows (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam-Windows.zip)** · **[Linux, macOS (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam.zip)** – unzip, then start as described below

## What you can do with it
| Read tiny markings on components | Find solder bridges between IC pins | Look underneath components |
|:-:|:-:|:-:|
| <img src="bilder/foto_beschriftung_1.jpg" width="270" alt="Read tiny markings on components"> | <img src="bilder/foto_pins_1.jpg" width="270" alt="Find solder bridges between IC pins"> | <img src="bilder/foto_darunter_1.jpg" width="270" alt="Look underneath components"> |
| <img src="bilder/foto_beschriftung_2.jpg" width="270" alt="Read tiny markings on components"> | <img src="bilder/foto_pins_2.jpg" width="270" alt="Find solder bridges between IC pins"> | <img src="bilder/foto_darunter_2.jpg" width="270" alt="Look underneath components"> |

<sub>Original photos taken with the camera, unedited, 640 × 480 pixels.</sub>

![NeedleCam](bilder/en.png)

<img src="bilder/en_neu.png" width="420" alt=""> <img src="bilder/en_einstellungen.png" width="380" alt="">

## Supported cameras
Wi-Fi cameras with the **Taixin TXW810** chip whose network is called `softish-xxxxxx`. They are usually sold as ear cameras (otoscopes) with the app "EarVision". Tested with two cameras (firmware 111 and 125). Identical hardware under another name should be recognized, but this is untested.

**Not a medical device.** This software is meant for technical inspection.

## Features
- Finds the camera, wakes it up via Bluetooth, connects by itself and restores your normal Wi-Fi afterwards
- Photo with the space bar or a click into the live image, shutter sound (can be turned off), full screen with a double click
- Strip with the latest photos, right-click to rotate, mirror, rename, cut, copy or delete
- Several cameras, each with its own name and image rotation
- Keep image upright: uses the camera's motion sensor (menu ☰, off by default; not useful when looking straight down)
- Automatic photo when the image is still for 3 seconds, only for a new subject; small arrow showing the button position (both in menu ☰)
- Switch the camera off from the program, on request also automatically when it lies still
- Light control and battery level
- English, German, Spanish, French, Russian, Polish

## Controls
| | |
|---|---|
| Space bar or click into the image | Take a photo |
| Double click, Esc | Full screen on, off |
| Click / right-click a photo in the strip | Show it large until you move the camera, take a photo, click or press Esc / open, rotate, mirror, rename, cut, copy, delete |
| “Rotate” | Rotates the image by 90°, saved per camera |
| “Camera off” / “Connect” | Disconnects the camera, it then switches itself off in about 3 minutes. The program looks for the camera again after a click on “Connect” or by itself after 3.5 minutes. |
| ☰ Settings: Keep image upright | The image stays upright when you roll the camera. Looking straight down the sensor has no “up”, better turn it off there. |
| ☰ Settings: Orientation arrow | Arrow at the top right: shows where the camera button points |
| ☰ Settings: Switch off when still | Disconnects the camera after 2 to 30 minutes without movement (motion sensor). Off by default. Does not work reliably looking straight down, because the sensor value jumps there. |
| ☰ Automatic photo | Takes a photo when the image is still for 3 seconds, then only again for a clearly different subject. Off after every start. |

## The camera
- **Button:** hold for about 2 seconds to switch on. If the button points up, the image is upright.
- **Switches itself off** after about 3 minutes without a connection to a program.
- Seen with our two cameras, other models may behave differently.

| Light | Meaning |
|---|---|
| Off | Camera is off |
| Blinking blue slowly (about 0.5 s on, 0.5 s off) | On, waiting for a connection |
| Steady blue | Connected |
| Blinking blue fast (about 0.1 s on, 0.1 s off) | Battery almost empty |
| Red | Charging. Together with blue it looks pink: on and charging. |

All changes: [CHANGELOG](CHANGELOG.md)

## Requirements
- **Windows** 10 (1903 or later) or 11, 64 bit, with [Python](https://www.python.org/downloads/windows/) 3.10+ including the `py` launcher
- **Linux** with NetworkManager, BlueZ, `iw` and Python 3.10+. Debian/Ubuntu/Mint: `sudo apt install python3-venv iw libxcb-cursor0`
- **macOS** (experimental, **never tested on a real Mac**) with Python 3.10+. Allow access to Bluetooth and the local network.
- Wi-Fi and Bluetooth. A network cable is recommended: without it the computer is offline while the camera is streaming (the program asks first).

## Start
Windows: double-click `start.bat`. Linux: `./start.sh`. macOS: `start.command`. The first start downloads the Python packages and, on Windows and Linux, creates a desktop icon. Do not move the folder afterwards.

Hold the camera button for about 2 seconds and confirm the new camera once. You do not need to know its name: if you just switched it on, it is yours.

## Troubleshooting
- **The camera accepts one device only.** Close the phone app and disconnect other computers. After a lost connection, switch the camera off and on.
- Windows 11 only shows the Wi-Fi list to programs with location permission. The program tells you where to turn it on.
- The log is in `log.txt` in the program folder. It contains the camera's Wi-Fi address, which is also its password.

## How it works
The camera is an access point at 192.168.1.1. Its password is its own Wi-Fi address (BSSID) without colons. Some units only switch on Wi-Fi after characteristic `0099` was read via Bluetooth LE.

| UDP port | Sent | Meaning |
|---|---|---|
| 61500 | `10 01` | device info, answer `01` + JSON |
| 61500 | `10 03` + 16 bit little endian 0–100 | light |
| 61501 | `20 01` / `20 02` | start / stop video |

Video packets have a 24 byte header (byte 0 frame number, 1 part, 2 number of parts), followed by JPEG data, 640x480.
NeedleCam sends nothing else, in particular no firmware commands.

If your own network also uses 192.168.1.1, only NeedleCam's packets go to the camera.

`python needlecam.py --test IP` runs without Wi-Fi against a simulated camera (`entwicklung/nachgebildete_kamera.py`). Development notes (German): [entwicklung/ENTWICKLUNG.md](entwicklung/ENTWICKLUNG.md).

## License
[PolyForm Noncommercial 1.0.0](LICENSE.md): free for private and other noncommercial use, commercial use is not permitted. Not affiliated with the camera or app manufacturer.

Keywords: ear camera, otoscope, Ohrkamera, EarVision, softish, TXW810, needle camera, pinhole camera, borescope, endoscope, PCB inspection
