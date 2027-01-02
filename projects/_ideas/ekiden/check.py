"""駅伝のショートの台本を点検する。使い方: python3 check.py [担当のフォルダ名...]

点検の規則は shin-stations/check.py と同じ。原文の置き場は tmp/.cache/ekiden/<担当>/raw/。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).parent
AREAS = ["origin", "long-lost", "new-year", "nationwide"]
_spec = importlib.util.spec_from_file_location("shin_check", HERE.parent / "shin-stations/check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
base.HERE, base.RAW = HERE, HERE.parents[2] / "tmp/.cache/ekiden"

if __name__ == "__main__":
    sys.exit(1 if base.main(sys.argv[1:] or AREAS) else 0)
