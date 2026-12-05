"""Tray icon (XApp, as used by Cinnamon, MATE and Xfce on Linux Mint)."""
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

from . import autostart, settings  # noqa: E402


def create(app):
    """Return a Tray, or None where XApp is not available."""
    try:
        gi.require_version("XApp", "1.0")
        from gi.repository import XApp
    except (ValueError, ImportError):
        return None
    return Tray(app, XApp)


class Tray:
    def __init__(self, app, xapp):
        from .gui import MODES

        self.app, self.xapp = app, xapp
        self.syncing = False
        self.menu = Gtk.Menu()
        self.modes = self._radios(self.menu, "mode", MODES)
        self.menu.append(Gtk.SeparatorMenuItem())
        self.brightness = self._submenu(
            "Brightness", "brightness", [(n, str(n)) for n in range(5)])
        self.speed = self._submenu(
            "Speed", "speed", [(n, str(n)) for n in range(1, 6)])
        self.menu.append(Gtk.SeparatorMenuItem())
        self._item("Open window", lambda _i: app.show_window())
        self.login = Gtk.CheckMenuItem(label="Start at login")
        self.login.connect("toggled", self._on_login)
        self.menu.append(self.login)
        self._item("Quit", lambda _i: app.quit())
        self.sync()
        self.menu.show_all()

        self.icon = xapp.StatusIcon()
        self.icon.set_name("pulsar3")
        self.icon.set_icon_name("pulsar3")
        self.icon.set_tooltip_text("Pulsar 3")
        self.icon.set_secondary_menu(self.menu)
        self.icon.connect("activate", self._on_activate)

    def _item(self, text, handler):
        item = Gtk.MenuItem(label=text)
        item.connect("activate", handler)
        self.menu.append(item)
        return item

    def _radios(self, menu, key, options):
        items, first = {}, None
        for value, text in options:
            item = Gtk.RadioMenuItem.new_with_label_from_widget(first, text)
            first = first or item
            item.connect("toggled", self._on_choice, key, value)
            menu.append(item)
            items[value] = item
        return items

    def _submenu(self, text, key, options):
        parent, menu = Gtk.MenuItem(label=text), Gtk.Menu()
        parent.set_submenu(menu)
        self.menu.append(parent)
        return parent, self._radios(menu, key, options)

    def sync(self):
        """Make the menu show the saved settings, without applying anything."""
        values = settings.load()
        self.syncing = True
        self.modes[values["mode"]].set_active(True)
        for key, (parent, items) in (("brightness", self.brightness),
                                     ("speed", self.speed)):
            items[values[key]].set_active(True)
            parent.set_sensitive(values["mode"] != "off")
        self.login.set_active(autostart.is_enabled())
        self.syncing = False

    def visible(self):
        return self.icon.get_state() == self.xapp.StatusIconState.NATIVE

    def _on_choice(self, item, key, value):
        if not self.syncing and item.get_active():
            self.app.change(**{key: value})

    def _on_login(self, item):
        if self.syncing:
            return
        try:
            autostart.set_enabled(item.get_active())
        except OSError as e:
            self.app.body.show_status(str(e))
            self.app.show_window()
            self.sync()

    def _on_activate(self, _icon, button, _time):
        if button == 1:
            self.app.toggle_window()
