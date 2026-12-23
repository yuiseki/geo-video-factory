"""一覧の取りこぼしを、昔の土地利用図の走査 (01_landuse_scan.py) と突き合わせて見る。

再現手順: 01 と 02 の後に、リポジトリの根で python3 projects/_ideas/giant-factory-sites-today/trial/04_overlap.py
出力 trial/out/overlap.txt。一覧の場所から 1.2 km 以内に、走査の「工業地だったがいま工業の形が 6 割未満」の塊があれば「見つかった」。
"""
import csv
import math
from pathlib import Path

H = Path(__file__).resolve()
C = H.parents[4] / "tmp/.cache/giant-factory-sites-today"
S = []
for f in sorted(C.glob("scan_*.csv")):
    S += [(float(r["lat"]), float(r["lon"]), float(r["ha"]), float(r["share_industrial_now"])) for r in csv.DictReader(open(f))]
L, hit, blob = [], 0, 0
R = [r for r in csv.DictReader(open(H.parent / "out/sites.csv")) if r["name"] != "シャープ 堺"]  # 1982 年にはまだ無い
for r in R:
    a, o = float(r["lat"]), float(r["lon"])
    near = [s for s in S if math.hypot((s[0] - a) * 110.95, (s[1] - o) * 111.32 * math.cos(math.radians(a))) < 1.2]
    b, h = bool(near), any(s[3] < .6 for s in near)
    blob += b
    hit += h
    L.append(f'{r["name"]}: 昔の工業地の塊 {"ある" if b else "無い"}、走査の候補 {"入る" if h else "入らない"}')
L.append(f"合計 {len(R)} か所のうち、昔の図に塊がある {blob}、走査の候補に入る {hit}")
(H.parent / "out/overlap.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
