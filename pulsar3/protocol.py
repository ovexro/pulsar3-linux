"""Packets for the SetParameter_0 command (no I/O here)."""

# Order used by the vendor software. Only "off" is confirmed on hardware.
MODES = {"off": 0, "static": 1, "breath": 2, "neon": 3,
         "wave": 4, "press-on": 5, "horse-race": 7}
RATES = {1000: 1, 500: 2, 250: 4, 125: 8}
SPEEDS = (1, 3, 4, 5, 7)  # values for speed levels 1..5

HEADER = bytes([0x02, 0, 0, 0, 0, 0, 0x01, 0])  # profile 0


def build_data(mode="off", rate=1000, dpi_stage=2, brightness=0, speed=3):
    """Return the 64-byte settings block.

    The block always carries polling rate and DPI stage, so both are applied
    together with the lighting.
    """
    if mode not in MODES:
        raise ValueError("unknown mode: %s" % mode)
    if rate not in RATES:
        raise ValueError("rate must be one of %s" % sorted(RATES))
    if not 1 <= dpi_stage <= 6:
        raise ValueError("DPI stage must be 1..6")
    if not 0 <= brightness <= 4:
        raise ValueError("brightness must be 0..4")
    if not 1 <= speed <= 5:
        raise ValueError("speed must be 1..5")
    if mode == "off":
        brightness = 0
    fields = [RATES[rate], dpi_stage - 1, MODES[mode], brightness * 63,
              SPEEDS[speed - 1], 0, 0]
    return bytes(fields).ljust(64, b"\0")
