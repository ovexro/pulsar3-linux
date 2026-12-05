#!/bin/sh
set -eu
rm -rf "$HOME/.local/share/pulsar3"
rm -f "$HOME/.local/bin/pulsar3" "$HOME/.local/bin/pulsar3-gui" \
      "$HOME/.local/share/applications/pulsar3.desktop"
sudo rm -f /etc/udev/rules.d/60-pulsar3.rules
sudo udevadm control --reload-rules
echo "Removed."
