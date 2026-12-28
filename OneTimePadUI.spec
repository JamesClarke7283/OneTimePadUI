# -*- mode: python ; coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
#
# PyInstaller build description, used by build.sh on Linux, macOS and Windows (MSYS2):
#
#     glib-compile-resources onetimepadui.gresource.xml --target=onetimepadui.gresource
#     pyinstaller --clean --noconfirm OneTimePadUI.spec
#
# Linux and Windows get a single executable (dist/OneTimePadUI[.exe]), macOS an application
# bundle (dist/OneTimePadUI.app).
import ctypes.util
import importlib.util
import os
import sys

sys.path.insert(0, SPECPATH)
from Core.Constants import About

NAME = "OneTimePadUI"
ICON = "assets/icons/lock.ico"

if sys.platform == "darwin":
    # The typelibs of conda-forge name their libraries without a directory. PyInstaller looks these
    # up with find_library, which only knows the directories of the system on macOS.
    find_system_library = ctypes.util.find_library

    def find_library(name):
        for file_name in (name, name + ".dylib"):
            path = os.path.join(sys.base_prefix, "lib", file_name)
            if os.path.isfile(path):
                return path
        return find_system_library(name)

    ctypes.util.find_library = find_library

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    # Compiled GResource bundle: the Cambalache made GTK 4 interfaces, the icons and the themes
    datas=[("onetimepadui.gresource", ".")],
    hiddenimports=[
        # PyNaCl loads its libsodium binding through cffi
        "cffi", "_cffi_backend",
        # pycairo and its PyGObject bridge, only reached at run time when printing (PangoCairo)
        "cairo", "gi._gi_cairo",
    ],
    hookspath=[],
    hooksconfig={
        "gi": {
            # The typelibs to bundle, PyInstaller would default to GTK 3 otherwise
            "module-versions": {"Gtk": "4.0", "Gdk": "4.0"},
            # Do not ship every icon theme installed on the build machine
            "icons": ["Adwaita"],
            "themes": ["Adwaita"],
        },
    },
    runtime_hooks=[],
    excludes=["tkinter"],
    noarchive=False,
)
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name=NAME,
        console=False,
        upx=False,
    )
    coll = COLLECT(exe, a.binaries, a.datas, upx=False, name=NAME)
    app = BUNDLE(
        coll,
        name=NAME + ".app",
        # PyInstaller needs Pillow to turn the .ico into the .icns macOS wants
        icon=ICON if importlib.util.find_spec("PIL") else None,
        bundle_identifier="org.onetimepadui",
        version=About.VERSION,
        info_plist={
            "CFBundleDisplayName": "One Time Pad UI",
            "NSHighResolutionCapable": True,
            "NSHumanReadableCopyright": About.COPYRIGHT,
        },
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name=NAME,
        # No console window on Windows, the application only has a graphical interface
        console=False,
        upx=False,
        icon=ICON if sys.platform == "win32" else None,
    )
