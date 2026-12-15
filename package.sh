#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
#
# Packs what build.sh made, together with the licenses, into one release archive:
#
#     release/OneTimePadUI-<version>-<linux|macos|windows>-<architecture>.<tar.gz|zip>
#
# Usage: ./package.sh <version>
set -euo pipefail
cd "$(dirname "$0")"

VERSION="${1:?Usage: ./package.sh <version>}"

case "$(uname -s)" in
    Linux) OS=linux ;;
    Darwin) OS=macos ;;
    MINGW* | MSYS* | CYGWIN*) OS=windows ;;
    *) OS="$(uname -s | tr '[:upper:]' '[:lower:]')" ;;
esac

NAME="OneTimePadUI-$VERSION-$OS-$(uname -m)"

rm -rf "release/$NAME"
mkdir -p "release/$NAME"
cp LICENSE "release/$NAME/LICENSE"
# The icons are Feather icons (MIT license), their notice has to go along with them
cp assets/icons/LICENCE "release/$NAME/LICENSE-icons"

case "$OS" in
    macos)
        cp -R dist/OneTimePadUI.app "release/$NAME/"
        # ditto keeps the symbolic links and the signature of the application bundle intact
        (cd release && ditto -c -k --sequesterRsrc --keepParent "$NAME" "$NAME.zip")
        ;;
    windows)
        cp dist/OneTimePadUI.exe "release/$NAME/"
        (cd release && python -m zipfile -c "$NAME.zip" "$NAME")
        ;;
    *)
        cp dist/OneTimePadUI "release/$NAME/"
        tar -C release -czf "release/$NAME.tar.gz" "$NAME"
        ;;
esac

rm -rf "release/$NAME"
echo "Packed:"
ls -l release
