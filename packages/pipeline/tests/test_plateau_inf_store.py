"""plateau_inf.store: PLATEAU Infinite's per-building cache (observations added, fused results published by revision)."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from plateau_inf import store as st
from photos.photo_use import NotPaintable

CC0 = {"license": "CC0 1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/"}


def obs_meta(layer="day", pose="sfm-1", taken="2026-11-29T13:55:00+09:00", **kw):
    return {**CC0, "layer": layer, "pose": pose, "taken": taken, **kw}


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patcher = mock.patch.dict(os.environ, {"GEO_VIDEO_CACHE": self.tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.store = st.Store()

    def test_root_is_versioned_under_the_shared_cache(self):
        self.assertEqual(self.store.root,
                         Path(self.tmp.name) / "plateau-inf" / f"v{st.PLATEAU_INF_VERSION}" / "public")

    def test_namespace_is_a_plain_name(self):
        self.assertEqual(st.Store(namespace="private").root.name, "private")
        for bad in ("../x", "", "a/b", "Public"):
            with self.assertRaises(ValueError):
                st.Store(namespace=bad)

    def test_building_dir_is_stable_and_safe(self):
        a = self.store.building("bldg_0a1b-2c3d")
        self.assertEqual(a.dir, self.store.building("bldg_0a1b-2c3d").dir)
        self.assertEqual(a.dir.name, "bldg_0a1b-2c3d")
        self.assertEqual(len(a.dir.parent.name), 2)
        odd = self.store.building("gsi:16/58210/25804#12")
        self.assertNotIn("/", odd.dir.name.replace(os.sep, ""))
        self.assertTrue(odd.dir.resolve().is_relative_to(self.store.root.resolve()))
        self.assertNotEqual(odd.dir, self.store.building("gsi:16/58210/25804#13").dir)

    def test_base_round_trip(self):
        b = self.store.building("bldg_1")
        self.assertIsNone(b.base())
        b.write_base({"plateau_pp": "0.3.0", "gml_id": "bldg_1"})
        self.assertEqual(b.base()["gml_id"], "bldg_1")
        self.assertEqual(list(self.store.buildings()), ["bldg_1"])

    def test_add_observation_writes_files_once(self):
        b = self.store.building("bldg_1")
        oid = b.add_observation("gyazo:abc", obs_meta(), {"face_0.png": b"png-bytes"})
        again = b.add_observation("gyazo:abc", obs_meta(), {"face_0.png": b"other"})
        self.assertEqual(oid, again)
        (o,) = b.observations()
        self.assertEqual(o["id"], oid)
        self.assertEqual(o["photo_ref"], "gyazo:abc")
        self.assertEqual((o["dir"] / "face_0.png").read_bytes(), b"png-bytes")
        self.assertEqual(o["files"], ["face_0.png"])

    def test_a_new_pose_is_a_new_observation(self):
        b = self.store.building("bldg_1")
        a = b.add_observation("gyazo:abc", obs_meta(pose="sfm-1"), {"f.png": b"1"})
        c = b.add_observation("gyazo:abc", obs_meta(pose="sfm-2"), {"f.png": b"2"})
        self.assertNotEqual(a, c)
        self.assertEqual(len(b.observations()), 2)

    def test_observations_by_layer(self):
        b = self.store.building("bldg_1")
        b.add_observation("p:1", obs_meta(layer="day"), {"f.png": b"1"})
        b.add_observation("p:2", obs_meta(layer="night"), {"f.png": b"2"})
        self.assertEqual([o["photo_ref"] for o in b.observations("night")], ["p:2"])
        self.assertEqual(sorted(b.layers_observed()), ["day", "night"])

    def test_only_cc0_and_public_domain_are_kept(self):
        b = self.store.building("bldg_1")
        with self.assertRaises(NotPaintable):
            b.add_observation("p:1", {**obs_meta(), "license": "CC BY 4.0", "license_url": ""}, {"f.png": b"1"})
        with self.assertRaises(NotPaintable):
            b.add_observation("registration-commons:9", obs_meta(), {"f.png": b"1"})
        self.assertEqual(b.observations(), [])
        self.assertFalse((b.dir / "obs").exists() and any((b.dir / "obs").iterdir()))

    def test_meta_must_say_layer_pose_and_time(self):
        b = self.store.building("bldg_1")
        for key in ("layer", "pose", "taken"):
            meta = obs_meta(); del meta[key]
            with self.assertRaises(ValueError):
                b.add_observation("p:1", meta, {"f.png": b"1"})

    def test_layer_names_are_plain(self):
        b = self.store.building("bldg_1")
        with self.assertRaises(ValueError):
            b.add_observation("p:1", obs_meta(layer="../day"), {"f.png": b"1"})
        with self.assertRaises(ValueError):
            b.publish("Day", [], {}, {})

    def test_a_failed_write_leaves_nothing(self):
        b = self.store.building("bldg_1")

        class Boom:
            def save(self, *a, **k):
                raise OSError("disk full")

        with self.assertRaises(OSError):
            b.add_observation("p:1", obs_meta(), {"a.png": b"1", "b.png": Boom()})
        self.assertEqual(b.observations(), [])
        self.assertEqual([p for p in (b.dir / "obs").iterdir()], [])

    def test_publish_is_deterministic_and_moves_current(self):
        b = self.store.building("bldg_1")
        o1 = b.add_observation("p:1", obs_meta(), {"f.png": b"1"})
        r1 = b.publish("day", [o1], {"fuse": "face"}, {"atlas.png": b"A1"})
        self.assertEqual(b.current("day").name, r1)
        self.assertEqual((b.current("day") / "atlas.png").read_bytes(), b"A1")
        self.assertEqual(b.publish("day", [o1], {"fuse": "face"}, {"atlas.png": b"A1"}), r1)
        o2 = b.add_observation("p:2", obs_meta(), {"f.png": b"2"})
        r2 = b.publish("day", [o2, o1], {"fuse": "face"}, {"atlas.png": b"A2"})
        self.assertNotEqual(r1, r2)
        self.assertEqual(b.current("day").name, r2)
        self.assertEqual([r["rev"] for r in b.revisions("day")], [r1, r2])
        manifest = json.loads((b.current("day") / "manifest.json").read_text())
        self.assertEqual(manifest["observations"], sorted([o1, o2]))
        self.assertEqual(manifest["params"], {"fuse": "face"})
        self.assertIsNone(b.current("night"))

    def test_publish_refuses_unknown_observations(self):
        b = self.store.building("bldg_1")
        with self.assertRaises(KeyError):
            b.publish("day", ["0123456789abcdef"], {}, {"atlas.png": b"x"})

    def test_publish_can_point_current_back(self):
        b = self.store.building("bldg_1")
        o1 = b.add_observation("p:1", obs_meta(), {"f.png": b"1"})
        o2 = b.add_observation("p:2", obs_meta(), {"f.png": b"2"})
        r1 = b.publish("day", [o1], {}, {"atlas.png": b"A1"})
        b.publish("day", [o1, o2], {}, {"atlas.png": b"A2"})
        b.set_current("day", r1)
        self.assertEqual(b.current("day").name, r1)
        with self.assertRaises(KeyError):
            b.set_current("day", "nope")


if __name__ == "__main__":
    unittest.main()
