# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import gi

gi.require_version('Gtk', '4.0')

from gi.repository import Gtk

from UI.Context import RESOURCE_PREFIX
from UI import GenerateKeysDialog, CryptDialog, SettingsDialog
from UI.ThemeLoader import load_theme


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/MainMenu.ui")
class MainMenu(Gtk.ApplicationWindow):
    __gtype_name__ = "MainMenu"

    def __init__(self, application):
        super().__init__(application=application)
        load_theme()

    @Gtk.Template.Callback()
    def onKeygenClicked(self, button):
        GenerateKeysDialog.main(self)

    @Gtk.Template.Callback()
    def onCryptClicked(self, button):
        CryptDialog.main(self)

    @Gtk.Template.Callback()
    def onSettingsClicked(self, button):
        SettingsDialog.main(self)
