import math
import unittest
from collections import Counter

import numpy as np

from support import import_pipeline

shell = import_pipeline("landmarks.tokyo_skytree.shell")
lattice = import_pipeline("landmarks.tokyo_skytree.lattice")
mesh = import_pipeline("landmarks.tokyo_skytree.mesh")

# column-head centres at H294.5 m (C5 at 293.5 m), mm, from 大林組 宮川宏「東京スカイツリー建設における BIM 利用」
# (2013), read with x east and y north
BIM_294 = [(0.00, 16854.41), (-8386.00, 14550.87), (8386.00, 14550.87), (14556.72, 8404.32),
           (-14596.33, -8427.20), (-8408.40, -14537.93), (-16794.42, -12.92), (-14556.70, 8404.34),
           (14596.33, -8427.20), (16794.41, -12.92), (8408.41, -14537.92), (0.00, -16808.64)]


class ColumnTests(unittest.TestCase):
    def test_there_are_twelve_outer_columns(self):
        self.assertEqual(len(lattice.column_bearings(0.0)), 12)
        self.assertEqual(len(lattice.column_bearings(400.0)), 12)

    def test_the_columns_stand_where_the_builder_measured_them_at_294_5_m(self):
        got = lattice.column_points(294.5)
        want = np.array(BIM_294) / 1000
        for x, y in want:
            d = np.hypot(got[:, 0] - x, got[:, 1] - y).min()
            self.assertLess(d, 0.8, (x, y))

    def test_the_columns_group_by_fours_at_the_three_corners_of_the_foot(self):
        pts = lattice.column_points(0.0)
        b = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360
        for vertex in (90.0, 210.0, 330.0):
            near = np.abs((b - vertex + 180) % 360 - 180) < 40
            self.assertEqual(int(near.sum()), 4, vertex)

    def test_the_columns_stay_inside_the_envelope(self):
        for h in (0.0, 50.0, 150.0, 294.5, 330.0):
            pts = lattice.column_points(h)
            th = np.arctan2(pts[:, 1], pts[:, 0])
            self.assertTrue(np.all(np.hypot(pts[:, 0], pts[:, 1]) < shell.radius_at(h, th) + 1e-9), h)


class MemberTests(unittest.TestCase):
    def setUp(self):
        self.members = lattice.members()

    def kinds(self):
        return Counter(m.kind for m in self.members)

    def test_the_rings_come_every_12_5_m(self):
        zs = sorted({round(m.a[2], 3) for m in self.members if m.kind == "ring"})
        self.assertTrue(np.allclose(np.diff(zs), 12.5), zs[:5])

    def test_every_kind_of_member_is_there(self):
        k = self.kinds()
        for kind in ("column", "ring", "brace", "core", "gain_column", "gain_ring"):
            self.assertGreater(k[kind], 0, kind)

    def test_the_foot_columns_are_the_2_3_m_tubes(self):
        foot = [m for m in self.members if m.kind == "column" and m.a[2] == 0.0]
        self.assertEqual(len(foot), 12)
        self.assertAlmostEqual(max(m.diameter for m in foot), 2.3)

    def test_the_core_is_8_m_across_and_375_m_tall(self):
        core = [m for m in self.members if m.kind == "core"]
        self.assertAlmostEqual(core[0].diameter, 8.0)
        self.assertAlmostEqual(max(max(m.a[2], m.b[2]) for m in core), 375.0)

    def test_the_gain_tower_is_hexagonal_about_6_m_across_from_497_m(self):
        g = [m for m in self.members if m.kind == "gain_column"]
        starts = {(round(m.a[0], 2), round(m.a[1], 2)) for m in g if abs(m.a[2] - 497.0) < 1e-6}
        self.assertEqual(len(starts), 6)
        outer = [math.hypot(m.a[0], m.a[1]) + m.diameter / 2 for m in g if abs(m.a[2] - 497.0) < 1e-6]
        self.assertAlmostEqual(max(outer), 3.0, delta=0.01)   # 「ゲイン塔外周の直径約6m」

    def test_the_members_reach_the_tip(self):
        self.assertAlmostEqual(max(max(m.a[2], m.b[2]) for m in self.members), 634.0)


class SolidTests(unittest.TestCase):
    def test_the_antenna_stages_and_the_machine_room_are_solid(self):
        bands = shell.gain_solid_bands()
        self.assertEqual(bands[-1][1], 634.0)
        self.assertTrue(any(lo <= 540 <= hi for lo, hi in bands), bands)
        self.assertFalse(any(lo <= 510 <= hi for lo, hi in bands), bands)   # the bare 6 m gain tower

    def test_a_band_is_a_closed_slice_of_the_envelope(self):
        v, f = shell.band(335.0, 385.0)
        self.assertAlmostEqual(v[:, 2].min(), 335.0)
        self.assertAlmostEqual(v[:, 2].max(), 385.0)
        self.assertAlmostEqual(np.ptp(v[:, 0]), max(shell.width(h) for h in np.arange(335, 386, 5.0)), delta=0.5)


class TubeTests(unittest.TestCase):
    def test_a_tube_is_closed_and_has_its_length_and_width(self):
        v, f = mesh.tube((0, 0, 0), (0, 0, 10), 2.0, sides=8)
        edges = Counter()
        for tri in f:
            for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                edges[tuple(sorted((int(a), int(b))))] += 1
        self.assertEqual(set(edges.values()), {2})
        self.assertAlmostEqual(np.ptp(v[:, 2]), 10.0)
        self.assertAlmostEqual(np.ptp(v[:, 0]), 2.0, delta=1e-9)

    def test_a_slanted_tube_points_outwards(self):
        v, f = mesh.tube((1, 2, 3), (4, -2, 9), 0.5, sides=6)
        t = v[f]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        self.assertGreater(np.einsum("ij,ij->i", t[:, 0] - v.mean(0), n).sum(), 0)


if __name__ == "__main__":
    unittest.main()
