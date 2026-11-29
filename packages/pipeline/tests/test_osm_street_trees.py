"""osm_street_trees: the trees of a scene from OSM tree nodes and tree rows, with a size and a form per genus."""
import json
import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import import_pipeline

stt = import_pipeline("plateau_inf.osm_street_trees")

O = (139.0, 35.0)
KX = 111320.0 * math.cos(math.radians(35.0))


def east(m):
    return 139.0 + m / KX


def local(tree):
    lon, lat = tree["lnglat"]
    return ((lon - O[0]) * KX, (lat - O[1]) * 110950.0)


def node(i, lon, lat, **tags):
    return {"type": "node", "id": i, "lon": lon, "lat": lat, "tags": tags}


class FromNodes(unittest.TestCase):
    def test_a_tree_node_keeps_its_place_genus_and_leaves(self):
        els = [node(1, 139.0, 35.0, natural="tree", genus="Ginkgo", leaf_type="broadleaved", leaf_cycle="deciduous")]
        [t] = stt.from_overpass(els)
        self.assertEqual(t["from"], "osm")
        self.assertEqual(t["osm"], 1)
        self.assertEqual(t["lnglat"], [139.0, 35.0])
        self.assertEqual((t["genus"], t["leaf_cycle"]), ("Ginkgo", "deciduous"))
        self.assertEqual(t["form"], "column")
        self.assertEqual((t["height"], t["crown"]), stt.SIZE["Ginkgo"])

    def test_mapped_height_and_crown_win_over_the_genus_size(self):
        els = [node(1, 139.0, 35.0, natural="tree", genus="Zelkova", height="9 m", diameter_crown="6")]
        [t] = stt.from_overpass(els)
        self.assertEqual((t["height"], t["crown"]), (9.0, 6.0))
        self.assertEqual(t["form"], "vase")

    def test_an_untagged_tree_is_a_round_deciduous_broadleaf_and_says_so(self):
        [t] = stt.from_overpass([node(1, 139.0, 35.0, natural="tree")])
        self.assertEqual(t["form"], "round")
        self.assertEqual((t["height"], t["crown"]), stt.SIZE[None])
        self.assertEqual(t["leaf_cycle"], "deciduous")
        self.assertTrue(t["guessed"])

    def test_the_genus_is_read_from_the_species_when_untagged(self):
        [t] = stt.from_overpass([node(1, 139.0, 35.0, natural="tree", species="Zelkova serrata")])
        self.assertEqual(t["genus"], "Zelkova")
        self.assertFalse(t["guessed"])

    def test_needleleaved_evergreens_are_cones(self):
        [t] = stt.from_overpass([node(1, 139.0, 35.0, natural="tree", leaf_type="needleleaved",
                                      leaf_cycle="evergreen")])
        self.assertEqual(t["form"], "cone")

    def test_ginkgo_tagged_needleleaved_stays_a_deciduous_column(self):
        # OSM maps Ginkgo both ways (it is neither); it sheds its leaves, never a conifer cone
        [t] = stt.from_overpass([node(1, 139.0, 35.0, natural="tree", genus="Ginkgo", leaf_type="needleleaved",
                                      leaf_cycle="deciduous")])
        self.assertEqual(t["form"], "column")


class FromRows(unittest.TestCase):
    def test_a_tree_row_gets_a_tree_every_spacing_with_its_tags(self):
        els = [{"type": "node", "id": 10, "lon": 139.0, "lat": 35.0},
               {"type": "node", "id": 11, "lon": east(40), "lat": 35.0},
               {"type": "way", "id": 5, "nodes": [10, 11],
                "tags": {"natural": "tree_row", "genus": "Ginkgo", "leaf_cycle": "deciduous"}}]
        trees = stt.from_overpass(els, row_spacing=8)
        self.assertEqual([round(local(t)[0]) for t in trees], [0, 8, 16, 24, 32, 40])
        self.assertTrue(all(t["from"] == "tree_row" and t["osm"] == 5 and t["genus"] == "Ginkgo" for t in trees))

    def test_a_row_tree_within_half_the_spacing_of_a_mapped_tree_is_the_same_tree(self):
        els = [{"type": "node", "id": 10, "lon": 139.0, "lat": 35.0},
               {"type": "node", "id": 11, "lon": east(16), "lat": 35.0},
               {"type": "way", "id": 5, "nodes": [10, 11], "tags": {"natural": "tree_row"}},
               node(20, east(9), 35.0, natural="tree", genus="Zelkova")]
        trees = stt.from_overpass(els, row_spacing=8)
        self.assertEqual(sorted(round(local(t)[0]) for t in trees), [0, 9, 16])      # the row tree at 8 m is the mapped one
        self.assertEqual([t["osm"] for t in trees if t["from"] == "osm"], [20])

    def test_the_place_of_each_tree_is_the_same_on_every_run(self):
        els = [node(i, east(i * 3), 35.0, natural="tree") for i in range(5)]
        self.assertEqual(stt.from_overpass(els), stt.from_overpass(list(reversed(els))))


class Fetch(unittest.TestCase):
    def test_a_box_is_asked_once_from_the_own_overpass_and_kept_in_the_shared_cache(self):
        calls = []

        def fetch(url, query):
            calls.append((url, query))
            return {"elements": [node(1, 139.0, 35.0, natural="tree")]}

        with tempfile.TemporaryDirectory() as root, \
                mock.patch.dict(os.environ, {"GEO_VIDEO_CACHE": root, "OVERPASS_URL": "https://overpass.example/api"}):
            path = stt.trees_file([139.0, 35.0, 139.01, 35.01], fetch=fetch)
            again = stt.trees_file([139.0, 35.0, 139.01, 35.01], fetch=lambda u, q: self.fail("asked again"))
            doc = json.loads(Path(path).read_text())
            self.assertEqual(path, again)
            self.assertTrue(str(path).startswith(root))
        self.assertEqual(len(calls), 1)
        self.assertIn("tree_row", calls[0][1])
        self.assertIn("ODbL", doc["source"])
        self.assertEqual(len(doc["trees"]), 1)

    def test_no_public_server_is_ever_called(self):
        with mock.patch.dict(os.environ, {}, clear=True), self.assertRaises(SystemExit):
            stt.trees_file([139.0, 35.0, 139.01, 35.01], fetch=lambda u, q: {"elements": []})


if __name__ == "__main__":
    unittest.main()
