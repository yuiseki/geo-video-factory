"""移動に使う地面の絵を先に作る。使い方は鉄道の回の prep.py と同じ。"""

import runpy
from pathlib import Path

import road

runpy.run_path(str(Path(road.F.__file__).with_name("prep.py")))
