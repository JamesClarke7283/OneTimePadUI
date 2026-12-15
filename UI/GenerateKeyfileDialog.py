# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import os

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('GLib', '2.0')

from gi.repository import Gtk
from gi.repository import GLib

from UI.Context import app_settings, RESOURCE_PREFIX
from UI.ErrorDialog import ShowAlert
from Core.KeyFile import core as keyfile
from Core.Crypto.Keys.Generate import key_stream, key_stream_device


def BulkGenKeys(length, quantity):
    keys = []
    for i in range(quantity):
        if app_settings.rng_device_path is None or app_settings.rng_device_path == "None":
            key = key_stream(length, app_settings.get_code_charset())
        else:
            key = key_stream_device(length, app_settings.rng_device_path,
                                    app_settings.get_code_charset())
        keys.append(key)
    return keys


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/GenerateKeyfileDialog.ui")
class GenerateKeyfile(Gtk.Window):
    __gtype_name__ = "GenerateKeyfile"

    key_length = Gtk.Template.Child()
    key_quantity = Gtk.Template.Child()
    key_password = Gtk.Template.Child()
    file_btn = Gtk.Template.Child()

    def __init__(self, parent=None):
        super().__init__(transient_for=parent)
        self.path = ""
        self.length = self.key_length.get_value_as_int()
        self.quantity = self.key_quantity.get_value_as_int()
        self.password = self.key_password.get_text()

    @Gtk.Template.Callback()
    def onFileClicked(self, widget):
        dialog = Gtk.FileDialog(title="Please choose a file to save", modal=True)
        dialog.save(self, None, self.onFileChosen)

    def onFileChosen(self, dialog, result):
        try:
            file = dialog.save_finish(result)
        except GLib.Error:
            # The file dialog was dismissed
            return

        self.path = file.get_path()
        self.file_btn.set_label(os.path.basename(self.path))

    @Gtk.Template.Callback()
    def onLengthChanged(self, length_spin_button):
        self.length = length_spin_button.get_value_as_int()

    @Gtk.Template.Callback()
    def onQuantityChanged(self, quantity_spin_button):
        self.quantity = quantity_spin_button.get_value_as_int()

    @Gtk.Template.Callback()
    def onPasswordChanged(self, editable):
        self.password = self.key_password.get_text()

    @Gtk.Template.Callback()
    def onCancelClicked(self, button):
        self.destroy()

    @Gtk.Template.Callback()
    def onOkClicked(self, button):
        try:
            keys = BulkGenKeys(self.length, self.quantity)
            keyfile.save_keys(self.password, keys, self.path)
        except Exception as e:
            ShowAlert(self, str(e))
            return

        self.destroy()


def main(parent):
    dialog = GenerateKeyfile(parent)
    dialog.present()
