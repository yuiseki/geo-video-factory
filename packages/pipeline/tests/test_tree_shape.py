"""tree_shape: a low-poly street tree (trunk, limbs, leaf clumps) of a form and size, and its leaves' colour by season."""
import unittest

import numpy as np

from support import import_pipeline

ts = import_pipeline("plateau_inf.tree_shape")


def extent(mesh, part=None):
    f = mesh["faces"] if part is None else mesh["faces"][mesh["part"] == part]
    v = mesh["verts"][np.unique(f)]
    return v.min(0), v.max(0)


class Shape(unittest.TestCase):
    def test_the_tree_is_as_tall_and_as_wide_as_asked_and_stands_on_its_origin(self):
        for form in ts.FORMS:
            m = ts.tree_mesh(form, height=12.0, crown=6.0, seed=1)
            lo, hi = extent(m)
            self.assertAlmostEqual(lo[2], 0.0, places=6, msg=form)
            self.assertLess(abs(hi[2] - 12.0), 12.0 * 0.1, msg=form)
            width = max(hi[0] - lo[0], hi[1] - lo[1])
            self.assertLess(abs(width - 6.0), 6.0 * 0.25, msg=form)
            centre = (lo[:2] + hi[:2]) / 2
            self.assertLess(np.abs(centre).max(), 1.0, msg=form)

    def test_the_trunk_is_thin_and_under_the_leaves(self):
        m = ts.tree_mesh("round", height=10.0, crown=8.0, seed=3)
        v, f = m["verts"], m["faces"]
        trunk = v[np.unique(f[m["part"] == ts.WOOD])]
        low = trunk[trunk[:, 2] < 1.0]
        self.assertLess(np.hypot(low[:, 0], low[:, 1]).max(), 0.5)
        leaf_lo, _ = extent(m, ts.LEAVES)
        self.assertGreater(leaf_lo[2], 1.5)                   # people walk under a street tree

    def test_the_same_seed_gives_the_same_tree_and_another_seed_another(self):
        a = ts.tree_mesh("vase", 13.0, 9.0, seed=7)
        b = ts.tree_mesh("vase", 13.0, 9.0, seed=7)
        c = ts.tree_mesh("vase", 13.0, 9.0, seed=8)
        self.assertTrue(np.array_equal(a["verts"], b["verts"]))
        self.assertFalse(np.array_equal(a["verts"], c["verts"]))

    def test_a_bare_tree_keeps_its_limbs_and_drops_its_leaves(self):
        m = ts.tree_mesh("vase", 13.0, 9.0, seed=7, leaves=False)
        self.assertFalse((m["part"] == ts.LEAVES).any())
        _, hi = extent(m, ts.WOOD)
        self.assertGreater(hi[2], 13.0 * 0.6)                 # limbs reach up into where the crown was

    def test_forms_differ_where_the_crown_is_widest(self):
        def widest_at(form):
            m = ts.tree_mesh(form, 12.0, 6.0, seed=2)
            v = m["verts"][np.unique(m["faces"][m["part"] == ts.LEAVES])]
            r = np.hypot(v[:, 0], v[:, 1])
            return v[np.argmax(r), 2] / 12.0
        self.assertLess(widest_at("cone"), widest_at("round"))
        self.assertGreater(widest_at("vase"), widest_at("cone"))

    def test_a_tree_is_light_enough_for_hundreds_in_a_scene(self):
        for form in ts.FORMS:
            self.assertLess(len(ts.tree_mesh(form, 12.0, 6.0, seed=1)["faces"]), 2500, msg=form)

    def test_an_unknown_form_fails(self):
        with self.assertRaises(ValueError):
            ts.tree_mesh("palm", 10.0, 4.0, seed=1)


class Season(unittest.TestCase):
    def test_ginkgo_turns_yellow_and_zelkova_rust_in_autumn(self):
        y = ts.leaf_colour("Ginkgo", "deciduous", "autumn")
        z = ts.leaf_colour("Zelkova", "deciduous", "autumn")
        self.assertGreater(y[0], 0.6); self.assertGreater(y[1], 0.5); self.assertLess(y[2], 0.2)
        self.assertGreater(z[0], z[1]); self.assertLess(z[2], 0.15)

    def test_deciduous_trees_are_bare_in_winter_and_evergreens_stay_green(self):
        self.assertIsNone(ts.leaf_colour("Ginkgo", "deciduous", "winter"))
        g = ts.leaf_colour("Cinnamomum", "evergreen", "winter")
        self.assertGreater(g[1], g[0]); self.assertGreater(g[1], g[2])

    def test_cherries_flower_pink_in_spring(self):
        p = ts.leaf_colour("Cerasus", "deciduous", "spring")
        self.assertGreater(p[0], 0.8); self.assertGreater(p[2], p[1] - 0.1); self.assertGreater(p[0], p[1])

    def test_summer_is_green_for_every_tree(self):
        for genus in (None, "Ginkgo", "Zelkova", "Cerasus", "Cornus"):
            c = ts.leaf_colour(genus, "deciduous", "summer")
            self.assertGreater(c[1], c[0], msg=genus)

    def test_an_unknown_season_fails(self):
        with self.assertRaises(ValueError):
            ts.leaf_colour("Ginkgo", "deciduous", "monsoon")


if __name__ == "__main__":
    unittest.main()
