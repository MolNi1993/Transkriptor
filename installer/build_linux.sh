#!/usr/bin/env bash
# Baut AppImage und .deb-Paket von Transkriptor. Benoetigt nur Docker (oder Podman: DOCKER=podman).
#
# Ergebnis: dist/Transkriptor-v<version>-linux-x86_64.AppImage und dist/transkriptor_<version>_amd64.deb
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOCKER="${DOCKER:-docker}"
"$DOCKER" build -q -t transkriptor-build "$REPO/installer/linux"
"$DOCKER" run --rm -v "$REPO:/src" -w /src -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" transkriptor-build installer/linux/build.sh
