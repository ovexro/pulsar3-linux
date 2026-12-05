"""Remember the last applied settings (the mouse cannot be read back)."""
import json
import os

from . import protocol

DEFAULTS = {"mode": "off", "rate": 1000, "dpi_stage": 2,
            "brightness": 4, "speed": 3}


def path():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "pulsar3", "settings.json")


def load():
    """Saved settings, falling back to defaults for anything missing or bad."""
    result = dict(DEFAULTS)
    try:
        with open(path()) as f:
            saved = json.load(f)
    except (OSError, ValueError):
        return result
    if not isinstance(saved, dict):
        return result
    for key, default in DEFAULTS.items():
        value = saved.get(key, default)
        if type(value) is not type(default):
            continue
        try:
            protocol.build_data(**{key: value})
        except ValueError:
            continue
        result[key] = value
    return result


def save(values):
    os.makedirs(os.path.dirname(path()), exist_ok=True)
    with open(path(), "w") as f:
        json.dump(values, f, indent=2)
