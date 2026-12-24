#!/bin/sh
# Startet NeedleCam. Beim ersten Mal werden die nötigen Pakete in den Ordner .venv geladen und Startsymbole angelegt.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
if [ ! -e .venv/fertig ]; then
  echo "Setup, please wait / Einmalige Einrichtung, bitte warten ..."
  python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt || {
    echo "Setup failed / Einrichtung fehlgeschlagen. Debian/Ubuntu/Mint: sudo apt install python3-venv iw libxcb-cursor0"; exit 1; }
  D="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; mkdir -p "$D"
  printf '[Desktop Entry]\nType=Application\nName=NeedleCam\nComment=Wi-Fi needle inspection camera viewer\nComment[de]=Viewer für WLAN-Nadelkameras\nExec="%s/start.sh"\nIcon=%s/icon.png\nTerminal=false\nCategories=Graphics;Electronics;\nKeywords=camera;inspection;endoscope;borescope;pcb;Kamera;Endoskop;\n' "$PWD" "$PWD" > "$D/needlecam.desktop"
  T=$(xdg-user-dir DESKTOP 2>/dev/null)
  if [ -n "$T" ] && [ "$T" != "$HOME" ] && [ -d "$T" ]; then cp "$D/needlecam.desktop" "$T/" && chmod +x "$T/needlecam.desktop"; gio set "$T/needlecam.desktop" metadata::trusted true 2>/dev/null; fi
  touch .venv/fertig
fi
exec .venv/bin/python needlecam.py "$@"
