"""上位の 1 km 四方の、建物の建て詰まり方と高さを比べる (東京 23 区だけ)。

再現の手順: 01 を流したあと、CACHE と PLT (PLATEAU 建築物モデル 東京都23区 2025 年度から、棟ごとの高さ、地上階数、用途、屋根面積、
経度、緯度を抜いた CSV のフォルダ。packages/pipeline の plateau 高さの抽出を使う) を入れて python3 06_buildings.py
建ぺいの割合は、棟の屋根面積の合計を、1 km 四方の面積 (道路、水面、公園も含む) で割ったもの。建築基準法の建ぺい率ではない。
面積が欠けた棟には、その場所の 5 階以下の棟の中央値を入れる。渋谷区は 6 割以上の棟で面積が欠けるので比べない。
"""
import os, glob, importlib.util, pandas as pd, numpy as np
from pathlib import Path
s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_rank2020.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
b = pd.concat([pd.read_csv(f) for f in glob.glob(os.environ["PLT"] + "/*.csv")]).drop_duplicates("gml_id")
b["ha"] = b.height_m.where(b.height_m.between(0.5, 400)); b["ar"] = b.roof_area_m2.where(b.roof_area_m2.between(1, 2e5))
b["st"] = b.storeys_above.where(b.storeys_above.between(1, 70) & ~(b.storeys_above * 2.2 > b.ha + 10)).fillna((b.ha / 3.3).round().clip(1, 70)).fillna(2)
W = {"勝どき・晴海・月島": (17114, 12727), "西葛西": (17118, 12753), "千束・入谷・松が谷": (17143, 12730), "滝野川・上池袋": (17155, 12709), "大島・北砂": (17129, 12746),
     "小山・荏原": (17094, 12703), "元浅草・寿・蔵前": (17137, 12730), "大森北・南大井": (17080, 12712), "丸の内": (17122, 12724)}
out = []
for n, (r, c) in W.items():
    la, lo = a.latlon(r, c); q = b[b.lat.between(la, la + 1/120) & b.lon.between(lo, lo + 1/80)]; ar = a.cell_area(r) * 1e6
    miss = q.ar.isna().mean(); q = q.assign(ar=q.ar.fillna(q.ar[q.st <= 5].median())); fl = q.st * q.ar; res = q.usage.fillna("").str.contains("住宅")
    out.append([n, len(q), round(100 * miss, 1), round(100 * q.ar.sum() / ar, 1), round(fl.sum() / q.ar.sum(), 1), round(fl.sum() / ar * 100), int((q.st <= 3).sum()), int((q.ha >= 60).sum()), round(q.ha.max()), round(100 * fl[q.ha >= 60].sum() / fl.sum()), round(fl[res].sum() / ar * 100)])
print(pd.DataFrame(out, columns="場所 棟 面積欠け% 建物の覆う割合% 平均階数(面積の重み) 容積% 3階以下の棟 60m以上の棟 最高m 60m以上の床% 住宅系の容積%".split()).to_string())
