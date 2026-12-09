#!/usr/bin/env bash
# Baut den Windows-Installer von Transkriptor (W01 V2) unter Linux (Cross-Build).
#
# Benoetigt: python3 + pip, curl, unzip, sha256sum, makensis (NSIS 3), x86_64-w64-mingw32-gcc/windres
#   Ubuntu/Debian:  sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip
#
# Ergebnis: dist/Transkriptor-W01-V2-Setup-<version>-x64.exe (+ .sha256)
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(PYTHONPATH="$REPO/src" python3 -c 'import transkriptor; print(transkriptor.__version__)')"
BUILD="$REPO/build/windows"
CACHE="$BUILD/cache"
STAGE="$BUILD/stage"
DIST="$REPO/dist"
SITE="$STAGE/python/Lib/site-packages"

PY_VER="3.12.10"
PY_ZIP="python-${PY_VER}-embed-amd64.zip"
PY_SHA256="4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"

echo "== Transkriptor (W01 V2) ${VERSION}: Windows-Build"
mkdir -p "$CACHE" "$DIST"
if [ -d "$STAGE" ]; then rm -rf -- "${STAGE:?}"; fi
mkdir -p "$STAGE/python" "$STAGE/app" "$STAGE/models/diarization"

echo "-- 1/7 Python ${PY_VER} (embeddable)"
if [ ! -f "$CACHE/$PY_ZIP" ]; then
  curl -fsSL -o "$CACHE/$PY_ZIP" "https://www.python.org/ftp/python/${PY_VER}/${PY_ZIP}"
fi
echo "${PY_SHA256}  $CACHE/$PY_ZIP" | sha256sum -c --quiet -
unzip -q -o "$CACHE/$PY_ZIP" -d "$STAGE/python"
printf 'python312.zip\r\n.\r\nLib\\site-packages\r\n..\\app\r\nimport site\r\n' > "$STAGE/python/python312._pth"

echo "-- 2/7 Python-Pakete (Windows-Wheels)"
python3 -m pip install --quiet --no-compile --disable-pip-version-check \
  --target "$SITE" --platform win_amd64 --python-version 3.12 --implementation cp \
  --abi cp312 --abi abi3 --abi none --only-binary=:all: -r "$REPO/requirements.txt"
rm -rf -- "${SITE:?}/bin" "${SITE:?}/Scripts"
find "$SITE" -name "__pycache__" -type d -prune -exec rm -rf {} +

echo "-- 3/7 PySide6 verschlanken"
python3 "$REPO/installer/trim_pyside.py" "$SITE"
for f in msvcp140.dll msvcp140_1.dll msvcp140_2.dll concrt140.dll vcruntime140_1.dll; do
  [ -f "$STAGE/python/$f" ] || cp "$SITE/PySide6/$f" "$STAGE/python/$f"
done

echo "-- 4/7 Programm"
cp -r "$REPO/src/transkriptor" "$STAGE/app/"
find "$STAGE/app" -name "__pycache__" -type d -prune -exec rm -rf {} +
cp "$REPO/LICENSE" "$STAGE/LICENSE.txt"
cp "$REPO/THIRD_PARTY_NOTICES.md" "$STAGE/THIRD_PARTY_NOTICES.txt"
cp "$REPO/docs/LIESMICH.txt" "$STAGE/LIESMICH.txt"

echo "-- 5/7 Modelle fuer die Sprechererkennung"
PYTHONPATH="$REPO/src" python3 - "$CACHE/diarization" "$STAGE/models/diarization" <<'PYEOF'
import hashlib, os, shutil, sys
from huggingface_hub import hf_hub_download
from transkriptor.engine import DIAR_FILES
cache, target = sys.argv[1], sys.argv[2]
for name, (repo, filename, revision, sha256) in DIAR_FILES.items():
    src = hf_hub_download(repo, filename, revision=revision, cache_dir=cache)
    digest = hashlib.sha256(open(src, "rb").read()).hexdigest()
    if digest != sha256:
        sys.exit(f"Pruefsumme falsch: {filename}")
    shutil.copyfile(src, os.path.join(target, name))
    print("   ", name, "ok")
PYEOF

echo "-- 6/7 Starter (Transkriptor.exe)"
L="$BUILD/launcher"
mkdir -p "$L"
cp "$REPO/installer/launcher/launcher.rc" "$REPO/installer/launcher/app.manifest" "$L/"
cp "$REPO/src/transkriptor/assets/icon.ico" "$L/icon.ico"
(cd "$L" && x86_64-w64-mingw32-windres launcher.rc -O coff -o launcher.res.o)
x86_64-w64-mingw32-gcc -O2 -s -municode -mwindows -static -static-libgcc \
  -o "$STAGE/Transkriptor.exe" "$REPO/installer/launcher/launcher.c" "$L/launcher.res.o" -lshell32

echo "-- 7/7 Installer (NSIS)"
OUT="$DIST/Transkriptor-W01-V2-Setup-${VERSION}-x64.exe"
makensis -V2 -INPUTCHARSET UTF8 \
  -DSTAGE="$STAGE" -DOUTFILE="$OUT" -DICON="$REPO/src/transkriptor/assets/icon.ico" \
  -DLICENSE="$REPO/LICENSE" -DAPPVER="$VERSION" "$REPO/installer/transkriptor.nsi"
(cd "$DIST" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256")
du -sh "$STAGE" "$OUT"
echo "Fertig: $OUT"
