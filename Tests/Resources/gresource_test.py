# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
"""The compiled onetimepadui.gresource is kept in the repository, it must not lag behind its sources.

After changing an interface with Cambalache (or an icon, or a theme) compile it again with:
glib-compile-resources onetimepadui.gresource.xml --target=onetimepadui.gresource
"""
import os
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

try:
    import gi

    gi.require_version('Gio', '2.0')
    from gi.repository import Gio
    SKIP_REASON = None
except (ImportError, ValueError) as error:
    SKIP_REASON = f"PyGObject is not available: {error}"
    if os.environ.get("OTP_REQUIRE_UI_TESTS"):
        raise

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipIf(SKIP_REASON, SKIP_REASON)
class GResourceTest(unittest.TestCase):

    def test_compiled_resources_match_their_sources(self):
        resource = Gio.Resource.load(str(ROOT / "onetimepadui.gresource"))
        manifest = ElementTree.parse(ROOT / "onetimepadui.gresource.xml")
        checked = 0

        for gresource in manifest.getroot().iter("gresource"):
            prefix = gresource.get("prefix", "")
            for file in gresource.iter("file"):
                with self.subTest(file=file.text):
                    compiled = resource.lookup_data(f"{prefix}/{file.text}", Gio.ResourceLookupFlags.NONE)
                    self.assertEqual(compiled.get_data(), (ROOT / file.text).read_bytes(),
                                     f"{file.text} changed, compile onetimepadui.gresource again")
                    checked += 1

        self.assertGreater(checked, 0)

    def test_every_interface_is_bundled(self):
        manifest = ElementTree.parse(ROOT / "onetimepadui.gresource.xml")
        bundled = {file.text for file in manifest.getroot().iter("file")}

        for interface in (ROOT / "UI" / "interfaces").glob("*.ui"):
            self.assertIn(interface.relative_to(ROOT).as_posix(), bundled)


if __name__ == "__main__":
    unittest.main()
