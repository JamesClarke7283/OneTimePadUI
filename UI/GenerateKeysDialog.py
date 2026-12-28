# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import os

import gi

gi.require_version('Gtk', '4.0')

from gi.repository import Gtk

from UI.Context import app_settings, RESOURCE_PREFIX
from UI import PrintDialog, HelpDialog, GenerateKeyfileDialog
from Core.Constants.Help import GENERATE_KEYS
from Core.Crypto.Keys import Generate
from Core.PrettyPrint import prettyfy
from Core.Constants import Config
from Core.Settings import write


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/GenerateKeysDialog.ui")
class GenerateKeysDialog(Gtk.Window):
    __gtype_name__ = "GenerateKeysDialog"

    key_output_view = Gtk.Template.Child()
    key_length = Gtk.Template.Child()
    print_btn = Gtk.Template.Child()

    def __init__(self, application=None):
        super().__init__(application=application)

        self.key_length.set_value(app_settings.key_length)

        if os.name != "posix":
            self.print_btn.set_sensitive(False)

    @Gtk.Template.Callback()
    def onGenerateClicked(self, button):
        key = ""

        if app_settings.rng_device_path is None or app_settings.rng_device_path == "None":
            key = Generate.key_stream(app_settings.key_length, app_settings.get_code_charset())
        else:
            key = Generate.key_stream_device(app_settings.key_length, app_settings.rng_device_path,
                                             app_settings.get_code_charset())

        if app_settings.has_pretty_print:
            key = prettyfy(key)

        self.key_output_view.get_buffer().set_text(key)

    @Gtk.Template.Callback()
    def onCopyClicked(self, button):
        textbuffer = self.key_output_view.get_buffer()
        start_iter, end_iter = textbuffer.get_start_iter(), textbuffer.get_end_iter()
        text = textbuffer.get_text(start_iter, end_iter, True)
        self.get_clipboard().set(text)

    @Gtk.Template.Callback()
    def onPrintClicked(self, button):
        PrintDialog.main(self)

    @Gtk.Template.Callback()
    def onFileClicked(self, button):
        GenerateKeyfileDialog.main(self)

    @Gtk.Template.Callback()
    def onHelpClicked(self, button):
        HelpDialog.main(self, GENERATE_KEYS)

    @Gtk.Template.Callback()
    def onCloseClicked(self, button):
        self.destroy()

    @Gtk.Template.Callback()
    def onKeyLengthValueChanged(self, spin_button):
        app_settings.key_length = spin_button.get_value_as_int()
        write(str(Config.path()), app_settings)


def main(parent):
    dialog = GenerateKeysDialog(parent.get_application())
    dialog.present()
