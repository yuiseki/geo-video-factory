"""Old path of plateau_inf/path_render.py (world_model is the old name of plateau_inf): runs that file."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parents[1] / "plateau_inf/path_render.py"), run_name="__main__")
