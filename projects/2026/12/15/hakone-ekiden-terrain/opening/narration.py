"""冒頭の語り。ここが正本。audio/ を書く。読みの直しは body/narration.py の RESPELL を共有する。"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import narration  # noqa: E402

LINES = [
    "箱根駅伝の5区は、なぜあんなに特別なのでしょうか。",
    "箱根駅伝のコースに、異変があります。往路の登りの69%が、5区だけに集まっています。",
    "しかも、同じ山を下る6区は、5区ほど特別になりません。",
    "217kmの地形と、21大会分の記録で確かめます。",
]

if __name__ == "__main__":
    narration.build(LINES, HERE)
