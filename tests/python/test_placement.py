import unittest

from AvocadoLoader.placement import Placement, PlacementError, plan_placement


class PlanPlacementTests(unittest.TestCase):
    def test_new_track_goes_right_after_the_selected_one(self):
        self.assertEqual(plan_placement("new", "midi", 2, True, 5), Placement(create=True, index=3))

    def test_new_track_from_return_or_master_goes_last(self):
        self.assertEqual(plan_placement("new", "audio", None, False, 5), Placement(create=True, index=5))

    def test_selected_track_is_used_as_is(self):
        self.assertEqual(plan_placement("selected", "midi", 0, True, 1), Placement(create=False))
        self.assertEqual(plan_placement("selected", "audio", None, False, 1), Placement(create=False))

    def test_midi_effect_needs_a_midi_track(self):
        with self.assertRaises(PlacementError):
            plan_placement("selected", "midi", 0, False, 1)


if __name__ == "__main__":
    unittest.main()
