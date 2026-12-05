# pulsar3-linux

Unofficial Linux tool to control the lighting of the **HATOR Pulsar 3** wired
mouse (USB `379a:3910`). Not affiliated with HATOR.

## Install

Needs Python 3, and PyGObject with GTK 3 for the window.

    ./install.sh
    pulsar3 off        # command line
    pulsar3-gui        # window

## Status

| Feature | State |
|---|---|
| `off` | Confirmed on one HTM610-family unit: lights off, scroll wheel stays lit |
| Other modes, brightness, speed | Experimental, not tested on hardware |
| Polling rate, DPI stage | Experimental |
| Colours, button mapping | Not implemented |

Every command also sets the polling rate and DPI stage (default 1000 Hz,
stage 2). The tool cannot read the current settings.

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
