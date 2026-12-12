"""lidar_viaduct: a viaduct cut out of the point cloud's height above ground, as a slab the renderer can place."""
import json
import struct
import unittest

import numpy as np

from support import import_pipeline

lv = import_pipeline("geo.lidar_viaduct")


class Mask(unittest.TestCase):
    def test_cells_near_the_line_and_high_enough_are_kept_and_parts_away_from_it_are_not(self):
        nd = np.zeros((9, 9))
        nd[4, 1:8] = 12.0           # the viaduct along row 4
        nd[3, 1:8] = 12.0
        nd[0:2, 0:2] = 30.0         # a building in the corner, inside the buffer but not touching the line
        line = np.zeros((9, 9), bool); line[4, 1:8] = True
        mask = lv.viaduct_mask(nd, line, buffer_cells=4, min_height=5.0)
        self.assertTrue(mask[4, 1:8].all() and mask[3, 1:8].all())
        self.assertFalse(mask[0:2, 0:2].any())
        self.assertFalse(mask[4, 0])

    def test_a_tower_joined_to_the_viaduct_is_cut_off_by_the_height_cap(self):
        nd = np.zeros((5, 5)); nd[2, :] = 12.0; nd[0:2, 2] = 180.0     # a tower touching the viaduct
        line = np.zeros((5, 5), bool); line[2, :] = True
        mask = lv.viaduct_mask(nd, line, buffer_cells=3, min_height=5.0, max_height=25.0)
        self.assertTrue(mask[2].all())
        self.assertFalse(mask[0:2, 2].any())

    def test_a_small_piece_on_the_line_beyond_a_gap_is_dropped(self):
        nd = np.zeros((3, 30)); nd[1, 0:20] = 12.0; nd[1, 26:28] = 12.0     # the viaduct, a gap, a shed
        line = np.zeros((3, 30), bool); line[1, :] = True
        mask = lv.viaduct_mask(nd, line, buffer_cells=1, min_height=5.0, min_share=0.2)
        self.assertTrue(mask[1, 0:20].all())
        self.assertFalse(mask[1, 26:28].any())

    def test_a_low_cell_on_the_line_is_not_a_viaduct(self):
        nd = np.zeros((3, 3)); nd[1, 1] = 2.0
        line = np.zeros((3, 3), bool); line[1, :] = True
        self.assertFalse(lv.viaduct_mask(nd, line, buffer_cells=1, min_height=5.0).any())


class Slab(unittest.TestCase):
    def test_the_bottom_hangs_at_most_the_thickness_below_the_top_and_never_below_the_ground(self):
        top = np.array([[30.0, 18.0]]); ground = np.array([[15.0, 15.0]])
        np.testing.assert_allclose(lv.slab_bottom(top, ground, 6.0), [[24.0, 15.0]])


class SmoothTop(unittest.TestCase):
    def test_a_pole_on_the_deck_goes_and_a_tower_beside_it_does_not_leak_in(self):
        dsm = np.full((7, 15), 15.0); dsm[2:5, :] = 30.0; dsm[3, 7] = 37.0    # the deck with a pole
        dsm[0:2, :] = 120.0                                                      # a tower beside the deck
        mask = np.zeros_like(dsm, bool); mask[2:5, :] = True
        top = lv.smooth_top(dsm, mask, size=5)
        np.testing.assert_allclose(top[mask], 30.0, atol=0.01)


class Triangles(unittest.TestCase):
    grid = dict(x0=0.0, y1=2.0, res=1.0)

    def test_one_cell_is_a_closed_box(self):
        top = np.array([[10.0]]); bottom = np.array([[4.0]]); mask = np.array([[True]])
        tris = lv.heightfield_triangles(top, bottom, mask, **self.grid)
        self.assertEqual(len(tris), 12)
        self.assertEqual(tris[..., 2].max(), 10.0)
        self.assertEqual(tris[..., 2].min(), 4.0)
        np.testing.assert_allclose([tris[..., 0].min(), tris[..., 0].max(), tris[..., 1].min(), tris[..., 1].max()], [0, 1, 1, 2])

    def test_two_level_neighbours_share_no_wall_and_a_step_gets_one(self):
        mask = np.array([[True, True]])
        flat = lv.heightfield_triangles(np.array([[10.0, 10.0]]), np.array([[4.0, 4.0]]), mask, **self.grid)
        self.assertEqual(len(flat), 4 + 4 + 12)       # top, bottom, 6 outer walls
        step = lv.heightfield_triangles(np.array([[10.0, 12.0]]), np.array([[4.0, 4.0]]), mask, **self.grid)
        self.assertEqual(len(step), 4 + 4 + 12 + 2)   # and the step between them


class Glb(unittest.TestCase):
    def test_the_glb_holds_ecef_offsets_in_y_up_order_and_one_colour(self):
        tri = np.array([[[1.0, 2.0, 3.0], [1.0, 3.0, 3.0], [2.0, 2.0, 4.0]]])   # ECEF metres
        payload = lv.glb_from_ecef(tri, rtc=[1.0, 2.0, 3.0], rgb=(0.9, 0.7, 0.1))
        self.assertEqual(payload[:4], b"glTF")
        n = struct.unpack_from("<I", payload, 12)[0]
        doc = json.loads(payload[20:20 + n])
        acc = doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
        self.assertEqual(acc["count"], 3)
        binary = payload[20 + n + 8:]
        view = doc["bufferViews"][acc["bufferView"]]
        pos = np.frombuffer(binary[view["byteOffset"]:view["byteOffset"] + view["byteLength"]], np.float32).reshape(-1, 3)
        np.testing.assert_allclose(pos, [[0, 0, 0], [0, 0, -1], [1, 1, 0]])     # (dx, dz, -dy)
        self.assertEqual(doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"][3], 1)


if __name__ == "__main__":
    unittest.main()
