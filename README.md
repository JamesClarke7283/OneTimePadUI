# One Time Pad GTK

A Libre, One Time Pad program written in python3 and GTK 4 for UI.

# Functionalities

- Generate Keys

- Encrypt

- Decrypt

- Options (*Optional*) 

# Posible Security issues

- Key randomness (Need to generate random keys) 
- Key storage: it is down to the user to make sure the keys are stored securely and destroyed after use.
- Key reuse: Users should not reuse keys, otherwise all security goes out the window.

# Download

Ready to run builds for Linux, macOS and Windows are attached to the releases of this project
(Deploy > Releases in GitLab). They are made with PyInstaller and bring Python and GTK along,
nothing else has to be installed.

- **Linux** (x86_64, needs glibc 2.39 or newer, e.g. Ubuntu 24.04 or Debian 13): unpack the `.tar.gz` and run `OneTimePadUI`.
- **Windows** (x86_64): unpack the `.zip` and run `OneTimePadUI.exe`.
- **macOS** (for the processor named in the file name): unpack the `.zip` and open `OneTimePadUI.app`. The app is not signed with an
  Apple developer certificate, so macOS refuses to open it at first: allow it under
  System Settings > Privacy & Security ("Open Anyway").

# Dependencies

## System

- python3 (3.10 or newer)

- GTK 4 (4.10 or newer) with its GObject introspection data

- evince (print preview on Linux)

| System | Packages |
| --- | --- |
| Debian / Ubuntu | `sudo apt install python3 python3-venv python3-gi python3-gi-cairo gir1.2-gtk-4.0 libglib2.0-dev-bin` |
| Fedora | `sudo dnf install python3 python3-gobject python3-cairo gtk4 glib2-devel` |
| Arch Linux | `sudo pacman -S python python-gobject python-cairo gtk4 glib2-devel` |
| macOS (Homebrew) | `brew install gtk4 pygobject3 adwaita-icon-theme` |
| Windows (MSYS2 UCRT64) | `pacman -S mingw-w64-ucrt-x86_64-{gtk4,python,python-gobject,python-cairo,python-pynacl,pyinstaller}` |

## Python

- PyGObject>=3.42.0
- pycairo>=1.20.0
- PyNaCl>=1.5.0

## Run Instructions

```bash
./run.sh
```

or by hand (PyGObject is taken from the system packages above, the rest is installed with pip):

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip3 install -r requirements.txt
python3 main.py
```

# Development

## User interface (Cambalache)

The windows are designed with [Cambalache](https://flathub.org/apps/ar.xjuan.Cambalache) for GTK 4.
Open the project file `onetimepadui.cmb`, it holds the interfaces in `UI/interfaces/`, the themes in
`assets/themes/` and the resource list `onetimepadui.gresource.xml`. Cambalache writes the `.ui` files
itself when the project is saved. (`Docs/Design/Design.cmb` holds the first design mockups.)

The program loads everything from the compiled `onetimepadui.gresource`. `run.sh` and `build.sh`
compile it, by hand it is done with:

```bash
glib-compile-resources onetimepadui.gresource.xml --target=onetimepadui.gresource
```

## Tests

```bash
python3 -m unittest discover Tests/ -p '*_test.py'
```

The interface tests need GTK 4 and a display, they are skipped otherwise. Without a display they
can be run with `xvfb-run -a` in front of the command.

## Building a release

```bash
./build.sh              # dist/OneTimePadUI, dist/OneTimePadUI.exe or dist/OneTimePadUI.app
./package.sh v2.0.0     # release/OneTimePadUI-v2.0.0-<system>-<architecture>.tar.gz or .zip
```

`build.sh` uses PyInstaller (`OneTimePadUI.spec`) and works on Linux, macOS and Windows (in a MSYS2
UCRT64 shell with `OTP_NO_VENV=1`). PyInstaller does not cross compile, every system builds its own.
On Debian and Ubuntu PyInstaller also needs `binutils` and `libpython3-dev`.

GitLab CI (`.gitlab-ci.yml`) does this for all three systems when a tag is pushed and publishes the
archives as a release:

```bash
git tag v2.1.0
git push origin v2.1.0
```

The Linux build runs in a container (`ubuntu:24.04`). The macOS and Windows builds run on the runners
tagged `macos` and `windows`, other tags can be set with the CI/CD variables `MACOS_RUNNER_TAG` and
`WINDOWS_RUNNER_TAG` (an empty value skips that system). They get GTK 4 and PyGObject themselves: from
conda-forge into the build directory on macOS, from MSYS2 in `C:\msys64` on Windows (it is installed
by the first build if it is missing).

Both builds also run the interface tests and start the program they built. That needs a desktop, so
it is left out with a warning in the job log on a runner that is a background service. To have it
checked, run `gitlab-runner run` in the session of a signed in user instead.

# License

Copyright (C) 2021-2022, 2026 James David Clarke  
Copyright (C) 2021 Leo Spratt  
Copyright (C) 2021 Ryan Jones  
Copyright (C) 2021 Shaina Anthony

This program is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License as published by the Free Software Foundation, either version 3 of the
License, or (at your option) any later version (`GPL-3.0-or-later`). See [LICENSE](./LICENSE).

The icons in `assets/icons/` are [Feather](https://feathericons.com) icons, Copyright (c) 2013-2017
Cole Bemis, under the MIT License, see [assets/icons/LICENCE](./assets/icons/LICENCE).

# Screenshots

## Main Menu

![Main Menu](./Docs/Screenshots/UI-Main_Menu.png)

## Generate Keys

![Generate Keys](./Docs/Screenshots/UI-Generate_Keys.png)

## Printing

![Generate Keys_Printing](./Docs/Screenshots/UI-Print_Hover.png)

### Dialog

![Generate Keys_Printing_Dialog](./Docs/Screenshots/UI-Print_Pad_Dialog.png)

### Preview

![Generate Keys_Printing_Preview](./Docs/Screenshots/UI_Print_Preview.png)

## Encrypt

![Encrypt](./Docs/Screenshots/UI-Encrypt.png)

## Decrypt

![Decrypt](./Docs/Screenshots/UI-Decrypt.png)

## Settings

![Settings](./Docs/Screenshots/UI-Settings.png)

### Security

![Settings Security](./Docs/Screenshots/UI_Settings_Security.png)

![Settings Security RNG](./Docs/Screenshots/UI_Settings_RNG_Menu.png)

![Settings Security Changed](./Docs/Screenshots/UI_Settings_Security_Changed.png)

### Appearence

![Settings Appearence](./Docs/Screenshots/UI_Settings_Appearence.png)
