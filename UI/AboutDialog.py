# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import gi

gi.require_version('Gdk', '4.0')
gi.require_version('Gtk', '4.0')

from gi.repository import Gdk
from gi.repository import Gtk

from UI.Context import RESOURCE_PREFIX
from Core.Constants import About


class AboutDialog(Gtk.AboutDialog):

    def __init__(self, parent):
        super().__init__(title="About", transient_for=parent)
        self.set_default_size(400, 450)
        self.set_program_name(About.PROGRAM_NAME)
        self.set_version(About.VERSION)
        self.set_logo(Gdk.Texture.new_from_resource(RESOURCE_PREFIX + "/assets/icons/lock.png"))
        self.set_website(About.WEBSITE)
        self.set_comments(About.COMMENTS)
        self.set_copyright(About.COPYRIGHT)
        # Gtk.License.GPL_3_0 is "GPL version 3.0 or later" (GPL-3.0-or-later).
        self.set_license_type(Gtk.License.GPL_3_0)

        self.add_credit_section("authors", About.AUTHORS)
        self.add_credit_section("artists", About.ARTISTS)
        self.add_credit_section("documenters", About.DOCUMENTERS)


def main(parent):
    dialog = AboutDialog(parent)
    dialog.present()
