"""Old path of scene/orbit_render.py (world_model is the old name of plateau_inf): runs that file."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parents[1] / "scene/orbit_render.py"), run_name="__main__")
