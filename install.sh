#!/bin/sh
# Transkriptor aus dem Quellcode einrichten (Python 3.12 oder neuer, 64 Bit).
# Fuer normale Nutzung genuegt das AppImage oder das .deb-Paket aus den GitHub-Releases.
set -e
cd "$(dirname "$(readlink -f "$0")")"
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 12))' 2>/dev/null || {
  echo "[FEHLER] Python 3.12 oder neuer wird gebraucht (anderen Interpreter angeben: PYTHON=python3.13 ./install.sh)" >&2
  exit 1
}
"$PYTHON" -m venv .venv || { echo "[FEHLER] venv fehlt. Debian/Ubuntu: sudo apt install python3-venv" >&2; exit 1; }
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
echo
echo "Fertig. Starten mit: ./start.sh"
