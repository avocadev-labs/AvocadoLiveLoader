import unittest

from AvocadoLoader.browser_lookup import find_item
from fakes import Node, device

SWITCHER = device("Rytm Switcher.amxd")
MOVED = device("DB-01")
LIBRARY = Node(
    "User Library",
    [
        Node("Presets", [Node("MIDI Effects", [Node("Max MIDI Effect", [Node("Rytm Switcher", [SWITCHER])])])]),
        Node("Samples", [Node("Elsewhere", [MOVED])]),
    ],
)


class FindItemTests(unittest.TestCase):
    def test_walks_the_exact_path(self):
        path = "Presets/MIDI Effects/Max MIDI Effect/Rytm Switcher/Rytm Switcher.amxd"
        self.assertIs(find_item(LIBRARY, path), SWITCHER)

    def test_matches_names_without_extension_and_case(self):
        path = "presets/midi effects/max midi effect/rytm switcher/RYTM SWITCHER.amxd"
        self.assertIs(find_item(LIBRARY, path), SWITCHER)

    def test_falls_back_to_a_moved_file(self):
        self.assertIs(find_item(LIBRARY, "Presets/MIDI Effects/Max MIDI Effect/DB-01/DB-01.amxd"), MOVED)

    def test_missing_or_folder_is_none(self):
        self.assertIsNone(find_item(LIBRARY, "Presets/Nope.amxd"))
        self.assertIsNone(find_item(LIBRARY, "Presets/MIDI Effects"))
        self.assertIsNone(find_item(LIBRARY, ""))


if __name__ == "__main__":
    unittest.main()
