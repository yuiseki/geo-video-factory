"""単線の判定を、公式の値と突き合わせる。

手順: 02_sections.py のあと、リポジトリの根で (systemd-run で囲む) python3 03_check.py
比べる物: 東武鉄道「会社要覧 2026」の線路及び軌道延長 (線ごとの単線区間の km)、
国の鉄道統計年報 2024 年度 (9) の本線軌道延長と、このスクリプトの (単線 + 複線 x 2 ...) の会社ごとの比。
"""
import openpyxl, pandas as pd
C = "tmp/.cache/busiest-single-track/"
S = pd.read_parquet(C + "samples2.parquet"); S["km"] = S.len / 1000
T = {"伊勢崎線": 39.772, "日光線": 0, "亀戸線": 0, "大師線": .994, "野田線": 18.012, "佐野線": 22.340, "桐生線": 20.616, "小泉線": 18.431, "宇都宮線": 24.255, "鬼怒川線": 15.410, "東上本線": 14.812, "越生線": 9.867}
g = S[S.op == "東武鉄道"].groupby("line").apply(lambda d: pd.Series(dict(all=d.km.sum(), single=d.km[d.single].sum(), n0=d.km[d.n == 0].sum())), include_groups=False)
g["official"] = pd.Series(T); print(g.round(2)); print("東武の合計", g.single.sum(), sum(T.values()))
ws = openpyxl.load_workbook(C + "nenpo/002047416.xlsx", data_only=True).worksheets[0]
off = {str(r[0]).replace("\n", "").replace("　", ""): r[-1] for r in ws.iter_rows(min_row=8, values_only=True) if r[0] and isinstance(r[-1], (int, float))}
S["tr"] = S.n.clip(1, 4) * S.km
for o, d in S[~S.kind.isin(["新幹線"])].groupby("op"):
    k = o.replace("旅客鉄道", "旅客鉄道")
    if k in off and off[k] > 60: print(o, "線路の長さ", round(d.km.sum(), 1), "計算の軌道", round(d.tr.sum(), 1), "年報の本線軌道", off[k], "比", round(d.tr.sum() / off[k], 2))
