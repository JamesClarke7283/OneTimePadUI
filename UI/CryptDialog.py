# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Gio', '2.0')

from gi.repository import Gtk
from gi.repository import Gio

from UI.Context import app_settings, RESOURCE_PREFIX
from UI import HelpDialog
from UI import KeyfileChangePasswordDialog, KeyfileUseKeyDialog
from UI.ErrorDialog import ShowAlert
from Core.Constants.Help import CRYPT
from Core.Crypto import OTP
from Core.PrettyPrint import prettyfy, unprettyfy


@Gtk.Template(resource_path=RESOURCE_PREFIX + "/UI/interfaces/CryptDialog.ui")
class CryptDialog(Gtk.Window):
    __gtype_name__ = "CryptDialog"

    output = Gtk.Template.Child()
    key_input = Gtk.Template.Child()
    msg_cipher_input = Gtk.Template.Child()

    def __init__(self, application=None):
        super().__init__(application=application)
        self.otp = OTP.Create(app_settings.get_code_charset(), app_settings.get_text_charset(), app_settings.has_padding)

        # Actions behind the "File" menu (crypt.load-key, crypt.change-password).
        actions = Gio.SimpleActionGroup()
        for name, handler in (("load-key", self.onLoadKeyActivate),
                              ("change-password", self.onChangePasswordActivate)):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", handler)
            actions.add_action(action)
        self.insert_action_group("crypt", actions)

    def get_text(self, text_view):
        text_buffer = text_view.get_buffer()
        start_iter, end_iter = text_buffer.get_start_iter(), text_buffer.get_end_iter()
        text = text_buffer.get_text(start_iter, end_iter, True)
        return text

    @Gtk.Template.Callback()
    def onEncryptClicked(self, button):
        try:
            msg, key = self.get_text(self.msg_cipher_input), self.get_text(self.key_input)

            cipher_text = self.otp.encrypt(msg, unprettyfy(key))

            if app_settings.has_padding:
                cipher_text = prettyfy(cipher_text)

            self.output.get_buffer().set_text(cipher_text)
        except KeyError:
            ShowAlert(self, "Message contains character that is not in textCode character set")
        except Exception as e:
            ShowAlert(self, str(e))

    @Gtk.Template.Callback()
    def onDecryptClicked(self, button):
        cipher_text, key = self.get_text(self.msg_cipher_input), self.get_text(self.key_input)

        plain_text = self.otp.decrypt(unprettyfy(cipher_text), unprettyfy(key))
        self.output.get_buffer().set_text(plain_text)

    @Gtk.Template.Callback()
    def onCopyClicked(self, button):
        self.get_clipboard().set(self.get_text(self.output))

    @Gtk.Template.Callback()
    def onHelpClicked(self, button):
        HelpDialog.main(self, CRYPT)

    @Gtk.Template.Callback()
    def onCloseClicked(self, button):
        self.destroy()

    def onChangePasswordActivate(self, action, parameter):
        KeyfileChangePasswordDialog.main(self)

    def onLoadKeyActivate(self, action, parameter):
        KeyfileUseKeyDialog.main(self, self.onKeyLoaded)

    def onKeyLoaded(self, key):
        self.key_input.get_buffer().set_text(key)


def main(parent):
    dialog = CryptDialog(parent.get_application())
    dialog.present()
