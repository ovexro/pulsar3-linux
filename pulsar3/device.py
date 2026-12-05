"""usbfs access to the mouse's vendor interface (standard library only)."""
import ctypes
import fcntl
import glob
import os
import time

from . import protocol

VENDOR, PRODUCT = "379a", "3910"
INTERFACE, ENDPOINT_OUT = 2, 0x03


class DeviceError(Exception):
    pass


class _Ctrl(ctypes.Structure):
    _fields_ = [("bRequestType", ctypes.c_uint8), ("bRequest", ctypes.c_uint8),
                ("wValue", ctypes.c_uint16), ("wIndex", ctypes.c_uint16),
                ("wLength", ctypes.c_uint16), ("timeout", ctypes.c_uint32),
                ("data", ctypes.c_void_p)]


class _Bulk(ctypes.Structure):
    _fields_ = [("ep", ctypes.c_uint), ("len", ctypes.c_uint),
                ("timeout", ctypes.c_uint), ("data", ctypes.c_void_p)]


def _iowr(number, struct):
    return (3 << 30) | (ctypes.sizeof(struct) << 16) | (ord("U") << 8) | number


_CLAIM = 0x8004550F
_RELEASE = 0x80045510


def find_node():
    for path in glob.glob("/sys/bus/usb/devices/*"):
        def read(name):
            with open(os.path.join(path, name)) as f:
                return f.read().strip()
        try:
            if (read("idVendor"), read("idProduct")) == (VENDOR, PRODUCT):
                return "/dev/bus/usb/%03d/%03d" % (int(read("busnum")),
                                                   int(read("devnum")))
        except OSError:
            continue
    raise DeviceError("HATOR Pulsar 3 (379a:3910) not found")


def _control(fd, request_type, request, value, buf):
    c = _Ctrl(request_type, request, value, INTERFACE, len(buf), 1000,
              ctypes.addressof(buf))
    return fcntl.ioctl(fd, _iowr(0, _Ctrl), c)


def apply(**settings):
    data = protocol.build_data(**settings)  # validate before touching USB
    node = find_node()
    try:
        fd = os.open(node, os.O_RDWR)
    except PermissionError:
        raise DeviceError("no permission for %s (install the udev rule)" % node)
    try:
        # Refuse to write unless the HID descriptor looks as expected.
        desc = ctypes.create_string_buffer(256)
        n = _control(fd, 0x81, 0x06, 0x2200, desc)
        if b"\x06\x00\xff" not in desc.raw[:n] or 0xB1 not in desc.raw[:n]:
            raise DeviceError("unexpected HID descriptor, nothing sent")
        fcntl.ioctl(fd, _CLAIM, ctypes.c_uint(INTERFACE))
        try:
            head = ctypes.create_string_buffer(protocol.HEADER, 8)
            _control(fd, 0x21, 0x09, 0x0300, head)  # SET_REPORT (feature)
            time.sleep(0.1)
            body = ctypes.create_string_buffer(data, len(data))
            bulk = _Bulk(ENDPOINT_OUT, len(data), 1000, ctypes.addressof(body))
            fcntl.ioctl(fd, _iowr(2, _Bulk), bulk)
        finally:
            fcntl.ioctl(fd, _RELEASE, ctypes.c_uint(INTERFACE))
    except OSError as e:
        raise DeviceError("USB error: %s" % e)
    finally:
        os.close(fd)
