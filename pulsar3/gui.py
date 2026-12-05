import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

from . import device, settings  # noqa: E402

CSS = b"""
.p3 { background: #121316; color: #e8e8ea; }
.p3 label { color: #e8e8ea; }
.p3 .title { font-size: 22px; font-weight: 300; letter-spacing: 6px; }
.p3 .dim, .p3 .section { color: #80838c; font-size: 11px; }
.p3 .section { font-weight: bold; letter-spacing: 2px; }
.p3 .card { background: #1a1c20; border-radius: 14px; padding: 16px; }
.p3 button {
    background: #24262c; background-image: none; border: none; box-shadow: none;
    text-shadow: none; border-radius: 8px; padding: 7px 10px; min-height: 20px;
}
.p3 button:hover { background: #2e3138; }
.p3 button:checked, .p3 button.apply { background: #7c6cf0; }
.p3 button:checked label, .p3 button.apply label { color: #ffffff; }
.p3 button.apply { padding: 11px; border-radius: 10px; }
.p3 button.apply:hover { background: #8d7ff5; }
.p3 scale trough { background: #2e3138; border: none; min-height: 4px; }
.p3 scale highlight { background: #7c6cf0; border: none; }
.p3 scale slider {
    background: #e8e8ea; background-image: none; border: none; box-shadow: none;
    min-width: 14px; min-height: 14px; border-radius: 7px;
}
.p3 scale:disabled { opacity: 0.35; }
"""

MODES = [("off", "Off"), ("static", "Static"), ("breath", "Breath"),
         ("neon", "Neon"), ("wave", "Wave"), ("press-on", "Press on"),
         ("horse-race", "Horse race")]


def styled(widget, *classes):
    for name in classes:
        widget.get_style_context().add_class(name)
    return widget


def label(text, *classes, **kwargs):
    kwargs.setdefault("xalign", 0)
    return styled(Gtk.Label(label=text, **kwargs), *classes)


class Choice:
    """A row (or grid) of mutually exclusive buttons."""

    def __init__(self, options, active, columns=None, on_change=None):
        self.widget = Gtk.Grid(row_spacing=6, column_spacing=6,
                               column_homogeneous=True)
        self.value = active
        first = None
        columns = columns or len(options)
        for i, (value, text) in enumerate(options):
            button = Gtk.RadioButton.new_with_label_from_widget(first, text)
            first = first or button
            button.set_mode(False)  # look like a button, not a radio dot
            button.set_hexpand(True)
            button.set_active(value == active)
            button.connect("toggled", self._toggled, value, on_change)
            self.widget.attach(button, i % columns, i // columns, 1, 1)

    def _toggled(self, button, value, on_change):
        if button.get_active():
            self.value = value
            if on_change:
                on_change(value)


def slider(low, high, value):
    scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, low, high, 1)
    scale.set_value(value)
    scale.set_digits(0)
    scale.set_round_digits(0)
    scale.set_draw_value(False)
    scale.set_hexpand(True)
    return scale


def card(*rows):
    box = styled(Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10), "card")
    for row in rows:
        box.pack_start(row, False, False, 0)
    return box


def content():
    """Build the window body."""
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    root = styled(Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                          border_width=0), "p3")
    inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, margin=22)
    root.pack_start(inner, True, True, 0)
    inner.set_size_request(340, -1)

    saved = settings.load()
    brightness = slider(0, 4, saved["brightness"])
    speed = slider(1, 5, saved["speed"])

    def mode_changed(value):
        brightness.set_sensitive(value != "off")
        speed.set_sensitive(value != "off")

    mode = Choice(MODES, saved["mode"], columns=3, on_change=mode_changed)
    mode_changed(saved["mode"])
    rate = Choice([(r, str(r)) for r in (125, 250, 500, 1000)], saved["rate"])
    dpi = Choice([(n, str(n)) for n in range(1, 7)], saved["dpi_stage"])
    status = label("All lighting modes tested on hardware", "dim", xalign=0.5, wrap=True, max_width_chars=40)

    def apply(_button):
        values = {"mode": mode.value, "rate": rate.value,
                  "dpi_stage": dpi.value,
                  "brightness": int(brightness.get_value()),
                  "speed": int(speed.get_value())}
        try:
            device.apply(**values)
        except device.DeviceError as e:
            status.set_text(str(e))
            return
        try:
            settings.save(values)
            status.set_text("Sent to mouse")
        except OSError:
            status.set_text("Sent to mouse, but settings were not saved")

    button = styled(Gtk.Button(label="Apply"), "apply")
    button.connect("clicked", apply)

    for widget in (
            label("PULSAR 3", "title", xalign=0.5),
            label("Unofficial Linux control", "dim", xalign=0.5),
            card(label("LIGHTING", "section"), mode.widget,
                 label("Brightness", "dim"), brightness,
                 label("Speed", "dim"), speed),
            card(label("POLLING RATE (HZ)", "section"), rate.widget,
                 label("DPI STAGE", "section"), dpi.widget),
            button, status):
        inner.pack_start(widget, False, False, 0)
    return root


def main():
    window = Gtk.Window(title="Pulsar 3", resizable=False)
    window.set_icon_name("pulsar3")
    window.add(content())
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
