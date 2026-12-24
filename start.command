#!/bin/sh
# Startet NeedleCam unter macOS (ungetestet). Beim ersten Mal werden die nötigen Pakete in den Ordner .venv geladen.
cd "$(dirname "$0")" || exit 1
if [ ! -e .venv/fertig ]; then
  echo "Setup, please wait / Einmalige Einrichtung, bitte warten ..."
  python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt || {
    echo "Setup failed / Einrichtung fehlgeschlagen. Python: https://www.python.org/downloads/macos/"; exit 1; }
  touch .venv/fertig
fi
exec .venv/bin/python needlecam.py "$@"
