# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import os

import gi

gi.require_version('Gtk', '4.0')

from gi.repository import Gtk

from UI.Context import app_settings, RESOURCE_PREFIX
from UI import AboutDialog, HelpDialog
from UI.ThemeLoader import load_theme
from Core import RNGDevice
from Core.Constants.Help import SETTINGS
from Core.Constants import Config
from Core.Settings import CharsetTypes, write


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/SettingsDialog.ui")
class SettingsDialog(Gtk.Window):
    __gtype_name__ = "SettingsDialog"

    text_upper_lower_num_spc_punc = Gtk.Template.Child()
    text_upper_lower_num = Gtk.Template.Child()
    text_upper_num = Gtk.Template.Child()
    text_numerical = Gtk.Template.Child()
    text_custom_btn = Gtk.Template.Child()
    text_custom = Gtk.Template.Child()

    code_upper_lower_num = Gtk.Template.Child()
    code_upper_num = Gtk.Template.Child()
    code_numerical = Gtk.Template.Child()
    code_emoji = Gtk.Template.Child()
    code_custom_btn = Gtk.Template.Child()
    code_custom = Gtk.Template.Child()

    rng_device_drop_down = Gtk.Template.Child()
    rng_device_list = Gtk.Template.Child()
    has_padding = Gtk.Template.Child()
    theme_drop_down = Gtk.Template.Child()
    has_pretty_print = Gtk.Template.Child()

    def __init__(self, application=None):
        super().__init__(application=application)

        # Lets the (long) device list be filtered by typing in the drop down's search entry
        self.rng_device_drop_down.set_expression(Gtk.PropertyExpression.new(Gtk.StringObject, None, "string"))

        if os.name == "posix":
            for device in RNGDevice.list():
                self.rng_device_list.append(str(device))
        else:
            self.rng_device_drop_down.set_sensitive(False)

        self.load_config()

    def load_config(self):
        self.has_pretty_print.set_active(app_settings.has_pretty_print)
        self.has_padding.set_active(app_settings.has_padding)

        self.code_custom.set_text(",".join(app_settings.code_charset_custom))
        self.text_custom.set_text(",".join(app_settings.text_charset_custom))

        match app_settings.text_charset:
            case CharsetTypes.UPPER_LOWER_NUMERIC_PUNC_SPC:
                self.text_upper_lower_num_spc_punc.set_active(True)
            case CharsetTypes.UPPER_LOWER_NUMERIC:
                self.text_upper_lower_num.set_active(True)
            case CharsetTypes.UPPER_NUMERIC:
                self.text_upper_num.set_active(True)
            case CharsetTypes.NUMERIC:
                self.text_numerical.set_active(True)
            case _:
                self.text_custom_btn.set_active(True)

        match app_settings.code_charset:
            case CharsetTypes.EMOJI:
                self.code_emoji.set_active(True)
            case CharsetTypes.UPPER_LOWER_NUMERIC:
                self.code_upper_lower_num.set_active(True)
            case CharsetTypes.UPPER_NUMERIC:
                self.code_upper_num.set_active(True)
            case CharsetTypes.NUMERIC:
                self.code_numerical.set_active(True)
            case _:
                self.code_custom_btn.set_active(True)

        self.select_rng_device(app_settings.rng_device_path)

        theme_id = str(app_settings.theme_id)
        self.theme_drop_down.set_selected(int(theme_id) if theme_id in ("1", "2") else 0)
        load_theme()

    def select_rng_device(self, device_path):
        """Selects the saved RNG device by its path, the order of the device list is not stable between runs."""
        if device_path is None or device_path == "None":
            self.rng_device_drop_down.set_selected(0)
            return

        for position in range(self.rng_device_list.get_n_items()):
            if self.rng_device_list.get_string(position) == device_path:
                self.rng_device_drop_down.set_selected(position)
                return

        # Keep a saved device that is not in the list (anymore) instead of silently dropping it
        self.rng_device_list.append(device_path)
        self.rng_device_drop_down.set_selected(self.rng_device_list.get_n_items() - 1)

    @Gtk.Template.Callback()
    def onAboutClicked(self, button):
        AboutDialog.main(self)

    @Gtk.Template.Callback()
    def onSaveClicked(self, button):
        write(str(Config.path()), app_settings)
        self.destroy()

    @Gtk.Template.Callback()
    def onHelpClicked(self, button):
        HelpDialog.main(self, SETTINGS)

    @Gtk.Template.Callback()
    def onRNGDeviceChanged(self, drop_down, param):
        device = drop_down.get_selected_item()
        if device is None:
            return

        app_settings.rng_device_path = device.get_string()
        app_settings.rng_device_id = str(drop_down.get_selected())

    @Gtk.Template.Callback()
    def onTextUpperLowerNumSPCPuncToggled(self, button):
        if button.get_active():
            app_settings.text_charset = CharsetTypes.UPPER_LOWER_NUMERIC_PUNC_SPC
            self.text_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onTextUpperLowerNumToggled(self, button):
        if button.get_active():
            app_settings.text_charset = CharsetTypes.UPPER_LOWER_NUMERIC
            self.text_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onTextUpperNumToggled(self, button):
        if button.get_active():
            app_settings.text_charset = CharsetTypes.UPPER_NUMERIC
            self.text_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onTextNumericalToggled(self, button):
        if button.get_active():
            app_settings.text_charset = CharsetTypes.NUMERIC
            self.text_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onTextCustomBtnToggled(self, button):
        if button.get_active():
            app_settings.text_charset = CharsetTypes.CUSTOM
            self.text_custom.set_editable(True)

    @Gtk.Template.Callback()
    def onCodeUpperLowerNumToggled(self, button):
        if button.get_active():
            app_settings.code_charset = CharsetTypes.UPPER_LOWER_NUMERIC
            self.code_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onCodeUpperNumToggled(self, button):
        if button.get_active():
            app_settings.code_charset = CharsetTypes.UPPER_NUMERIC
            self.code_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onCodeNumericalToggled(self, button):
        if button.get_active():
            app_settings.code_charset = CharsetTypes.NUMERIC
            self.code_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onCodeEmojiToggled(self, button):
        if button.get_active():
            app_settings.code_charset = CharsetTypes.EMOJI
            self.code_custom.set_editable(False)

    @Gtk.Template.Callback()
    def onCodeCustomBtnToggled(self, button):
        if button.get_active():
            app_settings.code_charset = CharsetTypes.CUSTOM
            self.code_custom.set_editable(True)

    @Gtk.Template.Callback()
    def onHasPaddingStateSet(self, switch, state):
        app_settings.has_padding = state

    @Gtk.Template.Callback()
    def onHasPrettyPrintStateSet(self, switch, state):
        app_settings.has_pretty_print = state

    @Gtk.Template.Callback()
    def onTextCustomChanged(self, editable):
        app_settings.text_charset_custom = self.text_custom.get_text().split(",")

    @Gtk.Template.Callback()
    def onCodeCustomChanged(self, editable):
        app_settings.code_charset_custom = self.code_custom.get_text().split(",")

    @Gtk.Template.Callback()
    def onThemeChanged(self, drop_down, param):
        app_settings.theme_id = str(drop_down.get_selected())
        load_theme()


def main(parent):
    dialog = SettingsDialog(parent.get_application())
    dialog.present()
