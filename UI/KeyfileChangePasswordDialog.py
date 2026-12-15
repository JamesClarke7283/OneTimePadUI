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


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/KeyfileChangePasswordDialog.ui")
class KeyfileChangePassword(Gtk.Window):
    __gtype_name__ = "ChangeKeyfilePassword"

    file_btn = Gtk.Template.Child()
    old_password = Gtk.Template.Child()
    new_password = Gtk.Template.Child()

    def __init__(self, parent=None):
        super().__init__(transient_for=parent)
        self.path = ""
        self.old_password_text = ""
        self.new_password_text = ""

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
    def onOldPasswordChanged(self, editable):
        self.old_password_text = self.old_password.get_text()

    @Gtk.Template.Callback()
    def onNewPasswordChanged(self, editable):
        self.new_password_text = self.new_password.get_text()

    @Gtk.Template.Callback()
    def onCancelClicked(self, button):
        self.destroy()

    @Gtk.Template.Callback()
    def onOkClicked(self, button):
        try:
            keyfile.change_keys_password(self.old_password_text, self.new_password_text, self.path)
        except Exception as e:
            ShowAlert(self, str(e))
            return

        self.destroy()


def main(parent):
    dialog = KeyfileChangePassword(parent)
    dialog.present()
