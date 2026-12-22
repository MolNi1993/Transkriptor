#!/usr/bin/env bash
# Baut den Windows-Installer von Transkriptor unter Linux (Cross-Build).
#
# Benoetigt: python3 + pip, curl, unzip, sha256sum, makensis (NSIS 3), x86_64-w64-mingw32-gcc/windres
#   fuer FFmpeg ausserdem git, make, nasm und das Python-Paket pefile
#   Ubuntu/Debian:  sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip git make nasm python3-pefile
#
# Ergebnis: dist/<installer_name>.exe (+ .sha256); Namen siehe EDITION in src/transkriptor/__init__.py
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

edition() { PYTHONPATH="$REPO/src" python3 -c 'import sys, transkriptor; print(transkriptor.EDITION[sys.argv[1]].format(version=transkriptor.__version__))' "$1"; }
NAME="$(edition name)"
echo "== ${NAME} ${VERSION}: Windows-Build"
mkdir -p "$CACHE" "$DIST"
if [ -d "$STAGE" ]; then rm -rf -- "${STAGE:?}"; fi
mkdir -p "$STAGE/python" "$STAGE/app" "$STAGE/models/diarization"

echo "-- 1/8 Python ${PY_VER} (embeddable)"
if [ ! -f "$CACHE/$PY_ZIP" ]; then
  curl -fsSL -o "$CACHE/$PY_ZIP" "https://www.python.org/ftp/python/${PY_VER}/${PY_ZIP}"
fi
echo "${PY_SHA256}  $CACHE/$PY_ZIP" | sha256sum -c --quiet -
unzip -q -o "$CACHE/$PY_ZIP" -d "$STAGE/python"
printf 'python312.zip\r\n.\r\nLib\\site-packages\r\n..\\app\r\nimport site\r\n' > "$STAGE/python/python312._pth"

echo "-- 2/8 Python-Pakete (Windows-Wheels)"
python3 -m pip install --quiet --no-compile --disable-pip-version-check \
  --target "$SITE" --platform win_amd64 --python-version 3.12 --implementation cp \
  --abi cp312 --abi abi3 --abi none --only-binary=:all: -r "$REPO/requirements.txt"
rm -rf -- "${SITE:?}/bin" "${SITE:?}/Scripts"
find "$SITE" -name "__pycache__" -type d -prune -exec rm -rf {} +

echo "-- 3/8 FFmpeg ohne GPL-Teile"
"$REPO/installer/build_ffmpeg.sh" "$CACHE/ffmpeg"
python3 "$REPO/installer/swap_ffmpeg.py" "$SITE" "$CACHE/ffmpeg/dll"

echo "-- 4/8 PySide6 verschlanken"
python3 "$REPO/installer/trim_pyside.py" "$SITE"
for f in msvcp140.dll msvcp140_1.dll msvcp140_2.dll concrt140.dll vcruntime140_1.dll; do
  [ -f "$STAGE/python/$f" ] || cp "$SITE/PySide6/$f" "$STAGE/python/$f"
done

echo "-- 5/8 Programm"
cp -r "$REPO/src/transkriptor" "$STAGE/app/"
find "$STAGE/app" -name "__pycache__" -type d -prune -exec rm -rf {} +
cp "$REPO/LICENSE" "$STAGE/LICENSE.txt"
cp "$REPO/THIRD_PARTY_NOTICES.md" "$STAGE/THIRD_PARTY_NOTICES.txt"
cp -r "$REPO/licenses" "$STAGE/licenses"
sed -e "s/@NAME@/${NAME}/" -e "s/@DATADIR@/$(edition data_dir)/g" -e "s/@REMOTE@/$(edition remote_app)/" "$REPO/docs/LIESMICH.txt" > "$STAGE/LIESMICH.txt"
sed -e "s/@NAME@/${NAME}/" -e "s/@DATADIR@/$(edition data_dir)/g" -e "s/@REMOTE@/$(edition remote_app)/" "$REPO/docs/README.txt" > "$STAGE/README.txt"

echo "-- 6/8 Modelle fuer die Sprechererkennung"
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

echo "-- 7/8 Starter (Transkriptor.exe)"
L="$BUILD/launcher"
mkdir -p "$L"
for f in launcher.c launcher.rc app.manifest; do
  sed -e "s/@NAME@/${NAME}/g" -e "s/@PUBLISHER@/$(edition publisher)/g" -e "s/@APP_ID@/$(edition app_id)/g" \
      -e "s/@VERSION_RC@/${VERSION//./,},0/g" -e "s/@VERSION@/${VERSION}/g" "$REPO/installer/launcher/$f" > "$L/$f"
done
cp "$REPO/src/transkriptor/assets/icon.ico" "$L/icon.ico"
(cd "$L" && x86_64-w64-mingw32-windres launcher.rc -O coff -o launcher.res.o)
x86_64-w64-mingw32-gcc -O2 -s -municode -mwindows -static -static-libgcc \
  -o "$STAGE/Transkriptor.exe" "$L/launcher.c" "$L/launcher.res.o" -lshell32

echo "-- 8/8 Installer (NSIS)"
OUT="$DIST/$(edition installer_name).exe"
LANGS=()
if [ "$(edition installer_languages)" = "multi" ]; then LANGS=(-DMULTILANG); fi
makensis -V2 -INPUTCHARSET UTF8 "${LANGS[@]}" -DUNINSTEXE="$(edition uninstaller)" \
  -DSTAGE="$STAGE" -DOUTFILE="$OUT" -DICON="$REPO/src/transkriptor/assets/icon.ico" \
  -DLICENSE="$REPO/LICENSE" -DAPPVER="$VERSION" -DAPPNAME="$NAME" -DFOLDER="$(edition folder)" -DDATADIR="$(edition data_dir)" \
  -DPUBLISHER="$(edition publisher)" -DUNINSTNAME="$(edition uninstall_key)" -DSOURCEURL="$(edition source_url)" \
  "$REPO/installer/transkriptor.nsi"
(cd "$DIST" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256")
du -sh "$STAGE" "$OUT"
echo "Fertig: $OUT"
