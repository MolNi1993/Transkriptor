#!/usr/bin/env bash
# Baut ein schlankes FFmpeg (nur Einlesen, LGPL-2.1-or-later) fuer Windows oder Linux.
#
# Die PyAV-Wheels bringen ein FFmpeg mit x264 und x265 (beide GPL) mit. Transkriptor liest nur Ton und
# braucht sie nicht. Dieses Skript baut dieselbe FFmpeg-Version ohne GPL-Teile und ohne Encoder;
# swap_ffmpeg.py (Windows) bzw. linux/swap_ffmpeg.py setzt sie danach an die Stelle der mitgelieferten Dateien.
#
#   installer/build_ffmpeg.sh <arbeitsordner> [windows|linux]
#   Ergebnis: <arbeitsordner>/dll/*.dll bzw. <arbeitsordner>/lib/*.so.*
# Benoetigt: git, make, nasm und x86_64-w64-mingw32-gcc (Windows) bzw. gcc (Linux)
set -euo pipefail

FFMPEG_TAG="n9.0.2"
FFMPEG_COMMIT="946fcce07b6dcd0331c8cc609192aeff5e1924f8"
ZLIB_TAG="v1.3.1"
ZLIB_COMMIT="51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf"

TARGET="${2:-windows}"
case "$TARGET" in
  windows) RESULT=dll ;;
  linux) RESULT=lib ;;
  *) echo "Unbekanntes Ziel: $TARGET" >&2; exit 1 ;;
esac
W="$(mkdir -p "$1" && cd "$1" && pwd)"
STAMP="$FFMPEG_COMMIT $ZLIB_COMMIT $(sha256sum "${BASH_SOURCE[0]}" | cut -c1-16)"
if [ -f "$W/$RESULT/.stamp" ] && [ "$(cat "$W/$RESULT/.stamp")" = "$STAMP" ]; then exit 0; fi

fetch() { # Ordner, Adresse, Tag, Commit
  [ -d "$W/$1/.git" ] || git -c advice.detachedHead=false clone -q --depth 1 -b "$3" "$2" "$W/$1"
  [ "$(git -C "$W/$1" rev-parse HEAD)" = "$4" ] || { echo "Falscher Stand: $1" >&2; exit 1; }
}
fetch zlib https://github.com/madler/zlib "$ZLIB_TAG" "$ZLIB_COMMIT"
fetch ffmpeg https://github.com/FFmpeg/FFmpeg "$FFMPEG_TAG" "$FFMPEG_COMMIT"

if [ "$TARGET" = windows ]; then
  make -s -C "$W/zlib" -f win32/Makefile.gcc PREFIX=x86_64-w64-mingw32- libz.a
  PLATFORM=(--arch=x86_64 --target-os=mingw32 --cross-prefix=x86_64-w64-mingw32- --enable-cross-compile --enable-w32threads
            --extra-ldflags="-static-libgcc -L../dep/lib")
else
  (cd "$W/zlib" && CFLAGS="-O2 -fPIC" ./configure --static > /dev/null && make -s libz.a)
  PLATFORM=(--enable-pthreads --extra-ldflags="-L../dep/lib")
fi
mkdir -p "$W/dep/include" "$W/dep/lib"
cp "$W/zlib/zlib.h" "$W/zlib/zconf.h" "$W/dep/include"
cp "$W/zlib/libz.a" "$W/dep/lib"

rm -rf -- "${W:?}/obj" "${W:?}/out" "${W:?}/${RESULT:?}"
mkdir -p "$W/obj" "$W/$RESULT"
cd "$W/obj"
../ffmpeg/configure --prefix=/ffmpeg "${PLATFORM[@]}" \
  --enable-shared --disable-static --disable-programs --disable-doc --disable-debug \
  --disable-autodetect --disable-network --enable-zlib \
  --disable-encoders --enable-encoder=pcm_s16le --disable-muxers --enable-muxer=wav --disable-hwaccels \
  --disable-filters --enable-filter=abuffer,abuffersink,aformat,anull,aresample,buffer,buffersink,format,null,scale \
  --disable-protocols --enable-protocol=file,pipe --disable-indevs --disable-outdevs \
  --extra-cflags="-I../dep/include" > configure.log
grep -q '#define FFMPEG_LICENSE "LGPL version 2.1 or later"' config.h || { echo "Lizenz ist nicht LGPL-2.1+" >&2; exit 1; }
make -j"$(nproc)" > make.log 2>&1 || { tail -20 make.log >&2; exit 1; }
make install DESTDIR="$W/out" >> make.log 2>&1
if [ "$TARGET" = windows ]; then
  cp "$W"/out/ffmpeg/bin/*.dll "$W/dll/"
  x86_64-w64-mingw32-strip --strip-unneeded "$W"/dll/*.dll
else
  for lib in "$W"/out/ffmpeg/lib/lib*.so; do   # unter dem Namen ablegen, den der Lader sucht (libavcodec.so.63)
    cp -L "$lib" "$W/lib/$(objdump -p "$lib" | awk '$1 == "SONAME" { print $2 }')"
  done
  strip --strip-unneeded "$W"/lib/*.so.*
fi
printf '%s' "$STAMP" > "$W/$RESULT/.stamp"
