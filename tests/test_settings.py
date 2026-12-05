import os
import tempfile
import unittest
from unittest import mock

from pulsar3 import settings


class Settings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_defaults_then_round_trip(self):
        self.assertEqual(settings.load(), settings.DEFAULTS)
        values = dict(settings.DEFAULTS, rate=500, dpi_stage=4)
        settings.save(values)
        self.assertEqual(settings.load(), values)

    def test_bad_values_are_ignored(self):
        settings.save({"mode": [], "rate": 7, "dpi_stage": 3})
        self.assertEqual(settings.load(), dict(settings.DEFAULTS, dpi_stage=3))
        with open(settings.path(), "w") as f:
            f.write("not json")
        self.assertEqual(settings.load(), settings.DEFAULTS)


if __name__ == "__main__":
    unittest.main()
