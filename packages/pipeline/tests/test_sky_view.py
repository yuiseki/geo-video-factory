import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from geo import sky_view as sv  # noqa: E402


def wall(x0, y0, x1, y1, z0, z1):
    """A vertical wall from (x0, y0) to (x1, y1), from z0 up to z1: two triangles."""
    a, b, c, d = (x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)
    return np.array([[a, b, c], [a, c, d]], float)


def box(x0, x1, y0, y1, z0, z1):
    """The twelve triangles of an axis-aligned box."""
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    quads = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    return np.array([[c[q[i]] for i in tri] for q in quads for tri in ((0, 1, 2), (0, 2, 3))])


def ring(radius, height, sides=720):
    """A closed round wall around the origin, `sides` flat panels."""
    t = np.linspace(0, 2 * np.pi, sides + 1)
    x, y = radius * np.cos(t), radius * np.sin(t)
    return np.concatenate([wall(x[i], y[i], x[i + 1], y[i + 1], 0, height) for i in range(sides)])


LONG = 1e5   # a wall this long stands for an infinite one


class FromSkyline(unittest.TestCase):
    def test_an_empty_horizon_is_all_sky(self):
        self.assertEqual(sv.svf_from_skyline(np.full(360, np.nan)), 1.0)

    def test_a_flat_horizon_at_elevation_h_leaves_cos_squared_h(self):
        self.assertAlmostEqual(sv.svf_from_skyline(np.full(360, 30.0)), np.cos(np.radians(30)) ** 2)

    def test_below_the_eye_counts_as_open(self):
        self.assertEqual(sv.svf_from_skyline(np.full(360, -10.0)), 1.0)

    def test_a_wall_overhead_closes_the_sky(self):
        self.assertEqual(sv.svf_from_skyline(np.full(360, 90.0)), 0.0)


class AgainstClosedForms(unittest.TestCase):
    """Sky view factor of a horizontal patch, Oke (1988), with beta the elevation of the top seen square on."""

    def test_open_ground(self):
        svf, _ = sv.sky_view_factors(np.zeros((0, 3, 3)), np.array([[0.0, 0.0, 0.0]]))
        self.assertEqual(svf[0], 1.0)

    def test_centre_of_a_street_canyon_is_cos_beta(self):
        h, w = 20.0, 10.0  # walls 20 m high, 10 m apart: beta = atan(20 / 5)
        tris = np.concatenate([wall(-LONG, -w / 2, LONG, -w / 2, 0, h), wall(-LONG, w / 2, LONG, w / 2, 0, h)])
        svf, _ = sv.sky_view_factors(tris, np.array([[0.0, 0.0, 0.0]]), bins=1440, radius=2 * LONG)
        self.assertAlmostEqual(svf[0], np.cos(np.arctan(h / (w / 2))), places=3)

    def test_one_wall_takes_half_of_what_a_canyon_takes(self):
        h, d = 10.0, 10.0
        tris = wall(-LONG, d, LONG, d, 0, h)
        svf, _ = sv.sky_view_factors(tris, np.array([[0.0, 0.0, 0.0]]), bins=1440, radius=2 * LONG)
        self.assertAlmostEqual(svf[0], (1 + np.cos(np.arctan(h / d))) / 2, places=3)

    def test_centre_of_a_round_court_is_cos_squared_beta(self):
        svf, _ = sv.sky_view_factors(ring(10.0, 10.0), np.array([[0.0, 0.0, 0.0]]), bins=720)
        self.assertAlmostEqual(svf[0], np.cos(np.radians(45)) ** 2, places=2)

    def test_the_eye_height_is_taken_from_the_eye(self):
        raised, _ = sv.sky_view_factors(ring(10.0, 10.0), np.array([[0.0, 0.0, 5.0]]), bins=720)
        self.assertAlmostEqual(raised[0], np.cos(np.arctan(0.5)) ** 2, places=2)

    def test_buildings_beyond_the_radius_are_left_out(self):
        tris = box(400, 420, -10, 10, 0, 200)
        near, _ = sv.sky_view_factors(tris, np.array([[0.0, 0.0, 0.0]]), radius=300)
        far, _ = sv.sky_view_factors(tris, np.array([[0.0, 0.0, 0.0]]), radius=600)
        self.assertEqual(near[0], 1.0)
        self.assertLess(far[0], 1.0)

    def test_many_eyes_at_once_each_get_their_own(self):
        tris = np.concatenate([wall(-LONG, -5, LONG, -5, 0, 20), wall(-LONG, 5, LONG, 5, 0, 20)])
        eyes = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 20.0], [0.0, 40.0, 0.0]])
        svf, sky = sv.sky_view_factors(tris, eyes, bins=360, radius=2 * LONG)
        self.assertEqual(sky.shape, (3, 360))
        self.assertLess(svf[0], 0.3)
        self.assertGreater(svf[1], 0.99)          # at the roof line nothing stands above the eye
        self.assertGreater(svf[2], 0.5)           # outside the canyon one wall is in front, low
        self.assertLess(svf[2], 1.0)


