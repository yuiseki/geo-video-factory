import unittest

import numpy as np

from support import import_pipeline

shell = import_pipeline("landmarks.tokyo_skytree.shell")
silhouette = import_pipeline("landmarks.tokyo_skytree.silhouette")


class OpaqueWidthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = np.array([5.0, 100.0, 205.0, 300.0, 360.0, 455.0, 510.0, 540.0, 625.0])
        cls.w = silhouette.opaque_width(125.0, cls.h)
        cls.outer = silhouette.outer_width(125.0, cls.h)

    def test_the_steel_never_covers_more_than_the_outline(self):
        self.assertTrue(np.all(self.w <= self.outer + 0.01), (self.w, self.outer))   # polygon rounding

    def test_the_decks_and_the_machine_room_are_solid(self):
        for h in (360.0, 455.0, 625.0):
            i = list(self.h).index(h)
            self.assertAlmostEqual(self.w[i], self.outer[i], delta=0.3)

    def test_the_lattice_lets_light_through_but_the_core_does_not(self):
        i = list(self.h).index(205.0)   # between two rings (a ring covers the whole width)
        self.assertLess(self.w[i], 0.9 * self.outer[i])
        self.assertGreater(self.w[i], 8.0)          # at least the 8 m core

    def test_the_bare_gain_tower_is_narrower_than_6_m(self):
        i = list(self.h).index(510.0)
        self.assertLessEqual(self.w[i], 6.0 + 1.2)
        self.assertGreater(self.w[i], 1.0)

    def test_the_outline_seen_from_the_south_is_the_profile(self):
        self.assertAlmostEqual(silhouette.outer_width(180.0, [100.0])[0], shell.width(100.0), delta=0.2)


if __name__ == "__main__":
    unittest.main()
