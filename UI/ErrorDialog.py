# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


def ShowAlert(parent, text):
    dialog = Gtk.AlertDialog(message="ERROR", detail=text, modal=True)
    dialog.show(parent)
