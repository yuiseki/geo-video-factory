import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from geo import sun_hours as sh  # noqa: E402

TOKYO = (139.767, 35.681)   # Tokyo Station
UTC = timezone.utc


def box(x0, x1, y0, y1, z0, z1):
    """The twelve triangles of an axis-aligned box."""
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    quads = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    return np.array([[c[q[i]] for i in tri] for q in quads for tri in ((0, 1, 2), (0, 2, 3))])


class SunPositionTest(unittest.TestCase):
    def test_winter_solstice_noon_in_tokyo(self):
        # Solar noon at Tokyo Station on 2026-12-22 is about 11:39 JST (02:39 UTC):
        # the sun stands due south at 90 - 35.681 - 23.44 = 30.88 degrees.
        az, el = sh.sun_position(*TOKYO, datetime(2026, 12, 22, 2, 39, tzinfo=UTC))
        self.assertAlmostEqual(float(el), 30.88, delta=0.2)
        self.assertAlmostEqual(float(az), 180.0, delta=1.0)

    def test_summer_solstice_noon_in_tokyo(self):
        az, el = sh.sun_position(*TOKYO, datetime(2026, 6, 21, 2, 43, tzinfo=UTC))
        self.assertAlmostEqual(float(el), 90 - 35.681 + 23.44, delta=0.3)
        self.assertAlmostEqual(float(az), 180.0, delta=3.0)

    def test_winter_sunrise_in_tokyo(self):
        # Sunrise in Tokyo on 2026-12-22 is about 06:47 JST: the centre of the sun is then 0.83 degrees below the
        # geometric horizon (refraction and the sun's radius), in the south-east.
        az, el = sh.sun_position(*TOKYO, datetime(2026, 12, 21, 21, 47, tzinfo=UTC))
        self.assertAlmostEqual(float(el), -0.83, delta=0.4)
        self.assertAlmostEqual(float(az), 118.0, delta=2.0)

    def test_many_times_at_once(self):
        t0 = datetime(2026, 12, 21, 23, 0, tzinfo=UTC)
        times = [t0 + timedelta(hours=h) for h in range(8)]
        az, el = sh.sun_position(*TOKYO, times)
        self.assertEqual(az.shape, (8,))
        self.assertTrue(np.all(np.diff(az) > 0))   # moving west all day

    def test_datetime64_in_utc(self):
        az, el = sh.sun_position(*TOKYO, np.array(["2026-12-22T02:39"], dtype="datetime64[m]"))
        self.assertAlmostEqual(float(el[0]), 30.88, delta=0.2)

    def test_day_positions_cover_the_clock_hours_at_step_middles(self):
        times, az, el = sh.day_positions(*TOKYO, "2026-12-22", 8, 16, 30)
        self.assertEqual(len(times), 16)
        self.assertEqual(times[0].isoformat(), "2026-12-22T08:15:00+09:00")
        self.assertEqual(times[-1].isoformat(), "2026-12-22T15:45:00+09:00")
        self.assertTrue(np.all(el > 5))
        self.assertTrue(np.all((az > 115) & (az < 245)))


class RasterizeTest(unittest.TestCase):
    def test_box_on_flat_ground(self):
        grid = sh.Grid(west=0.0, north=20.0, cell=1.0, nx=20, ny=20)
        dsm = sh.rasterize_max(box(5, 10, 5, 10, 0, 30), grid, np.full((20, 20), 2.0))
        x, y = grid.centres()
        inside = (x > 5) & (x < 10) & (y > 5) & (y < 10)
        self.assertTrue(np.allclose(dsm[inside], 30.0))
        self.assertTrue(np.allclose(dsm[~inside], 2.0))
        self.assertEqual(inside.sum(), 25)

    def test_sloped_triangle_takes_the_height_at_the_centre(self):
        grid = sh.Grid(west=0.0, north=4.0, cell=1.0, nx=4, ny=4)
        tri = np.array([[[0, 0, 0], [4, 0, 4], [0, 4, 0]]], float)   # rises eastward, z = x
        dsm = sh.rasterize_max(tri, grid, np.zeros((4, 4)))
        self.assertAlmostEqual(dsm[3, 0], 0.5)   # south-west cell, centre (0.5, 0.5)
        self.assertAlmostEqual(dsm[3, 2], 2.5)   # centre (2.5, 0.5)
        self.assertAlmostEqual(dsm[0, 3], 0.0)   # centre (3.5, 3.5) is outside the triangle

    def test_ground_from_a_function_of_the_centres(self):
        grid = sh.Grid(west=100.0, north=50.0, cell=2.0, nx=3, ny=2)
        x, y = grid.centres()
        self.assertEqual(x[0].tolist(), [101.0, 103.0, 105.0])
        self.assertEqual(y[:, 0].tolist(), [49.0, 47.0])


