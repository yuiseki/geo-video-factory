"""冒頭の語り。ここが正本。audio/ を書く。読みの直しは body/narration.py の RESPELL を共有する。"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import narration  # noqa: E402

LINES = [
    "箱根駅伝の往路の登りは、69%が5区だけに集まっています。なぜでしょうか。",
    "この異変が起きている5区は、10区間の中でも特別な区間です。",
    "ところが、同じ山を下る6区は、5区ほど特別になりません。",
    "217kmの地形と、21大会分の記録で確かめます。",
]

if __name__ == "__main__":
    narration.build(LINES, HERE)