class FromRaster(unittest.TestCase):
    """A surface model as a grid of heights (a DSM from a point cloud): row 0 is the north edge."""

    def grid(self, half=200.0, res=0.5):
        n = int(2 * half / res)
        c = (np.arange(n) + 0.5) * res - half
        return np.meshgrid(c, -c), n

    def test_flat_ground_is_all_sky(self):
        (x, y), n = self.grid()
        sky = sv.raster_skyline(np.zeros((n, n)), (-200.0, 200.0), 0.5, np.array([[0.0, 0.0, 1.5]]), bins=360)
        self.assertEqual(sv.svf_from_skyline(sky[0]), 1.0)

    def test_centre_of_a_street_canyon_is_cos_beta(self):
        (x, y), n = self.grid()
        dsm = np.where(np.abs(y) > 5, 20.0, 0.0)            # 20 m walls 10 m apart, as far as the grid goes
        sky = sv.raster_skyline(dsm, (-200.0, 200.0), 0.5, np.array([[0.0, 0.0, 0.0]]), bins=720, radius=195)
        self.assertAlmostEqual(sv.svf_from_skyline(sky[0]), np.cos(np.arctan(20 / 5)), delta=0.01)

    def test_a_tower_beyond_the_radius_is_left_out(self):
        (x, y), n = self.grid()
        dsm = np.where((np.abs(x - 150) < 10) & (np.abs(y) < 10), 200.0, 0.0)
        eye = np.array([[0.0, 0.0, 1.5]])
        self.assertTrue(np.all(np.isnan(sv.raster_skyline(dsm, (-200.0, 200.0), 0.5, eye, radius=100))
                               | (sv.raster_skyline(dsm, (-200.0, 200.0), 0.5, eye, radius=100) <= 0)))
        self.assertGreater(np.nanmax(sv.raster_skyline(dsm, (-200.0, 200.0), 0.5, eye, radius=190)), 40)


class Covered(unittest.TestCase):
    def test_under_a_roof_and_beside_it(self):
        tris = box(-10, 10, -10, 10, 3, 30)        # a building on pilotis 3 m high
        eyes = np.array([[0.0, 0.0, 1.5], [20.0, 0.0, 1.5], [0.0, 0.0, 31.0]])
        self.assertEqual(sv.covered(tris, eyes).tolist(), [True, False, False])

    def test_the_floor_of_a_building_does_not_cover_an_eye_above_it(self):
        tris = np.array([[(-10, -10, 0), (10, -10, 0), (10, 10, 0)], [(-10, -10, 0), (10, 10, 0), (-10, 10, 0)]], float)
        self.assertFalse(sv.covered(tris, np.array([[0.0, 0.0, 1.5]]))[0])


class CoverHeights(unittest.TestCase):
    def test_the_height_of_the_lowest_face_over_each_eye(self):
        tris = np.concatenate([box(-10, 10, -10, 10, 6, 8), box(-10, 10, -10, 10, 20, 25)])   # a deck under a deck
        h = sv.cover_heights(tris, np.array([[0.0, 0.0, 1.5], [30.0, 0.0, 1.5]]))
        self.assertAlmostEqual(h[0], 6.0)
        self.assertTrue(np.isnan(h[1]))

    def test_covered_is_where_a_cover_height_exists(self):
        tris = box(-10, 10, -10, 10, 3, 30)
        eyes = np.array([[0.0, 0.0, 1.5], [20.0, 0.0, 1.5]])
        self.assertEqual(sv.covered(tris, eyes).tolist(), np.isfinite(sv.cover_heights(tris, eyes)).tolist())


