# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import sys

import gi

gi.require_version('Gdk', '4.0')
gi.require_version('Gtk', '4.0')
gi.require_version('Gio', '2.0')

from gi.repository import Gdk
from gi.repository import Gtk
from gi.repository import Gio

from UI.Context import RESOURCE_PREFIX
from UI import MainMenu

APPLICATION_ID = "org.onetimepadui"


class Application(Gtk.Application):

    def __init__(self):
        # NON_UNIQUE: every launch is its own process, so no session D-Bus is needed (Windows, macOS).
        super().__init__(application_id=APPLICATION_ID, flags=Gio.ApplicationFlags.NON_UNIQUE)

    def do_startup(self):
        Gtk.Application.do_startup(self)

        # GTK 4 windows take their icon from the icon theme, so expose the bundled icons to it.
        icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
        icon_theme.add_resource_path(RESOURCE_PREFIX + "/assets/icons")
        Gtk.Window.set_default_icon_name("lock")

    def do_activate(self):
        window = self.get_active_window()
        if window is None:
            window = MainMenu.MainMenu(self)
        window.present()


def main():
    return Application().run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
