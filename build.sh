#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
#
# Builds a stand alone OneTimePadUI with PyInstaller, on Linux, macOS and Windows (MSYS2).
# The result is put in dist/: OneTimePadUI (Linux), OneTimePadUI.exe (Windows) or OneTimePadUI.app (macOS).
#
# GTK 4 and PyGObject are best taken from the system (apt, brew, pacman, ...), so the virtual
# environment is created with access to the system packages (if it does not exist yet).
# Set OTP_NO_VENV=1 to build with the current Python environment as it is (used on MSYS2).
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"

if [ -z "${OTP_NO_VENV:-}" ]
then
    if [ -d venv ]
    then
        echo "Found Virtual Environment"
        source venv/bin/activate
    else
        if [ ! -d .venv ]
        then
            echo "No Virtual Environment found"
            "$PYTHON" -m venv --system-site-packages .venv
        fi
        source .venv/bin/activate
    fi
    PYTHON=python
    echo "Installing dependencies..."
    python -m pip install -r requirements.txt pyinstaller
    if [ "$(uname -s)" = "Darwin" ]
    then
        # Lets PyInstaller convert the icon for the application bundle
        python -m pip install pillow
    fi
fi

echo "Compiling resources..."
glib-compile-resources onetimepadui.gresource.xml --target=onetimepadui.gresource

echo "Building OneTimePadUI..."
"$PYTHON" -m PyInstaller --clean --noconfirm OneTimePadUI.spec
