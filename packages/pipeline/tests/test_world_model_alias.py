"""world_model is the old name of plateau_inf (PLATEAU Infinite); older scripts must keep importing and running."""
import importlib
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]


class WorldModelAliasTest(unittest.TestCase):
    def test_submodule_is_the_same_module(self):
        old = importlib.import_module("world_model.sim3")
        new = importlib.import_module("localize.sim3")
        self.assertIs(old, new)

    def test_from_import(self):
        from world_model import time_layers
        import plateau_inf.time_layers
        self.assertIs(time_layers, plateau_inf.time_layers)

    def test_python_dash_m_runs_the_new_module(self):
        out = subprocess.run([sys.executable, "-m", "world_model.build_atlas"], cwd=PIPELINE,
                             capture_output=True, text=True)
        self.assertNotIn("No module named", out.stderr)
        self.assertIn("build_atlas", out.stdout + out.stderr)

    def test_old_blender_script_paths_point_at_the_new_files(self):
        for name in ("pp_scene.py", "orbit_render.py", "path_render.py"):
            stub = PIPELINE / "world_model" / name
            self.assertTrue(stub.exists(), name)
            self.assertIn(f"scene/{name}", stub.read_text())
            self.assertTrue((PIPELINE / "scene" / name).exists(), name)
        self.assertIn("scene/render_shot_wd.sh", (PIPELINE / "world_model" / "render_shot_wd.sh").read_text())
        self.assertIn("video/render_edit.sh", (PIPELINE / "world_model" / "render_edit.sh").read_text())

    def test_stub_runs_the_new_file(self):
        # run_path on the stub executes the new file under __main__; without blender it fails on "import bpy"
        with self.assertRaises(ModuleNotFoundError) as e:
            runpy.run_path(str(PIPELINE / "world_model" / "orbit_render.py"), run_name="__main__")
        self.assertEqual(e.exception.name, "bpy")


if __name__ == "__main__":
    unittest.main()
