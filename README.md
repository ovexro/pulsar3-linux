# pulsar3-linux

[![tests](https://github.com/ovexro/pulsar3-linux/actions/workflows/tests.yml/badge.svg)](https://github.com/ovexro/pulsar3-linux/actions/workflows/tests.yml)

Unofficial Linux tool to control the lighting of the **HATOR Pulsar 3** wired
mouse (USB `379a:3910`). Not affiliated with HATOR.

![Pulsar 3 window](docs/screenshot.png)

## Install

    git clone https://github.com/ovexro/pulsar3-linux.git
    cd pulsar3-linux
    ./install.sh

No `git`? Download the ZIP from the
[latest release](https://github.com/ovexro/pulsar3-linux/releases/latest),
unzip it, and run `sh install.sh` in that folder.

Run it as your normal user. It asks for your password once, to add a udev rule
so the tool works without `sudo`.

## Use

Open **Pulsar 3** from the application menu, choose `off`, press **Apply**.

Or from a terminal:

    pulsar3 off

If the command is not found, log out and in again, or use
`~/.local/bin/pulsar3`.

Requirements: Linux with Python 3. The window also needs PyGObject and GTK 3
(`sudo apt install python3-gi gir1.2-gtk-3.0`). The udev rule relies on
systemd-logind (`uaccess`).

## Tray icon

On desktops with XApp status icons (tested target: Cinnamon), closing the
window keeps the tool in the tray. Left click shows or hides the window; right
click changes mode, brightness and speed at once, toggles **Start at login**,
or quits. Without a tray, closing the window quits.

## Uninstall

    ./uninstall.sh

## Troubleshooting

- *no permission*: unplug the mouse and plug it back in.
- *not found*: check that `lsusb` lists `379a:3910`.

## Status

| Feature | State |
|---|---|
| All lighting modes | Confirmed on one HTM610-family unit; with `off` the scroll wheel stays lit |
| Settings after replugging | Kept by the mouse |
| Brightness, speed | Confirmed on the same unit |
| Polling rate, DPI stage | Work on the same unit; actual polling frequency not measured |
| Colours, button mapping | Not implemented |

Every command also sets the polling rate and DPI stage. The tool cannot read
them from the mouse, so it remembers what it last applied
(`~/.config/pulsar3/settings.json`). On first use: 1000 Hz, stage 2.

Use at your own risk. It does not flash firmware.

## Protocol

On interface 2:

1. HID `SET_REPORT` (feature, ID 0): `02 00 00 00 00 00 01 00`
2. 64 bytes to interrupt endpoint `0x03`:
   `rate, dpi_stage, mode, brightness*63, speed, 0, 0, ...`

Worked out by static analysis of the vendor's Windows software, for
interoperability. No vendor code or files are included.

## Tests

    python3 -m unittest

## Reports

Tried it on your mouse? Please open a
[device report](https://github.com/ovexro/pulsar3-linux/issues/new?template=device-report.md).