class ShadowTest(unittest.TestCase):
    def setUp(self):
        self.grid = sh.Grid(west=0.0, north=100.0, cell=1.0, nx=100, ny=100)
        self.x, self.y = self.grid.centres()

    def test_east_west_wall_with_the_sun_due_south(self):
        dsm = np.zeros((100, 100))
        dsm[(self.y > 50) & (self.y < 51)] = 10.0          # a wall 1 m thick, 10 m high, along y = 50..51
        shade = sh.shadow_mask(dsm, self.grid.cell, 180.0, 45.0)
        north = self.y[:, 0] > 51
        rows = shade[:, 50]
        # 45 degrees: the shadow reaches 10 m north of the wall
        self.assertTrue(np.all(rows[north & (self.y[:, 0] < 60)]))
        self.assertFalse(np.any(rows[self.y[:, 0] > 62]))
        self.assertFalse(np.any(rows[self.y[:, 0] < 50]))   # the south side is in the sun

    def test_tower_with_the_sun_in_the_east(self):
        dsm = np.zeros((100, 100))
        tower = (self.x > 70) & (self.x < 72) & (self.y > 50) & (self.y < 52)
        dsm[tower] = 10.0
        shade = sh.shadow_mask(dsm, self.grid.cell, 90.0, 30.0)
        row = shade[49]    # centre y = 50.5
        length = 10 / np.tan(np.radians(30))   # 17.3 m to the west
        xs = self.x[49]
        self.assertTrue(np.all(row[(xs < 70) & (xs > 70 - length + 1.5)]))
        self.assertFalse(np.any(row[xs < 70 - length - 1.5]))
        self.assertFalse(np.any(row[xs > 72]))

    def test_the_roof_is_not_shaded_by_itself(self):
        dsm = np.zeros((100, 100))
        dsm[40:60, 40:60] = 20.0
        shade = sh.shadow_mask(dsm, self.grid.cell, 200.0, 25.0)
        self.assertFalse(np.any(shade[40:60, 40:60]))

    def test_float32_surfaces_give_the_same_shadow(self):
        dsm = np.zeros((100, 100))
        dsm[(self.y > 50) & (self.y < 51)] = 10.0
        a = sh.shadow_mask(dsm, 1.0, 170.0, 35.0)
        b = sh.shadow_mask(dsm.astype(np.float32) + 40.0, 1.0, 170.0, 35.0)
        self.assertTrue(np.array_equal(a, b))

    def test_integer_surfaces_are_accepted(self):
        dsm = np.zeros((20, 20), int)
        dsm[10, :] = 5
        self.assertTrue(sh.shadow_mask(dsm, 1.0, 180.0, 45.0)[8, 3])

    def test_sun_below_the_horizon_is_shade_everywhere(self):
        shade = sh.shadow_mask(np.zeros((10, 10)), 1.0, 180.0, -2.0)
        self.assertTrue(np.all(shade))

    def test_a_far_tower_is_found_with_coarser_steps(self):
        grid = sh.Grid(west=0.0, north=1000.0, cell=2.0, nx=500, ny=10)
        dsm = np.zeros((10, 500))
        dsm[:, 450:455] = 100.0          # a 10 m thick slab, 100 m high, 900 m east
        shade = sh.shadow_mask(dsm, grid.cell, 90.0, 7.0, max_distance=1200.0)
        # tan(7 deg) * 800 m = 98 m: the point 800 m west of the slab is still in its shadow
        self.assertTrue(shade[5, 50])
        self.assertFalse(shade[5, 0])     # 900 m west needs 110 m

    def test_sweep_agrees_with_the_march_on_a_block_of_towers(self):
        rng = np.random.default_rng(3)
        dsm = np.zeros((300, 260))
        for _ in range(40):
            r, c = rng.integers(0, 250, 2)
            dsm[r:r + 10, c:c + 10] = rng.uniform(10, 120)
        for az, el in [(118.0, 3.0), (135.0, 15.0), (160.0, 25.0), (180.0, 30.0), (225.0, 12.0), (250.0, 5.0),
                       (20.0, 40.0), (300.0, 20.0)]:
            march = sh.shadow_mask(dsm, 2.0, az, el)
            sweep = sh.shadow_sweep(dsm, 2.0, az, el)
            # both are within 1-2% of exact ray-box shadows (cells on the shadow edges)
            self.assertGreater((march == sweep).mean(), 0.98, (az, el))

    def test_sweep_wall_and_tower(self):
        dsm = np.zeros((100, 100))
        dsm[(self.y > 50) & (self.y < 51)] = 10.0
        rows = sh.shadow_sweep(dsm, 1.0, 180.0, 45.0)[:, 50]
        ys = self.y[:, 0]
        self.assertTrue(np.all(rows[(ys > 51) & (ys < 60)]))
        self.assertFalse(np.any(rows[ys > 62]))
        self.assertFalse(np.any(rows[ys < 50]))
        self.assertTrue(np.all(sh.shadow_sweep(dsm, 1.0, 0.0, -1.0)))

    def test_sweep_finds_a_tower_far_away(self):
        dsm = np.zeros((10, 500))
        dsm[:, 450:455] = 100.0
        shade = sh.shadow_sweep(dsm, 2.0, 90.0, 7.0)
        self.assertTrue(shade[5, 50])
        self.assertFalse(shade[5, 0])


class SunHoursTest(unittest.TestCase):
    def test_open_ground_gets_every_step_with_the_sun_up(self):
        az = np.array([150.0, 180.0, 210.0, 240.0])
        el = np.array([20.0, 30.0, 20.0, -1.0])
        hours = sh.sun_hours(np.zeros((5, 5)), 1.0, az, el, step_hours=0.5)
        self.assertTrue(np.allclose(hours, 1.5))

    def test_north_of_a_tall_wall_gets_none(self):
        grid = sh.Grid(west=0.0, north=60.0, cell=1.0, nx=60, ny=60)
        dsm = np.zeros((60, 60))
        dsm[30:32, :] = 100.0                 # a long high wall; row 29 is just north of it
        az = np.array([150.0, 180.0, 210.0])
        el = np.array([20.0, 30.0, 20.0])
        hours = sh.sun_hours(dsm, grid.cell, az, el, step_hours=1.0)
        self.assertEqual(hours[29, 30], 0.0)
        self.assertEqual(hours[45, 30], 3.0)   # south of the wall


if __name__ == "__main__":
    unittest.main()
