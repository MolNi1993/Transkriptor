#!/usr/bin/env bash
# Baut ein schlankes FFmpeg fuer Windows (nur Einlesen, LGPL-2.1-or-later).
#
# Die PyAV-Wheels bringen ein FFmpeg mit x264 und x265 (beide GPL) mit. Transkriptor liest nur Ton und
# braucht sie nicht. Dieses Skript baut dieselbe FFmpeg-Version ohne GPL-Teile und ohne Encoder;
# swap_ffmpeg.py setzt sie danach an die Stelle der mitgelieferten Dateien.
#
#   installer/build_ffmpeg.sh <arbeitsordner>      Ergebnis: <arbeitsordner>/dll/*.dll
# Benoetigt: git, make, nasm, x86_64-w64-mingw32-gcc
set -euo pipefail

FFMPEG_TAG="n9.0.2"
FFMPEG_COMMIT="946fcce07b6dcd0331c8cc609192aeff5e1924f8"
ZLIB_TAG="v1.3.1"
ZLIB_COMMIT="51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf"

W="$(mkdir -p "$1" && cd "$1" && pwd)"
STAMP="$FFMPEG_COMMIT $ZLIB_COMMIT $(sha256sum "${BASH_SOURCE[0]}" | cut -c1-16)"
if [ -f "$W/dll/.stamp" ] && [ "$(cat "$W/dll/.stamp")" = "$STAMP" ]; then exit 0; fi

fetch() { # Ordner, Adresse, Tag, Commit
  [ -d "$W/$1/.git" ] || git -c advice.detachedHead=false clone -q --depth 1 -b "$3" "$2" "$W/$1"
  [ "$(git -C "$W/$1" rev-parse HEAD)" = "$4" ] || { echo "Falscher Stand: $1" >&2; exit 1; }
}
fetch zlib https://github.com/madler/zlib "$ZLIB_TAG" "$ZLIB_COMMIT"
fetch ffmpeg https://github.com/FFmpeg/FFmpeg "$FFMPEG_TAG" "$FFMPEG_COMMIT"

make -s -C "$W/zlib" -f win32/Makefile.gcc PREFIX=x86_64-w64-mingw32- libz.a
mkdir -p "$W/dep/include" "$W/dep/lib"
cp "$W/zlib/zlib.h" "$W/zlib/zconf.h" "$W/dep/include"
cp "$W/zlib/libz.a" "$W/dep/lib"

rm -rf -- "${W:?}/obj" "${W:?}/out" "${W:?}/dll"
mkdir -p "$W/obj" "$W/dll"
cd "$W/obj"
../ffmpeg/configure --prefix=/ffmpeg --arch=x86_64 --target-os=mingw32 --cross-prefix=x86_64-w64-mingw32- \
  --enable-cross-compile --enable-shared --disable-static --disable-programs --disable-doc --disable-debug \
  --disable-autodetect --disable-network --enable-w32threads --enable-zlib \
  --disable-encoders --enable-encoder=pcm_s16le --disable-muxers --enable-muxer=wav --disable-hwaccels \
  --disable-filters --enable-filter=abuffer,abuffersink,aformat,anull,aresample,buffer,buffersink,format,null,scale \
  --disable-protocols --enable-protocol=file,pipe --disable-indevs --disable-outdevs \
  --extra-cflags="-I../dep/include" --extra-ldflags="-static-libgcc -L../dep/lib" > configure.log
grep -q '#define FFMPEG_LICENSE "LGPL version 2.1 or later"' config.h || { echo "Lizenz ist nicht LGPL-2.1+" >&2; exit 1; }
make -j"$(nproc)" > make.log 2>&1 || { tail -20 make.log >&2; exit 1; }
make install DESTDIR="$W/out" >> make.log 2>&1
cp "$W"/out/ffmpeg/bin/*.dll "$W/dll/"
x86_64-w64-mingw32-strip --strip-unneeded "$W"/dll/*.dll
printf '%s' "$STAMP" > "$W/dll/.stamp"
