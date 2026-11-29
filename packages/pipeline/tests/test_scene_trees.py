"""scene_trees.placements: which trees of a trees.json stand in the scene, and each one's variant, turn and size."""
import unittest

from support import import_pipeline

sct = import_pipeline("plateau_inf.scene_trees")


def tree(osm, lnglat):
    return {"osm": osm, "lnglat": lnglat, "genus": "Ginkgo", "leaf_cycle": "deciduous", "form": "column",
            "height": 12.0, "crown": 4.5}


def flat(lnglat, origin):                       # a stand-in for blender_geo.local_meters: degrees as metres
    return lnglat[0] - origin[0], lnglat[1] - origin[1]


class Placements(unittest.TestCase):
    def test_trees_beyond_the_radius_are_left_out(self):
        trees = [tree(1, [10, 0]), tree(2, [300, 0])]
        got = sct.placements(trees, (0, 0), (0, 0), 250, flat)
        self.assertEqual([p["tree"]["osm"] for p in got], [1])
        self.assertEqual((got[0]["x"], got[0]["y"]), (10, 0))

    def test_a_tree_gets_the_same_variant_turn_and_size_on_every_run(self):
        trees = [tree(i, [i, 0]) for i in range(1, 40)]
        a = sct.placements(trees, (0, 0), (0, 0), 250, flat)
        b = sct.placements(trees, (0, 0), (0, 0), 250, flat)
        self.assertEqual(a, b)
        self.assertEqual({p["variant"] for p in a}, set(range(sct.VARIANTS)))
        self.assertTrue(all(0 <= p["turn"] < 360 for p in a))
        self.assertTrue(all(0.9 <= p["scale"] <= 1.1 for p in a))
        self.assertGreater(len({p["turn"] for p in a}), 30)

    def test_trees_of_one_row_differ_by_their_place_in_it(self):
        row = [tree(5, [i * 8, 0]) for i in range(8)]                  # one tree_row way: the same osm id
        got = sct.placements(row, (0, 0), (0, 0), 250, flat)
        self.assertGreater(len({(p["variant"], p["turn"]) for p in got}), 4)


if __name__ == "__main__":
    unittest.main()
