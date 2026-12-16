"""geoid: the height of the geoid above the GRS80 ellipsoid anywhere in Japan, from GSI's GSIGEO2011 grid.

PLATEAU stores ellipsoidal heights. Filled-in buildings stand on GSI's DEM (orthometric heights) and need the geoid
height of their own place to sit on the same ground: one Tokyo value (36.7 m) floated them about 4 m in Fukuoka."""
import unittest

import numpy as np

from support import import_pipeline

geoid = import_pipeline("plateau_pp.geoid")


class GridTest(unittest.TestCase):
    """The interpolation itself, on a small made-up grid (no download)."""

    def grid(self):
        # 3 rows (north to south) x 4 columns, node (row, col) at lon 130 + 0.5 col, lat 34 - 0.5 row
        values = np.array([[0, 1, 2, 3], [10, 11, 12, 13], [20, 21, 22, 23]], np.float32)
        return geoid.Grid(values, lon0=130.0, lat0=34.0, dlon=0.5, dlat=0.5, nodata=-32768.0)

    def test_nodes_give_their_own_values(self):
        g = self.grid()
        self.assertAlmostEqual(g.height(130.0, 34.0), 0.0)
        self.assertAlmostEqual(g.height(131.5, 33.0), 23.0)
        self.assertAlmostEqual(g.height(130.5, 33.5), 11.0)

    def test_between_nodes_is_bilinear(self):
        g = self.grid()
        self.assertAlmostEqual(g.height(130.25, 34.0), 0.5)
        self.assertAlmostEqual(g.height(130.0, 33.75), 5.0)
        self.assertAlmostEqual(g.height(130.25, 33.75), 5.5)

    def test_outside_the_grid_fails(self):
        with self.assertRaises(ValueError):
            self.grid().height(129.9, 33.5)
        with self.assertRaises(ValueError):
            self.grid().height(130.5, 34.1)

    def test_nodata_nearby_fails(self):
        values = np.array([[0, 1], [-32768, 3]], np.float32)
        g = geoid.Grid(values, lon0=130.0, lat0=34.0, dlon=0.5, dlat=0.5, nodata=-32768.0)
        with self.assertRaises(ValueError):
            g.height(130.25, 33.75)


class GsiGeo2011Test(unittest.TestCase):
    """The real grid (fetched once into the shared cache)."""

    @classmethod
    def setUpClass(cls):
        try:
            cls.g = geoid.gsigeo2011()
        except OSError as e:          # no network and no cached copy
            raise unittest.SkipTest(f"GSIGEO2011 grid unavailable: {e}")

    def test_matches_gsi_reference_points(self):
        # PROJ-data jp_gsi_README.txt: GSI's own calculator at hand-picked points (lat, lon, geoid height)
        for lat, lon, want in [(34.290, 135.630, 39.8601), (36.103, 140.087, 40.1817), (43.217, 143.129, 30.6389),
                               (38.675, 139.886, 40.1281), (36.344, 137.654, 42.8956), (33.179, 130.063, 32.3036),
                               (39.801, 141.322, 41.8862)]:
            self.assertAlmostEqual(self.g.height(lon, lat), want, delta=0.002, msg=(lat, lon))

    def test_fukuoka_is_not_tokyo(self):
        tokyo = geoid.geoid_height(139.79, 35.71)
        fukuoka = geoid.geoid_height(130.40, 33.59)
        self.assertAlmostEqual(tokyo, 36.7, delta=0.3)
        self.assertAlmostEqual(fukuoka, 32.6, delta=0.3)


if __name__ == "__main__":
    unittest.main()
