# pulsar3-linux

Unofficial Linux tool to control the lighting of the **HATOR Pulsar 3** wired
mouse (USB `379a:3910`). Not affiliated with HATOR.

![Pulsar 3 window](docs/screenshot.png)

## Install

    git clone https://github.com/ovexro/pulsar3-linux.git
    cd pulsar3-linux
    ./install.sh

No `git`? Use **Code → Download ZIP** on GitHub, unzip, and run `sh install.sh`
in that folder.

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

## Uninstall

    ./uninstall.sh

## Troubleshooting

- *no permission*: unplug the mouse and plug it back in.
- *not found*: check that `lsusb` lists `379a:3910`.

## Status

| Feature | State |
|---|---|
| `off` | Confirmed on one HTM610-family unit: lights off, scroll wheel stays lit |
| Other modes, brightness, speed | Experimental, not tested on hardware |
| Polling rate, DPI stage | Experimental |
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
