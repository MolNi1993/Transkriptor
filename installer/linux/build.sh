#!/usr/bin/env bash
# Baut AppImage und .deb-Paket. Laeuft im Container aus installer/linux/Dockerfile, siehe installer/build_linux.sh.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
HERE="$REPO/installer/linux"
BUILD="${BUILD_DIR:-$REPO/build/linux}"
CACHE="$BUILD/cache"
STAGE="$BUILD/stage"
DIST="${DIST_DIR:-$REPO/dist}"
PY="$STAGE/python/bin/python3.12"
SITE="$STAGE/python/lib/python3.12/site-packages"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$REPO/src/transkriptor/__init__.py")"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(stat -c %Y "$REPO/src/transkriptor/__init__.py")}" LC_ALL=C.UTF-8

PY_URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.12.16%2B20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz"
PY_SHA256="482ab7e324d42b0701f9ae88a8a86e9591b84a9a89d69e91d760796474609aad"
RUNTIME_URL="https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-x86_64"
RUNTIME_SHA256="2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d"
NOTO="https://raw.githubusercontent.com/notofonts/notofonts.github.io/fbe71b8489db71939ab646f91dd3fb6e8d9cdc82/fonts"
NOTO_CJK="https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/Sans/SubsetOTF/SC"

fetch() { # Zieldatei, Adresse, SHA-256
  [ -f "$1" ] || { curl -fsSL --retry 3 -o "$1.part" "$2" && mv "$1.part" "$1"; }
  echo "$3  $1" | sha256sum -c --quiet -
}

echo "== Transkriptor ${VERSION}: Linux-Build"
mkdir -p "$CACHE/fonts" "$DIST"
if [ -d "$STAGE" ]; then rm -rf -- "${STAGE:?}"; fi
mkdir -p "$STAGE/lib" "$STAGE/fonts" "$STAGE/models/diarization" "$STAGE/licenses"

echo "-- 1/9 Python"
fetch "$CACHE/python.tar.gz" "$PY_URL" "$PY_SHA256"
tar -xzf "$CACHE/python.tar.gz" -C "$STAGE"

echo "-- 2/9 Python-Pakete"
"$PY" -m pip install --quiet --no-compile --disable-pip-version-check --root-user-action=ignore --only-binary=:all: \
  --cache-dir "$CACHE/pip" -r "$REPO/requirements.txt"

echo "-- 3/9 FFmpeg ohne GPL-Teile"
"$REPO/installer/build_ffmpeg.sh" "$CACHE/ffmpeg" linux
"$PY" -I "$HERE/swap_ffmpeg.py" "$SITE" "$CACHE/ffmpeg/lib"

echo "-- 4/9 Modelle fuer die Sprechererkennung"
PYTHONPATH="$REPO/src" "$PY" - "$CACHE/diarization" "$STAGE/models/diarization" <<'PYEOF'
import os, shutil, sys
from transkriptor.engine import DIAR_FILES, ensure_diarization_models
cache, target = sys.argv[1:]
ensure_diarization_models([cache], cache)   # laedt mit fester Revision und prueft SHA-256
for name in DIAR_FILES:
    shutil.copyfile(os.path.join(cache, name), os.path.join(target, name))
PYEOF

echo "-- 5/9 Verschlanken"
"$PY" -I "$HERE/trim.py" "$STAGE"

echo "-- 6/9 Programm, Schriften, Hilfsbibliotheken"
mkdir -p "$STAGE/app"
cp -r "$REPO/src/transkriptor" "$STAGE/app/"
rm -f -- "$STAGE/app/transkriptor/edition.json" "$STAGE/app/transkriptor/remote/winconf.py" "$STAGE/app/transkriptor/assets/icon.ico"
echo "../../../../app" > "$SITE/transkriptor.pth"
install -m 755 "$HERE/transkriptor" "$STAGE/transkriptor"
while read -r name sha; do
  case "$name" in *SC-*) url="$NOTO_CJK/$name" ;; *) url="$NOTO/${name%%-*}/hinted/ttf/$name" ;; esac
  fetch "$CACHE/fonts/$name" "$url" "$sha"
  install -m 644 "$CACHE/fonts/$name" "$STAGE/fonts/$name"
