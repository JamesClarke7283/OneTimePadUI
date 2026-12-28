# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
import gi

gi.require_version('Gdk', '4.0')
gi.require_version('Gtk', '4.0')
gi.require_version('GObject', '2.0')

from gi.repository import GObject
from gi.repository import Gdk
from gi.repository import Gtk

from UI.Context import app_settings, RESOURCE_PREFIX

THEMES = {"1": "light.css", "2": "dark.css"}

css_provider = Gtk.CssProvider()
# system.css uses a media query that needs GTK 4.20, older versions just skip that block:
# having a handler keeps GTK from printing the parser error for it.
css_provider.connect("parsing-error", lambda provider, section, error: None)
color_scheme_bound = False


def follow_system_color_scheme():
    """Keeps the media query of system.css in sync with the light/dark preference of the desktop (GTK 4.20)."""
    settings = Gtk.Settings.get_default()
    if settings.find_property("gtk-interface-color-scheme") and css_provider.find_property("prefers-color-scheme"):
        settings.bind_property("gtk-interface-color-scheme", css_provider, "prefers-color-scheme",
                               GObject.BindingFlags.SYNC_CREATE)


def load_theme():
    global color_scheme_bound

    display = Gdk.Display.get_default()
    if not color_scheme_bound:
        follow_system_color_scheme()
        color_scheme_bound = True

    theme = THEMES.get(str(app_settings.theme_id), "system.css")

    css_provider.load_from_resource(RESOURCE_PREFIX + "/assets/themes/" + theme)
    Gtk.StyleContext.add_provider_for_display(display, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)
