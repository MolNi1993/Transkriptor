#!/bin/sh
# Transkriptor aus dem Quellcode starten (vorher install.sh ausfuehren)
HERE="$(dirname "$(readlink -f "$0")")"
if [ ! -x "$HERE/.venv/bin/python" ]; then
  echo "[FEHLER] Bitte zuerst install.sh ausfuehren." >&2
  exit 1
fi
PYTHONPATH="$HERE/src" exec "$HERE/.venv/bin/python" -X utf8 -m transkriptor "$@"
