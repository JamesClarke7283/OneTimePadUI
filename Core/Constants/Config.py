# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2021-2026 The OneTimePadUI authors (see LICENSE)
from pathlib import Path


def path():
    file = Path.home() / ".config" / "onetimepadui" / "one_time_pad_ui.json"
    return file