class Recentre(unittest.TestCase):
    def setUp(self):
        canyon = np.concatenate([wall(-50, -5, 50, -5, 0, 10), wall(-50, 5, 50, 5, 0, 10)])
        self.edges = sv.model_edges(canyon)

    def test_an_eye_against_one_wall_moves_to_the_middle_of_the_street(self):
        xy, width = sv.recentre(self.edges, np.array([[0.0, 4.9]]), np.array([[1.0, 0.0]]), np.array([0.0]))
        np.testing.assert_allclose(xy[0], [0.0, 0.0], atol=1e-9)
        self.assertAlmostEqual(width[0], 10.0)

    def test_the_direction_of_the_street_may_be_either_way(self):
        xy, width = sv.recentre(self.edges, np.array([[3.0, -4.0]]), np.array([[-1.0, 0.0]]), np.array([0.0]))
        np.testing.assert_allclose(xy[0], [3.0, 0.0], atol=1e-9)
        self.assertAlmostEqual(width[0], 10.0)

    def test_with_a_wall_on_one_side_only_the_eye_stays(self):
        one = sv.model_edges(wall(-50, 5, 50, 5, 0, 10))
        xy, width = sv.recentre(one, np.array([[0.0, 4.0]]), np.array([[1.0, 0.0]]), np.array([0.0]))
        np.testing.assert_allclose(xy[0], [0.0, 4.0])
        self.assertTrue(np.isnan(width[0]))

    def test_a_gap_between_two_houses_does_not_pull_the_eye_in(self):
        # Kyojima: houses stand end-on to the street with slots of half a metre between them; the line across the
        # street from one eye ran down a slot to the next street, and the eye was put in the slot.
        gapped = np.concatenate([wall(-50, -5, 50, -5, 0, 10), wall(-50, 5, -0.25, 5, 0, 10),
                                 wall(0.25, 5, 50, 5, 0, 10), wall(-0.25, 5, -0.25, 15, 0, 10),
                                 wall(0.25, 5, 0.25, 15, 0, 10), wall(-50, 15, 50, 15, 0, 10)])
        xy, width = sv.recentre(sv.model_edges(gapped), np.array([[0.0, 2.0]]), np.array([[1.0, 0.0]]),
                                np.array([0.0]))
        np.testing.assert_allclose(xy[0], [0.0, 0.0], atol=1e-9)
        self.assertAlmostEqual(width[0], 10.0)

    def test_low_edges_are_not_walls(self):
        curb = np.concatenate([wall(-50, -5, 50, -5, 0, 10), wall(-50, 2, 50, 2, 0, 1.0), wall(-50, 5, 50, 5, 0, 10)])
        xy, width = sv.recentre(sv.model_edges(curb), np.array([[0.0, 1.0]]), np.array([[1.0, 0.0]]),
                                np.array([0.0]), min_height=2.0)
        np.testing.assert_allclose(xy[0], [0.0, 0.0], atol=1e-9)
        self.assertAlmostEqual(width[0], 10.0)


class GroundHeights(unittest.TestCase):
    def test_the_low_end_of_the_model_near_each_point(self):
        tris = np.concatenate([box(0, 10, 0, 10, 37.0, 60.0), box(100, 110, 0, 10, 39.0, 50.0)])
        z = sv.ground_heights(tris, np.array([[15.0, 5.0], [95.0, 5.0]]), radius=30)
        self.assertAlmostEqual(z[0], 37.0, places=3)
        self.assertAlmostEqual(z[1], 39.0, places=3)

    def test_a_point_with_no_model_near_is_nan(self):
        z = sv.ground_heights(box(0, 10, 0, 10, 0, 10), np.array([[500.0, 500.0]]), radius=30)
        self.assertTrue(np.isnan(z[0]))


class SunlitSteps(unittest.TestCase):
    """Which sun positions clear the skyline: skyline bin k spans azimuths k..k+1 times 360/bins, clockwise from north."""

    def test_open_horizon_sees_every_sun_above_it(self):
        sky = np.zeros((1, 360))
        lit = sv.sunlit(sky, np.array([120.0, 180.0, 240.0]), np.array([5.0, 30.0, -1.0]))
        np.testing.assert_array_equal(lit, [[True, True, False]])

    def test_wall_to_the_south_hides_the_low_sun_only_there(self):
        sky = np.zeros((1, 360))
        sky[0, 150:210] = 35.0                    # a wall from SSE to SSW, 35 degrees high
        lit = sv.sunlit(sky, np.array([120.0, 180.0, 240.0]), np.array([20.0, 30.0, 20.0]))
        np.testing.assert_array_equal(lit, [[True, False, True]])

    def test_nan_is_open_sky(self):
        sky = np.full((2, 180), np.nan)
        sky[1] = 50.0
        lit = sv.sunlit(sky, np.array([179.0]), np.array([30.0]))
        np.testing.assert_array_equal(lit, [[True], [False]])

    def test_bin_edges_follow_the_bin_count(self):
        sky = np.zeros((1, 180))
        sky[0, 90] = 40.0                         # 180-182 degrees with 2-degree bins
        lit = sv.sunlit(sky, np.array([179.9, 181.0, 182.1]), np.array([30.0, 30.0, 30.0]))
        np.testing.assert_array_equal(lit, [[True, False, True]])


if __name__ == "__main__":
    unittest.main()
