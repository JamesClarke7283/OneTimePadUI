# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
"""State shared by every window: the compiled GResource bundle and the user's settings."""
import os
import sys

import gi

gi.require_version('Gio', '2.0')

from gi.repository import Gio

from Core.Constants.Config import path
from Core.Settings import AppSettings, read, write

RESOURCE_PREFIX = "/org/onetimepadui"

# PyInstaller unpacks bundled data files next to the frozen modules (sys._MEIPASS).
base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
resource_path = os.path.join(base_path, 'onetimepadui.gresource')
resource = Gio.Resource.load(resource_path)

Gio.resources_register(resource)

file_path = path()

if file_path.exists() is not True:
    app_settings = AppSettings()
    write(str(file_path), app_settings)
else:
    app_settings = read(file_path)
