#!/bin/sh
# Installs for the current user; only the udev rule needs sudo.
set -eu
cd "$(dirname "$0")"
lib="$HOME/.local/share/pulsar3"
bin="$HOME/.local/bin"
mkdir -p "$lib" "$bin" "$HOME/.local/share/applications"
cp -r pulsar3 "$lib/"
for pair in pulsar3:cli pulsar3-gui:gui; do
    printf '#!/bin/sh\nPYTHONPATH="%s" exec python3 -m pulsar3.%s "$@"\n' "$lib" "${pair#*:}" > "$bin/${pair%:*}"
    chmod +x "$bin/${pair%:*}"
done
sed "s|^Exec=.*|Exec=$bin/pulsar3-gui|" data/pulsar3.desktop > "$HOME/.local/share/applications/pulsar3.desktop"
sudo install -m 644 udev/60-pulsar3.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=usb --attr-match=idVendor=379a
echo "Done. Try: $bin/pulsar3 off"
