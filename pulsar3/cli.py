import argparse
import sys

from . import device, protocol, settings


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="pulsar3", description="Control HATOR Pulsar 3 lighting.")
    p.add_argument("mode", choices=protocol.MODES, help="lighting mode")
    p.add_argument("--rate", type=int, choices=sorted(protocol.RATES))
    p.add_argument("--dpi-stage", type=int, choices=range(1, 7))
    p.add_argument("--brightness", type=int, choices=range(5))
    p.add_argument("--speed", type=int, choices=range(1, 6))
    args = p.parse_args(argv)
    # options not given keep the last applied value
    values = settings.load()
    values.update((k, v) for k, v in vars(args).items() if v is not None)
    try:
        device.apply(**values)
    except device.DeviceError as e:
        sys.exit("pulsar3: %s" % e)
    try:
        settings.save(values)
    except OSError as e:
        print("pulsar3: settings not saved: %s" % e, file=sys.stderr)
    print("Sent.")


if __name__ == "__main__":
    main()
