# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import os

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('GLib', '2.0')

from gi.repository import Gtk
from gi.repository import GLib

from UI.Context import RESOURCE_PREFIX
from UI.ErrorDialog import ShowAlert
from Core.KeyFile import core as keyfile


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/KeyfileUseKeyDialog.ui")
class KeyfileUseKey(Gtk.Window):
    __gtype_name__ = "KeyfileUseKey"

    file_btn = Gtk.Template.Child()
    password = Gtk.Template.Child()

    def __init__(self, parent=None, on_key=None):
        super().__init__(transient_for=parent)
        self.path = ""
        self.password_text = ""
        self.on_key = on_key

    @Gtk.Template.Callback()
    def onFileClicked(self, button):
        dialog = Gtk.FileDialog(title="Please choose a keyfile", modal=True)
        dialog.open(self, None, self.onFileSet)

    def onFileSet(self, dialog, result):
        try:
            file = dialog.open_finish(result)
        except GLib.Error:
            # The file dialog was dismissed
            return

        self.path = file.get_path()
        self.file_btn.set_label(os.path.basename(self.path))

    @Gtk.Template.Callback()
    def onPasswordChanged(self, editable):
        self.password_text = self.password.get_text()

    @Gtk.Template.Callback()
    def onCancelClicked(self, button):
        self.destroy()

    @Gtk.Template.Callback()
    def onOkClicked(self, button):
        try:
            key = keyfile.use_key(self.password_text, self.path)
        except Exception as e:
            ShowAlert(self, str(e))
            return

        if self.on_key is not None:
            self.on_key(key)
        self.destroy()


def main(parent, on_key):
    """GTK 4 has no blocking dialog.run(): the key taken from the keyfile is handed to on_key(key)."""
    dialog = KeyfileUseKey(parent, on_key)
    dialog.present()
