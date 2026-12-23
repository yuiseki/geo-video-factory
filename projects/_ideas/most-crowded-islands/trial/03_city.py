"""都会の区を、島と同じ「家並みの混み具合」で測る。

01 と同じ建物の面 (国土地理院 最適化ベクトルタイル、ズーム 16) と同じ作り方を、東京と大阪の区に当てる。
都会の家並みには会社や店の建物も入るので、住む人だけの混み具合としては低めに出る。
使い方 (リポジトリの根で、01 と同じ囲みと --with で):
  python -I projects/_ideas/most-crowded-islands/trial/03_city.py <bridged_cache> <terrain> <pub> <census25> <cache_dir>
出力: <cache_dir>/city/<区>.json (終わった区は飛ばす。2026-12-24 は台東区と墨田区まで。中央区は区の全部を一度につないで 29,306)
"""
import importlib.util, json
from pathlib import Path
import duckdb, numpy as np, pandas as pd, shapely

s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_density.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
W = {13: ["台東区", "墨田区", "中野区", "豊島区", "中央区"], 27: ["大阪市西成区", "大阪市生野区"], 23: ["名古屋市瑞穂区"]}
duckdb.sql("set memory_limit='1GB'")
PART = a.CACHE / "city"; PART.mkdir(exist_ok=True)
for p, cs in W.items():
    for c in cs:
        if (PART / f"{c}.json").exists():
            continue
        q = duckdb.sql(f"select KEY_CODE k, max(try_cast(JINKO as int)) j, list(geometry) g from read_parquet('{a.PUB}/estat-boundary-2020/data/parquet/r2ka{p}.parquet') where HCODE='8101' and CITY_NAME='{c}' group by 1").df()
        g = shapely.union_all([shapely.make_valid(shapely.from_wkb(bytes(b))) for l in q.g for b in l])
        lat = g.centroid.y
        g = shapely.transform(g, lambda v: np.c_[v[:, 0] * a.R / 180, np.log(np.tan(np.pi / 4 + np.radians(v[:, 1]) / 2)) * a.R / np.pi])
        s1 = np.cos(np.radians(lat)) ** 2 / 1e6
        # 1 km ほどの枠に分けて、1 枠ずつ家並みを作る (全部を一度につなぐと記憶が足りない)
        x0, y0, x1, y1 = g.bounds; hk = 0.
        for x in np.arange(x0, x1, 1500):
            for y in np.arange(y0, y1, 1500):
                u = shapely.intersection(g, shapely.box(x, y, x + 1500, y + 1500))
                if not u.is_empty:
                    hk += a.built(u, lat)[1]
        r = dict(name=c, pop=int(q.j.sum()), area_km2=g.area * s1, built_km2=hk); r["dA"] = r["pop"] / r["area_km2"]; r["dB"] = r["pop"] / hk
        (PART / f"{c}.json").write_text(json.dumps(r, ensure_ascii=False)); print(r, flush=True)
