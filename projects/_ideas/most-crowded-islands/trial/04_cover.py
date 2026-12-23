"""家並みの面が、島の建物の何割を含むかを出す (散らばった家の島では、家並みで割った値が意味を持たないため)。

01 の結果を見たあとに足した確かめ。1 ha 未満の家並みを捨てるので、与論島や黒島のように家が散らばる島では、人の大半が面の外に住んでいる。
使い方: 01 と同じ囲みと --with、同じ引数で python -I .../04_cover.py。出力: <cache_dir>/cover.parquet (poly, cover)
"""
import importlib.util
from pathlib import Path
import pandas as pd, shapely

s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_density.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
d = pd.read_parquet(a.CACHE / "rank.parquet"); d = d[d.built_km2.notna()]
isl = pd.read_parquet(a.BR / "islands.parquet", columns=["wkb"]).wkb
b = pd.read_parquet(a.CACHE / "built.parquet").set_index("poly").wkb
o = []
for r in d.itertuples():
    q = a.buildings(shapely.from_wkb(isl.loc[r.poly]))
    h = shapely.from_wkb(b.loc[r.poly]); shapely.prepare(h)
    w = shapely.area(q); o.append((r.poly, float(w[shapely.intersects(h, shapely.centroid(q))].sum() / w.sum()) if len(q) else 0.))
pd.DataFrame(o, columns=["poly", "cover"]).to_parquet(a.CACHE / "cover.parquet"); print(len(o))
