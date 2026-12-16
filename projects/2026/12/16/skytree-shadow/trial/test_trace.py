"""The ray from the tower's top against a curved, refracting Earth (shadow.trace), on sea-level ground.

Ground drops below the tangent plane at the tower by d^2/2R; refraction bends the ray down by k of that, so the ray
stands H + z0 - d tan(alt) + d^2 (1 - k) / 2R above sea level. Run: python3 -m unittest test_trace (from trial/).
"""
import math
import unittest

import numpy as np

import shadow


class SeaLevel(unittest.TestCase):
    def setUp(self):
        self._dem = shadow.dem
        shadow.dem = lambda la, lo, z=12: np.zeros(np.shape(la))

    def tearDown(self):
        shadow.dem = self._dem

    def analytic(self, H, alt):
        t = math.tan(math.radians(alt))
        c = (1 - shadow.K_REFR) / (2 * shadow.R_EARTH)
        disc = t * t - 4 * c * H
        return float("nan") if disc < 0 else (t - math.sqrt(disc)) / (2 * c)

    def test_a_ray_above_the_horizon_misses_the_sea(self):
        d, _ = shadow.trace(634, 0, 0.23, 299.0)
        self.assertTrue(math.isnan(d))

    def test_curvature_makes_the_shadow_longer_than_on_a_plane(self):
        d, _ = shadow.trace(634, 0, 1.0, 299.0)
        self.assertAlmostEqual(d, self.analytic(634, 1.0), delta=60)
        self.assertGreater(d, 634 / math.tan(math.radians(1.0)))

    def test_high_sun_is_almost_flat(self):
        d, _ = shadow.trace(634, 0, 10.0, 299.0)
        self.assertAlmostEqual(d, 634 / math.tan(math.radians(10.0)), delta=40)


if __name__ == "__main__":
    unittest.main()
