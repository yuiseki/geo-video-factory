import json
import math
import struct
import unittest
from collections import Counter

import numpy as np

from support import import_pipeline

shell = import_pipeline("landmarks.tokyo_skytree.shell")
mesh = import_pipeline("landmarks.tokyo_skytree.mesh")
gltf = import_pipeline("landmarks.tokyo_skytree.gltf")
build = import_pipeline("landmarks.tokyo_skytree.build")


def extent(points, azimuth_deg):
    """Width of a section seen from a viewer standing at azimuth (0 = north, clockwise)."""
    a = math.radians(azimuth_deg)
    across = np.array([math.cos(a), -math.sin(a)])   # the direction across the line of sight
    d = points @ across
    return d.max() - d.min()


class ProfileTests(unittest.TestCase):
    def test_the_profile_runs_from_the_foot_to_the_tip(self):
        prof = shell.load_profile()
        self.assertEqual(prof[0][0], 0.0)
        self.assertEqual(prof[-1][0], shell.HEIGHT)
        self.assertEqual(shell.HEIGHT, 634.0)
        heights = [h for h, _ in prof]
        self.assertEqual(heights, sorted(heights))

    def test_the_width_at_the_foot_is_the_published_triangle(self):
        self.assertAlmostEqual(shell.width(0.0), 68.0, places=6)

    def test_the_correction_fades_out_by_315_m(self):
        raw = dict(shell.load_profile())
        self.assertEqual(shell.ROUND_AT, 315.0)   # 大林組 2013 (the builder, the newest of 300, 315 and 320 m)
        self.assertAlmostEqual(shell.width(320.0), raw[320.0], places=6)
        self.assertAlmostEqual(shell.width(360.0), raw[360.0], places=6)


class SectionTests(unittest.TestCase):
    def test_the_foot_is_an_equilateral_triangle_of_side_68_m(self):
        pts = shell.section(0.0)
        r = np.hypot(pts[:, 0], pts[:, 1])
        # circumradius of an equilateral triangle of side 68 m, and its inradius
        self.assertAlmostEqual(r.max(), 68 / math.sqrt(3), delta=0.05)
        self.assertAlmostEqual(r.min(), 68 / (2 * math.sqrt(3)), delta=0.05)

    def test_one_side_of_the_foot_runs_east_west_on_the_south(self):
        pts = shell.section(0.0)
        south = pts[pts[:, 1] < pts[:, 1].min() + 0.01]
        self.assertAlmostEqual(np.ptp(south[:, 0]), 68.0, delta=0.5)   # the whole side lies on the southern line
        self.assertAlmostEqual(extent(pts, 180), 68.0, delta=0.05)     # seen from the south: the side, 68 m

    def test_the_section_is_round_from_315_m(self):
        for h in (315.0, 400.0, 600.0):
            pts = shell.section(h)
            r = np.hypot(pts[:, 0], pts[:, 1])
            self.assertLess(np.ptp(r) / r.mean(), 1e-9, h)
            self.assertAlmostEqual(2 * r.mean(), shell.width(h), places=6)

    def test_the_section_rounds_steadily_in_between(self):
        def roundness(h):
            r = np.hypot(*shell.section(h).T)
            return r.min() / r.max()
        values = [roundness(h) for h in (0, 80, 160, 240, 315)]
        self.assertEqual(values, sorted(values))
        self.assertAlmostEqual(values[0], 0.5, delta=0.01)

    def test_the_radius_at_any_bearing_matches_the_section(self):
        pts = shell.section(100.0)
        th = np.arctan2(pts[:, 1], pts[:, 0])
        self.assertTrue(np.allclose(shell.radius_at(100.0, th), np.hypot(pts[:, 0], pts[:, 1])))

    def test_the_section_can_be_turned(self):
        a = shell.section(0.0)
        b = shell.section(0.0, rotation_deg=90.0)
        self.assertAlmostEqual(extent(b, 90), extent(a, 180), delta=0.05)


class MeshTests(unittest.TestCase):
    def setUp(self):
        self.v, self.f = mesh.loft([shell.section(h) * 1.0 for h in (0.0, 100.0, 200.0)], [0.0, 100.0, 200.0])

    def test_the_loft_is_closed(self):
        edges = Counter()
        for tri in self.f:
            for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                edges[tuple(sorted((int(a), int(b))))] += 1
        self.assertEqual(set(edges.values()), {2})

    def test_the_faces_point_outwards(self):
        tris = self.v[self.f]
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        volume = np.einsum("ij,ij->i", tris[:, 0], n).sum() / 6
        self.assertGreater(volume, 0)

    def test_the_tower_envelope_is_634_m_tall(self):
        v, f = shell.envelope()
        self.assertAlmostEqual(v[:, 2].max(), 634.0)
        self.assertAlmostEqual(v[:, 2].min(), 0.0)


class GltfTests(unittest.TestCase):
    def test_a_glb_holds_the_mesh_with_z_up_turned_to_y_up(self):
        v = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
        f = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])
        blob = gltf.to_glb([("part", v, f, (0.8, 0.84, 0.88, 1.0))], extras={"source": "test"})
        magic, version, length = struct.unpack("<4sII", blob[:12])
        self.assertEqual((magic, version, length), (b"glTF", 2, len(blob)))
        jlen, jtype = struct.unpack("<II", blob[12:20])
        self.assertEqual(jtype, 0x4E4F534A)
        doc = json.loads(blob[20:20 + jlen])
        self.assertEqual(doc["meshes"][0]["name"], "part")
        self.assertEqual(doc["asset"]["extras"]["source"], "test")
        pos = doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
        self.assertEqual(pos["max"], [1.0, 1.0, 0.0])   # glTF is y-up: z (up) becomes y, y (north) becomes -z
        self.assertEqual(pos["min"], [0.0, 0.0, -1.0])


class BuildTests(unittest.TestCase):
    def test_the_build_writes_a_credited_glb(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "skytree.glb"
            build.main([str(out)])
            blob = out.read_bytes()
        jlen = struct.unpack("<I", blob[12:16])[0]
        doc = json.loads(blob[20:20 + jlen])
        self.assertIn("public domain", doc["asset"]["extras"]["credit"])
        self.assertEqual([m["name"] for m in doc["meshes"]], ["steel", "core", "decks", "gain_solids"])
        top = doc["accessors"][0]["max"][1]
        self.assertAlmostEqual(top, 634.0, places=3)


if __name__ == "__main__":
    unittest.main()
