import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402

from . import device, settings, tray  # noqa: E402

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
        self.buttons = {}
        first = None
        columns = columns or len(options)
        for i, (value, text) in enumerate(options):
            button = Gtk.RadioButton.new_with_label_from_widget(first, text)
            first = first or button
            button.set_mode(False)  # look like a button, not a radio dot
            button.set_hexpand(True)
            self.buttons[value] = button
            button.set_active(value == active)
            button.connect("toggled", self._toggled, value, on_change)
            self.widget.attach(button, i % columns, i // columns, 1, 1)

    def select(self, value):
        self.buttons[value].set_active(True)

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


def apply_settings(values):
    """Send to the mouse and remember. Returns (sent, message)."""
    try:
        device.apply(**values)
    except device.DeviceError as e:
        return False, str(e)
    try:
        settings.save(values)
    except OSError:
        return True, "Sent to mouse, but settings were not saved"
    return True, "Sent to mouse"


def content(on_applied=None):
    """Build the window body.

    The returned widget has show_values(values) and show_status(text).
    """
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
        sent, message = apply_settings(values)
        status.set_text(message)
        if sent and on_applied:
            on_applied(values)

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

    def show_values(values):
        mode.select(values["mode"])
        rate.select(values["rate"])
        dpi.select(values["dpi_stage"])
        brightness.set_value(values["brightness"])
        speed.set_value(values["speed"])

    root.show_values = show_values
    root.show_status = status.set_text
    return root


class App(Gtk.Application):
    """Single instance: starting it again just shows the window."""

    def __init__(self):
        super().__init__(application_id="io.github.ovexro.Pulsar3",
                         flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.window = self.body = self.tray = None

    def do_command_line(self, command_line):
        hidden = "--hidden" in command_line.get_arguments()[1:]
        if self.window is None:
            self._build()
            if hidden:
                # give the panel a moment; never stay hidden without an icon
                GLib.timeout_add(3000, self._show_if_no_tray)
                return 0
        self.show_window()
        return 0

    def _build(self):
        self.window = Gtk.ApplicationWindow(
            application=self, title="Pulsar 3", resizable=False)
        self.window.set_icon_name("pulsar3")
        self.body = content(on_applied=lambda _v: self.tray and self.tray.sync())
        self.body.show_all()
        self.window.add(self.body)
        self.window.connect("delete-event", self._on_close)
        self.tray = tray.create(self)

    def _on_close(self, window, _event):
        if self.tray and self.tray.visible():
            window.hide()
            return True  # keep running in the tray
        return False

    def _show_if_no_tray(self):
        if not (self.tray and self.tray.visible()):
            self.show_window()
        return False

    def show_window(self):
        self.window.present()

    def toggle_window(self):
        if self.window.get_visible():
            self.window.hide()
        else:
            self.body.show_values(settings.load())
            self.window.present()

    def change(self, **changes):
        """Apply a change made from the tray on top of the saved settings."""
        values = dict(settings.load(), **changes)
        sent, message = apply_settings(values)
        self.body.show_status(message)
        if sent:
            self.body.show_values(values)
        else:
            self.show_window()  # make the error visible
        self.tray.sync()


def main():
    GLib.set_prgname("pulsar3")
    return App().run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
