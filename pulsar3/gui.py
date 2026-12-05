import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

from . import device, protocol  # noqa: E402


class Window(Gtk.Window):
    def __init__(self):
        super().__init__(title="Pulsar 3", border_width=16, resizable=False)
        grid = Gtk.Grid(row_spacing=10, column_spacing=12)
        self.add(grid)
        self.mode = self._combo(list(protocol.MODES), "off")
        self.rate = self._combo([str(r) for r in protocol.RATES], "1000")
        self.dpi = Gtk.SpinButton.new_with_range(1, 6, 1)
        self.dpi.set_value(2)
        self.brightness = Gtk.SpinButton.new_with_range(0, 4, 1)
        self.brightness.set_value(4)
        self.speed = Gtk.SpinButton.new_with_range(1, 5, 1)
        self.speed.set_value(3)
        rows = [("Lighting", self.mode), ("Brightness", self.brightness),
                ("Speed", self.speed), ("Polling rate (Hz)", self.rate),
                ("DPI stage", self.dpi)]
        for i, (text, widget) in enumerate(rows):
            grid.attach(Gtk.Label(label=text, xalign=0), 0, i, 1, 1)
            grid.attach(widget, 1, i, 1, 1)
        button = Gtk.Button(label="Apply")
        button.connect("clicked", self.on_apply)
        grid.attach(button, 0, len(rows), 2, 1)
        self.status = Gtk.Label(label="", wrap=True, max_width_chars=32)
        grid.attach(self.status, 0, len(rows) + 1, 2, 1)

    @staticmethod
    def _combo(items, active):
        combo = Gtk.ComboBoxText()
        for item in items:
            combo.append(item, item)
        combo.set_active_id(active)
        return combo

    def on_apply(self, _button):
        try:
            device.apply(mode=self.mode.get_active_id(),
                         rate=int(self.rate.get_active_id()),
                         dpi_stage=self.dpi.get_value_as_int(),
                         brightness=self.brightness.get_value_as_int(),
                         speed=self.speed.get_value_as_int())
            self.status.set_text("Sent to mouse.")
        except device.DeviceError as e:
            self.status.set_text(str(e))


def main():
    window = Window()
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
