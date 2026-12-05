import unittest

from pulsar3 import protocol


class BuildData(unittest.TestCase):
    def test_off_matches_packet_confirmed_on_hardware(self):
        data = protocol.build_data("off", brightness=4)
        self.assertEqual(data, bytes([1, 1, 0, 0, 4]).ljust(64, b"\0"))

    def test_rejects_bad_values(self):
        for kwargs in ({"mode": "x"}, {"rate": 300}, {"dpi_stage": 7},
                       {"brightness": 5}, {"speed": 0}):
            with self.assertRaises(ValueError):
                protocol.build_data(**kwargs)


if __name__ == "__main__":
    unittest.main()
