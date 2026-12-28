#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
#
# Program which creates a virtual environment with dependencies (if not exists). And runs the OneTimePadUI program
# GTK 4 and PyGObject are best taken from the system, so the virtual environment can use the system packages.
set -e
cd "$(dirname "$0")"

if [ -d venv ]
then
    echo "Found Virtual Environment"
    source venv/bin/activate
elif [ -d .venv ]
then
    echo "Found Virtual Environment"
    source .venv/bin/activate
else
    echo "No Virtual Environment found"
    python3 -m venv --system-site-packages .venv
    source .venv/bin/activate
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
fi

# Pick up interface changes made with Cambalache (the tool is part of the GLib development tools)
if command -v glib-compile-resources > /dev/null
then
    glib-compile-resources onetimepadui.gresource.xml --target=onetimepadui.gresource
fi

echo "Running OneTimePadUI..."
python3 main.py
