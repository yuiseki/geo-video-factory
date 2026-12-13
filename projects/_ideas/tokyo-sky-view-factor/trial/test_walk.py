"""Tests for walk.py: walking distance along the ways from a gate."""
import unittest

import numpy as np

from walk import Network


def way(*pts, **tags):
    return {"type": "way", "tags": {"highway": "footway", **tags}, "xy": np.array(pts, float)}


class WalkTest(unittest.TestCase):
    def test_along_a_straight_way(self):
        n = Network([way((0, 0), (100, 0))], step=5)
        d = n.from_point((0, 0), [(50, 0), (100, 0)])
        np.testing.assert_allclose(d, [50, 100], atol=0.01)

    def test_detour_round_a_barrier(self):
        # two parallel streets 20 m apart, joined only at x = 200: from (0,0) to (0,20) is 420 m, not 20 m
        n = Network([way((0, 0), (200, 0)), way((0, 20), (200, 20)), way((200, 0), (200, 20))], step=5)
        d = n.from_point((0, 0), [(0, 20)])
        self.assertAlmostEqual(d[0], 420, delta=0.5)

    def test_eye_off_the_ways_adds_the_straight_gap(self):
        n = Network([way((0, 0), (100, 0))], step=5)
        d = n.from_point((0, 0), [(40, 30)])
        self.assertAlmostEqual(d[0], 70, delta=0.5)

    def test_too_far_from_any_way_is_unreachable(self):
        n = Network([way((0, 0), (100, 0))], step=5, snap=50)
        d = n.from_point((0, 0), [(40, 80)])
        self.assertTrue(np.isinf(d[0]))

    def test_platforms_and_motorways_are_not_walked(self):
        ws = [way((0, 0), (100, 0)), way((100, 0), (100, 100), highway="platform"),
              way((0, 0), (0, 100), highway="motorway"), way((0, 100), (100, 100))]
        n = Network(ws, step=5, snap=10)
        self.assertTrue(np.isinf(n.from_point((0, 0), [(50, 100)])[0]))

    def test_private_ways_are_not_walked(self):
        ws = [way((0, 0), (100, 0), access="private")]
        n = Network(ws, step=5, snap=10)
        self.assertEqual(len(n.xy), 0)
        self.assertTrue(np.isinf(n.from_point((0, -5), [(100, 0)])[0]))

    def test_start_joins_the_largest_network_not_a_stray_piece(self):
        # a 4 m stray footway right at the gate, the street 20 m away
        ws = [way((0, 0), (4, 0)), way((-100, 20), (100, 20))]
        n = Network(ws, step=5, snap=60)
        d = n.from_point((0, 1), [(80, 20)])
        self.assertAlmostEqual(d[0], 19 + 80, delta=1)

    def test_indoor_corridors_are_not_walked(self):
        ws = [way((0, 0), (100, 0), indoor="yes")]
        self.assertEqual(len(Network(ws, step=5).xy), 0)

    def test_station_concourses_for_customers_are_walked(self):
        ws = [way((0, 0), (100, 0), access="customers")]
        self.assertEqual(len(Network(ws, step=5).xy), 21)

    def test_start_joins_a_way_at_ground_not_a_tunnel_under_the_gate(self):
        # a tunnel passes 2 m from the gate and surfaces far away; the street is 10 m from the gate
        ws = [way((-300, 2), (300, 2), tunnel="yes", layer="-1"), way((300, 2), (300, 10)),
              way((-300, 10), (300, 10))]
        n = Network(ws, step=5)
        d = n.from_point((0, 0), [(0, 10)])
        self.assertAlmostEqual(d[0], 10, delta=0.5)

    def test_covered_ways_and_bridges_are_not_starts_either(self):
        ws = [way((-50, 1), (50, 1), covered="yes"), way((-50, 2), (50, 2), bridge="yes", layer="2"),
              way((-50, 8), (50, 8))]
        n = Network(ws, step=5)
        self.assertAlmostEqual(n.from_point((0, 0), [(0, 8)])[0], 8, delta=0.5)

    def test_parallel_ways_a_few_metres_apart_are_joined(self):
        # a sidewalk drawn 4 m from the road without a shared node: one can step across
        ws = [way((0, 0), (200, 0)), way((0, 4), (200, 4)), way((200, 0), (200, 4))]
        n = Network(ws, step=5, join=5)
        self.assertAlmostEqual(n.from_point((0, 0), [(0, 4)])[0], 4, delta=0.5)

    def test_ways_farther_apart_than_join_are_not(self):
        ws = [way((0, 0), (200, 0)), way((0, 8), (200, 8)), way((200, 0), (200, 8))]
        n = Network(ws, step=5, join=5)
        self.assertAlmostEqual(n.from_point((0, 0), [(0, 8)])[0], 408, delta=0.5)


if __name__ == "__main__":
    unittest.main()
