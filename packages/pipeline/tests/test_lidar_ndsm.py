"""lidar_ndsm: ground (DTM) and top (DSM) grids from an airborne laser point cloud, and their difference."""
import unittest

import numpy as np

from support import import_pipeline

nd = import_pipeline("geo.lidar_ndsm")


class Grid(unittest.TestCase):
    def test_cells_keep_the_highest_or_the_lowest_point_and_empty_cells_are_nan(self):
        g = nd.Grid(x0=100.0, y1=50.0, res=1.0, width=3, height=2)
        x = np.array([100.2, 100.7, 102.5]); y = np.array([49.5, 49.1, 48.5]); z = np.array([5.0, 9.0, 3.0])
        top = g.rasterize(x, y, z, "max")
        low = g.rasterize(x, y, z, "min")
        self.assertEqual(top[0, 0], 9.0)
        self.assertEqual(low[0, 0], 5.0)
        self.assertEqual(top[1, 2], 3.0)      # row 1 is 1 to 2 m south of y1
        self.assertTrue(np.isnan(top[0, 1]))

    def test_points_outside_the_grid_are_dropped(self):
        g = nd.Grid(x0=0.0, y1=10.0, res=1.0, width=2, height=2)
        out = g.rasterize(np.array([-0.5, 2.5, 0.5]), np.array([9.5, 9.5, 10.5]), np.array([1.0, 2.0, 3.0]), "max")
        self.assertTrue(np.isnan(out).all())


class FillHoles(unittest.TestCase):
    def test_a_hole_in_a_slope_is_filled_linearly(self):
        dtm = np.tile(np.arange(20, dtype=float), (20, 1))   # rises 1 per column
        dtm[5:12, 6:14] = np.nan                              # a building
        filled = nd.fill_holes(dtm, block=8, margin=4)
        self.assertFalse(np.isnan(filled).any())
        np.testing.assert_allclose(filled, np.tile(np.arange(20, dtype=float), (20, 1)), atol=1e-9)

    def test_cells_beyond_every_ground_point_take_the_nearest(self):
        dtm = np.full((4, 4), np.nan); dtm[0, 0] = 2.0; dtm[0, 1] = 2.0; dtm[1, 0] = 2.0
        filled = nd.fill_holes(dtm, block=4, margin=0)
        self.assertTrue((filled == 2.0).all())


class Ndsm(unittest.TestCase):
    def test_height_above_ground_is_never_negative_and_no_top_means_ground(self):
        dsm = np.array([[10.0, np.nan], [4.0, 30.0]])
        dtm = np.array([[5.0, 5.0], [5.0, 6.0]])
        np.testing.assert_allclose(nd.ndsm(dsm, dtm), [[5.0, 0.0], [0.0, 24.0]])


if __name__ == "__main__":
    unittest.main()
