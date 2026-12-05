import json
import pathlib
import unittest

CATALOG = pathlib.Path(__file__).resolve().parents[2] / "catalog" / "m4l-devices.json"


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads(CATALOG.read_text())

    def test_every_device_is_well_formed(self):
        hardware_keys = set(self.catalog["hardwareNames"])
        for entry in self.catalog["devices"]:
            with self.subTest(device=entry["name"]):
                self.assertIn(entry["kind"], ("midi", "audio"))
                self.assertTrue(entry["path"].startswith("Presets/") and entry["path"].endswith(".amxd"))
                self.assertTrue(entry["hardware"])
                self.assertTrue(set(entry["hardware"]) <= hardware_keys)

    def test_names_are_unique(self):
        names = [entry["name"] for entry in self.catalog["devices"]]
        self.assertEqual(len(names), len(set(names)))


if __name__ == "__main__":
    unittest.main()