done < "$HERE/fonts.txt"
cp "$REPO"/licenses/*.txt "$STAGE/licenses/"
# Ersatz fuer Bibliotheken, die auf manchen Systemen fehlen (linux.preload_libraries nimmt zuerst die des Systems)
"$PY" -I - "$REPO/src/transkriptor/linux.py" "$STAGE/lib" "$STAGE/licenses" <<'PYEOF'
import ast, glob, os, shutil, subprocess, sys
tree = ast.parse(open(sys.argv[1], encoding="utf-8").read())
names = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "FALLBACK_LIBS")
for name in names:
    shutil.copyfile(os.path.realpath("/usr/lib64/" + name), os.path.join(sys.argv[2], name))
    os.chmod(os.path.join(sys.argv[2], name), 0o755)
    package = subprocess.run(["rpm", "-qf", "--qf", "%{NAME}", "/usr/lib64/" + name], check=True, capture_output=True, text=True).stdout
    target = os.path.join(sys.argv[3], package + ".txt")
    source = {"libX11-xcb": "libX11-common", "libxkbcommon-x11": "libxkbcommon"}.get(package, package)
    texts = [t for d in ("licenses", "doc") for n in ("COPYING", "LICENSE") for t in glob.glob(f"/usr/share/{d}/{source}/{n}*")]
    if texts:
        shutil.copyfile(texts[0], target)
    elif not os.path.exists(target):   # libxcb, xcb-util-keysyms: Text liegt im Ordner licenses des Projekts
        sys.exit(f"Lizenztext fehlt: {package}")
PYEOF
cp "$REPO/LICENSE" "$STAGE/LICENSE"
cp "$REPO/THIRD_PARTY_NOTICES.md" "$STAGE/THIRD_PARTY_NOTICES.md"
find "$STAGE" -name "__pycache__" -type d -prune -exec rm -rf {} +
"$PY" -I -m compileall -q -j 0 --invalidation-mode unchecked-hash "$STAGE/python/lib/python3.12" "$STAGE/app" -s "$STAGE" || true
find "$STAGE" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +

echo "-- 7/9 Pruefung"
"$PY" -B -I "$REPO/tools/check_linux_bundle.py" "$STAGE"

ID="$(sed -n 's/.*"linux_app_id": "\([^"]*\)".*/\1/p' "$REPO/src/transkriptor/__init__.py")"
desktop() { PYTHONPATH="$REPO/src" PYTHONDONTWRITEBYTECODE=1 "$PY" -c 'import sys; from transkriptor import linux; print(linux.desktop_entry("%F", command=sys.argv[1]), end="")' "$1"; }

echo "-- 8/9 AppImage"
fetch "$CACHE/runtime-x86_64" "$RUNTIME_URL" "$RUNTIME_SHA256"
APPDIR="$BUILD/AppDir"
rm -rf -- "${APPDIR:?}"
cp -a "$STAGE" "$APPDIR"
ln -s transkriptor "$APPDIR/AppRun"
desktop transkriptor > "$APPDIR/$ID.desktop"
cp "$REPO/src/transkriptor/assets/icon-512.png" "$APPDIR/$ID.png"
ln -s "$ID.png" "$APPDIR/.DirIcon"
mkdir -p "$APPDIR/usr/share/metainfo"
sed -e "s/@VERSION@/$VERSION/" "$HERE/metainfo.xml" > "$APPDIR/usr/share/metainfo/$ID.metainfo.xml"
OUT="$DIST/Transkriptor-v${VERSION}-linux-x86_64.AppImage"
rm -f -- "$BUILD/app.squashfs"
env -u SOURCE_DATE_EPOCH mksquashfs "$APPDIR" "$BUILD/app.squashfs" -quiet -no-progress -noappend -all-root -no-xattrs -comp zstd -Xcompression-level 19 -b 1M \
  -mkfs-time "$SOURCE_DATE_EPOCH" -all-time "$SOURCE_DATE_EPOCH"
cat "$CACHE/runtime-x86_64" "$BUILD/app.squashfs" > "$OUT"
chmod 755 "$OUT"

echo "-- 9/9 .deb-Paket"
ROOT="$BUILD/deb"
rm -rf -- "${ROOT:?}"
mkdir -p "$ROOT/data/opt" "$ROOT/data/usr/bin" "$ROOT/data/usr/share/applications" "$ROOT/data/usr/share/metainfo" \
  "$ROOT/data/usr/share/icons/hicolor/512x512/apps" "$ROOT/data/usr/share/doc/transkriptor" "$ROOT/control"
cp -a "$STAGE" "$ROOT/data/opt/transkriptor"
ln -s /opt/transkriptor/transkriptor "$ROOT/data/usr/bin/transkriptor"
desktop transkriptor > "$ROOT/data/usr/share/applications/$ID.desktop"
cp "$APPDIR/usr/share/metainfo/$ID.metainfo.xml" "$ROOT/data/usr/share/metainfo/"
cp "$REPO/src/transkriptor/assets/icon-512.png" "$ROOT/data/usr/share/icons/hicolor/512x512/apps/$ID.png"
cat "$REPO/LICENSE" <(printf '\n\nThird-party components: /opt/transkriptor/THIRD_PARTY_NOTICES.md and /opt/transkriptor/licenses\n') > "$ROOT/data/usr/share/doc/transkriptor/copyright"
gzip -9nc "$REPO/CHANGELOG.md" > "$ROOT/data/usr/share/doc/transkriptor/changelog.gz"
sed -e "s/@VERSION@/$VERSION/" -e "s/@SIZE@/$(du -sk "$ROOT/data" | cut -f1)/" "$HERE/control" > "$ROOT/control/control"
(cd "$ROOT/data" && find . -type f -printf '%P\0' | sort -z | xargs -0 md5sum) > "$ROOT/control/md5sums"
chmod -R u+rwX,go+rX,go-w "$ROOT"
pack() { tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$SOURCE_DATE_EPOCH" -C "$1" -cf - . ; }
echo "2.0" > "$ROOT/debian-binary"
pack "$ROOT/control" | xz -6 > "$ROOT/control.tar.xz"
pack "$ROOT/data" | xz -6 -T0 > "$ROOT/data.tar.xz"
DEB="$DIST/transkriptor_${VERSION}_amd64.deb"
rm -f -- "$DEB"
(cd "$ROOT" && ar rcD "$DEB" debian-binary control.tar.xz data.tar.xz)

if [ -n "${HOST_UID:-}" ]; then chown -R "$HOST_UID:$HOST_GID" "$BUILD" "$DIST"; fi
du -sh "$STAGE" "$OUT" "$DEB"
echo "Fertig: $DIST"
