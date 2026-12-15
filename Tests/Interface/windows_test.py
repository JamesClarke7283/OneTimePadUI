# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
"""Smoke test of the GTK 4 interface: every window has to build from its Cambalache made template.

Needs GTK 4, PyNaCl and a display, it is skipped otherwise (set OTP_REQUIRE_UI_TESTS=1 to fail instead).
On a machine without a display run it with "xvfb-run -a python3 -m unittest discover Tests/ -p '*_test.py'".
"""
import os
import sys
import tempfile
import unittest

# The settings file is read (and created) when the interface is imported: keep the test away from the real one
_home = tempfile.TemporaryDirectory()
_old_env = {name: os.environ.get(name) for name in ("HOME", "USERPROFILE")}
os.environ["HOME"] = os.environ["USERPROFILE"] = _home.name

try:
    import gi

    gi.require_version('Gdk', '4.0')
    gi.require_version('Gtk', '4.0')
    from gi.repository import Gdk, GLib, Gtk
    import nacl  # noqa: F401 - used by the key file windows

    if not Gtk.init_check() or Gdk.Display.get_default() is None:
        raise RuntimeError("no display")
    SKIP_REASON = None
except (ImportError, ValueError, RuntimeError) as error:
    SKIP_REASON = f"GTK 4 interface is not available: {error}"
    if os.environ.get("OTP_REQUIRE_UI_TESTS"):
        raise

if SKIP_REASON is None:
    # Not part of the try above: a broken template has to fail the test run, not skip it
    import main
    from UI import (AboutDialog, CryptDialog, GenerateKeyfileDialog, GenerateKeysDialog, HelpDialog,
                    KeyfileChangePasswordDialog, KeyfileUseKeyDialog, PrintDialog, SettingsDialog)
    from UI.Context import app_settings


def tearDownModule():
    for name, value in _old_env.items():
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value
    _home.cleanup()


def text_of(text_view):
    text_buffer = text_view.get_buffer()
    return text_buffer.get_text(text_buffer.get_start_iter(), text_buffer.get_end_iter(), True)


@unittest.skipIf(SKIP_REASON, SKIP_REASON)
class WindowsTest(unittest.TestCase):

    def scenario(self, application):
        """Runs inside the main loop, every yield lets GTK process its events."""
        main_menu = application.get_active_window()
        self.assertEqual(type(main_menu).__name__, "MainMenu")
        yield

        generate_keys = GenerateKeysDialog.GenerateKeysDialog(application)
        generate_keys.present()
        generate_keys.key_length.set_value(40)
        generate_keys.onGenerateClicked(None)
        key = text_of(generate_keys.key_output_view)
        self.assertEqual(len(key.replace(" ", "")), 40)
        yield

        crypt = CryptDialog.CryptDialog(application)
        crypt.present()
        crypt.key_input.get_buffer().set_text(key)
        crypt.msg_cipher_input.get_buffer().set_text("Hello World")
        crypt.onEncryptClicked(None)
        cipher_text = text_of(crypt.output)
        self.assertNotIn("Hello World", cipher_text)
        crypt.msg_cipher_input.get_buffer().set_text(cipher_text)
        crypt.onDecryptClicked(None)
        self.assertTrue(text_of(crypt.output).startswith("Hello World"))
        yield

        settings = SettingsDialog.SettingsDialog(application)
        settings.present()
        self.assertTrue(settings.code_numerical.get_active())
        settings.code_emoji.set_active(True)
        self.assertEqual(app_settings.code_charset, 4)
        settings.code_numerical.set_active(True)
        self.assertEqual(app_settings.code_charset, 3)
        for theme in (2, 1, 0):
            settings.theme_drop_down.set_selected(theme)
            self.assertEqual(app_settings.theme_id, str(theme))
        yield

        print_dialog = PrintDialog.PrintDialog(application)
        print_dialog.present()
        print_dialog.pad_number.set_value(3)
        self.assertEqual(len(print_dialog.text_list), 3)

        others = [
            GenerateKeyfileDialog.GenerateKeyfile(main_menu),
            KeyfileChangePasswordDialog.KeyfileChangePassword(main_menu),
            KeyfileUseKeyDialog.KeyfileUseKey(main_menu, lambda key: None),
            HelpDialog.HelpDialog(main_menu, "Help"),
            AboutDialog.AboutDialog(main_menu),
        ]
        for window in others:
            window.present()
        yield

        for window in others + [print_dialog, settings, crypt, generate_keys]:
            window.destroy()
        yield
        main_menu.close()

    def test_every_window_builds_and_works(self):
        application = main.Application()
        errors = []

        def start(application):
            steps = self.scenario(application)

            def step():
                try:
                    next(steps)
                except StopIteration:
                    return GLib.SOURCE_REMOVE
                except BaseException as error:
                    errors.append(error)
                    application.quit()
                    return GLib.SOURCE_REMOVE
                return GLib.SOURCE_CONTINUE

            GLib.timeout_add(100, step)

        def timeout():
            errors.append(TimeoutError("the interface did not finish in time"))
            application.quit()
            return GLib.SOURCE_REMOVE

        # PyGObject only prints exceptions raised inside GTK callbacks, e.g. a signal handler of a template
        # that does not exist (anymore): collect them, they have to fail the test as well
        excepthook = sys.excepthook
        sys.excepthook = lambda error_type, error, traceback: errors.append(error)
        try:
            application.connect_after("activate", start)
            GLib.timeout_add_seconds(60, timeout)
            application.run([])
        finally:
            sys.excepthook = excepthook

        if errors:
            raise errors[0]


if __name__ == "__main__":
    sys.exit(unittest.main())
