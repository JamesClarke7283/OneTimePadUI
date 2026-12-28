# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import gi

gi.require_version('Gtk', '4.0')

from gi.repository import Gtk


class HelpDialog(Gtk.Window):

    def __init__(self, parent, help_text):
        super().__init__(title="Help", transient_for=parent)

        button = Gtk.Button.new_with_mnemonic("_Close")
        button.connect("clicked", self.on_close_clicked)

        label = Gtk.Label(label=help_text, wrap=True, max_width_chars=80, xalign=0, vexpand=True)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6,
                      margin_top=6, margin_bottom=6, margin_start=6, margin_end=6)
        box.append(label)
        box.append(button)

        self.set_child(box)

    def on_close_clicked(self, button):
        self.destroy()


def main(parent, help_text):
    dialog = HelpDialog(parent, help_text)
    dialog.present()
