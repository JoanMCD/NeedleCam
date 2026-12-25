# Changelog

## 0.4.0 (2026-12-25)
- New: button "Camera off". It turns off the light and disconnects, the camera then switches itself off after about 2 minutes. "Connect" connects again.
- New: optional automatic switch-off when the camera has not been moved for 2 to 30 minutes (motion sensor)
- New: settings page (menu ☰) for image, photo, switch-off and cameras
- Fixed: a newly confirmed camera was not saved until another setting was changed

Tested with a simulated camera on Linux. Not yet tested with a real camera.

## 0.3.0 (2026-12-24)
- New: keep the image upright using the camera's motion sensor. Photos are saved the same way.
- New: orientation arrow, shows where the camera button points
- New: automatic photo when the image is still for 3 seconds. Fires once per subject and uses the motion sensor to tell a steady hand from movement.
- New cameras are shown upright when the button points up
- README: controls, camera button and lights explained
- Developers: `entwicklung/winkel_messen.py` shows and records the sensor angle, the packet format is described in `ENTWICKLUNG.md`

Tested with two real cameras on Linux. Not yet tested on Windows and macOS.

## 0.2.1 (2026-12-24)
- First public release: live image, photos with context menu, shutter sound, several cameras with their own name and rotation, light control, battery level, six languages
