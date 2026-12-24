#!/bin/sh
# Baut die ZIP-Dateien fuer ein Release aus dem letzten Commit. Aufruf: entwicklung/pakete.sh ZIELORDNER
set -e
Z=$(realpath "$1"); cd "$(dirname "$0")/.."; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; rm -f "$Z/NeedleCam.zip" "$Z/NeedleCam-Windows.zip"
git archive --format=zip --prefix=NeedleCam/ -o "$Z/NeedleCam.zip" HEAD
git archive --format=tar --prefix=NeedleCam/ HEAD needlecam.py plattform.py plattform_windows.py texte.py icon.png icon.ico klick.wav requirements.txt start.bat LICENSE.md | tar x -C "$T"
printf '%s\r\n' 'NeedleCam for Windows 10/11 (64 bit)' '' \
 'EN: 1. Install Python 3.10 or later including the "py" launcher: https://www.python.org/downloads/windows/' \
 '    2. Unzip this folder to a permanent place.  3. Double-click start.bat (the first start downloads packages).' '' \
 'DE: 1. Python ab 3.10 mit Starter "py" installieren: https://www.python.org/downloads/windows/' \
 '    2. Ordner an einen festen Platz entpacken.  3. start.bat doppelklicken (beim ersten Mal werden Pakete geladen).' '' \
 'https://github.com/JoanMCD/NeedleCam' > "$T/NeedleCam/README.txt"
(cd "$T" && zip -qr "$Z/NeedleCam-Windows.zip" NeedleCam)
