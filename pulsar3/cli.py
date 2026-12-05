import argparse
import sys

from . import device, protocol


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="pulsar3", description="Control HATOR Pulsar 3 lighting.")
    p.add_argument("mode", choices=protocol.MODES, help="lighting mode")
    p.add_argument("--rate", type=int, default=1000, choices=sorted(protocol.RATES))
    p.add_argument("--dpi-stage", type=int, default=2, choices=range(1, 7))
    p.add_argument("--brightness", type=int, default=4, choices=range(5))
    p.add_argument("--speed", type=int, default=3, choices=range(1, 6))
    args = p.parse_args(argv)
    try:
        device.apply(**vars(args))
    except device.DeviceError as e:
        sys.exit("pulsar3: %s" % e)
    print("Sent.")


if __name__ == "__main__":
    main()
