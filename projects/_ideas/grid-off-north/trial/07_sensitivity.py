"""碁盤の目の判定のしきい値を変えたとき、「北を向かない」割合がどれだけ動くかを見る。

入力: REPO/tmp/.cache/grid-off-north/cells_S{1000,2000}.parquet (02_grid_towns.py の出力。判定前の全部の四方を含む)
使い方 (リポジトリの根から):
  uv run --no-project --with pandas --with pyarrow python -I projects/_ideas/grid-off-north/trial/07_sensitivity.py
出力: 標準出力 (trial/out/07_sensitivity.txt に写す)
"""
import pathlib
import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/grid-off-north"
for S in (1000, 2000):
    cells = pd.read_parquet(C / f"cells_S{S}.parquet")
    for frac in (0.5, 0.6, 0.7, 0.8):
        for bal in (0.0, 0.25, 0.5):
            g = cells[(cells.frac >= frac) & (cells.bal >= bal)]
            print(f"S={S} そろい率>={frac} 釣り合い>={bal}: 碁盤の目の四方 {len(g)}、"
                  f"5 度未満 {(g.tilt<5).mean():.1%}、10 度以上 {(g.tilt>=10).mean():.1%}、30 度以上 {(g.tilt>=30).mean():.1%}")
