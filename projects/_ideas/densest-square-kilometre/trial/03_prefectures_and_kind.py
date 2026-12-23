"""都道府県ごとの 1 位、上位の升の住まい方と施設の人、端島の順位、秘匿の有無、昼の人口。

再現の手順: 01 を流したあと、CACHE、PQ (250 m メッシュの parquet のフォルダ)、BND (2020 年の町丁境界の parquet のフォルダ)、
FLOW (全国の人流オープンデータの parquet のフォルダ) を入れて python3 03_prefectures_and_kind.py
都道府県の 1 位は、1 km 四方の中の人の過半がその県に住む窓だけを数える (県境の窓が両方に出るのを防ぐ)。
"""
import os, importlib.util, duckdb, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import box
from pathlib import Path
s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_rank2020.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
C, PQ, BND = os.environ["CACHE"], os.environ["PQ"], os.environ["BND"]
def load(table, cols):
    """1 升 1 行の表。県境で 2 行に分かれた升は足す。先頭の列には、行の多い県でなく県ごとの値も残す。"""
    q = ", ".join(f"sum(coalesce(try_cast({table}{c:03d} as bigint),0))::int v{c}, max(({table}{c:03d}='*')::int) h{c}" for c in cols)
    d = duckdb.sql(f"select KEY_CODE k, prefecture::int pref, {q} from '{PQ}/{table}.parquet' group by 1,2").df()
    d["r"], d["c"] = a.decode(d.k); return d
def local(d, r0, c0, shape, col="v1"):
    g = np.zeros(shape, np.int32); np.add.at(g, (d.r - r0, d.c - c0), d[col]); return g
def at(d, r, c, col): return int(d.loc[d.r.between(r, r + 3) & d.c.between(c, c + 3), col].sum())
def towns(r, c, n=3):
    lat, lon = a.latlon(r, c); b = box(lon, lat, lon + 1/80, lat + 1/120)
    out = []
    for f in PREFS_NEAR(lat, lon):
        d = TOWN(f); d = d[d.intersects(b)]
        if len(d):
            w = d.intersection(b).area / d.area * d.JINKO; x = d.assign(w=w)
            out.append(x[["CITY_NAME", "S_NAME", "w"]])
    t = pd.concat(out); t["b"] = t.S_NAME.fillna("").str.replace(r"[一二三四五六七八九十]+丁目.*", "", regex=True)
    cc = t.groupby("CITY_NAME").w.sum().sort_values(ascending=False); q = t.groupby(["CITY_NAME", "b"]).w.sum().sort_values(ascending=False).head(n)
    return cc.index[0], "、".join(x[1] for x in q.index), round(t.w.sum())
_c = {}
def TOWN(f):
    if f not in _c:
        d = duckdb.sql(f"select CITY_NAME,S_NAME,try_cast(JINKO as double) JINKO, geometry g from '{BND}/r2ka{f:02d}.parquet' where HCODE='8101'").df()
        import shapely; _c[f] = gpd.GeoDataFrame(d.drop(columns="g"), geometry=shapely.from_wkb([bytes(x) for x in d.g]), crs=4612); 
        if len(_c) > 6: _c.pop(next(iter(_c)))
    return _c[f]
NEAR = None
def PREFS_NEAR(lat, lon): return NEAR
if __name__ == "__main__":
    D = load("T001102", [1]); res = []
    for p in range(1, 48):
        x = D[(D.pref == p) & ((p != 13) | (D.r > 34.5 * 480))]; r0, c0 = x.r.min() - 4, x.c.min() - 4
        sh = (x.r.max() - r0 + 5, x.c.max() - c0 + 5)
        y = D[(D.r >= r0) & (D.c >= c0) & (D.r < r0 + sh[0]) & (D.c < c0 + sh[1])]
        W, wp = a.windows(local(y, r0, c0, sh)), a.windows(local(x, r0, c0, sh))
        A = np.array([a.cell_area(r0 + i) for i in range(W.shape[0])]); rows = []
        for step in (4, 1):
            m = np.where(wp * 2 > W, W, 0)
            if step == 4:
                q = np.zeros_like(m); i0, j0 = (-r0) % 4, (-c0) % 4; q[i0::4, j0::4] = m[i0::4, j0::4]; m = q
            d = m / A[:, None]; i, j = np.unravel_index(d.argmax(), d.shape)
            NEAR = [p]; city, tw, _ = towns(i + r0, j + c0)
            rows += [int(m[i, j]), round(d[i, j]), city, tw, i + r0, j + c0]
        res.append([p] + rows); print(res[-1], flush=True)
    pd.DataFrame(res, columns="pref f_pop f_dens f_city f_towns f_r f_c s_pop s_dens s_city s_towns s_r s_c".split()).to_csv(C + "/pref2020.csv", index=False)
    print("== 上位の升の住まい方")
    cols = {"一戸建": 7, "共同住宅": 9, "共同1-2": 10, "共同3-5": 11, "共同6-10": 12, "共同11-14": 13, "共同15+": 14, "公営UR": 3}
    K = load("T001186", [1, 20] + list(cols.values()))
    for f in ("fixed2020", "slide2020"):
        d = pd.read_csv(f"{C}/{f}.csv").head(25); out = []
        for _, x in d.iterrows():
            r, c = int(x.r), int(x.c); n = at(K, r, c, "v1"); h = sum(at(K, r, c, f"h{v}") for v in cols.values())
            NEAR = [11, 12, 13, 14] if x.lon > 138 else [26, 27, 28]
            city, tw, chk = towns(r, c)
            out.append([int(x["rank"]), int(x["pop"]), round(x.dens), city, tw, chk, round(100 * (1 - at(K, r, c, "v20") / x["pop"]), 1)] + [round(100 * at(K, r, c, f"v{v}") / n) for v in cols.values()] + [h])
        o = pd.DataFrame(out, columns=["rank", "pop", "dens", "city", "towns", "町丁按分", "施設等%"] + [k + "%" for k in cols] + ["秘匿"])
        o.to_csv(f"{C}/{f}_kind.csv", index=False); print(f, "\n", o.to_string(), flush=True)
    D["R"], D["CC"] = D.r // 4, D.c // 4; M = D.groupby(["R", "CC"]).v1.sum()
    for n in (5259, 5267): print("端島", n, "人なら、固定の 1 km の升で上から", int((M > n).sum()) + 1, "番目 / 人のいる升", int((M > 0).sum()))
    K["R"], K["CC"] = K.r // 4, K.c // 4; gi = (M - K.groupby(["R", "CC"]).v20.sum()).sort_values(ascending=False).head(12)
    for (r, c), v in gi.items(): print("施設等の人", v, "/", M[(r, c)], round((r * 4 + 2) / 480, 4), round(100 + (c * 4 + 2) / 320, 4))
    J = load("T001142", [1]); J = J[J.r.between(34 * 480, 36.5 * 480) & J.c.between(35 * 320, 41 * 320)]; r0, c0 = J.r.min() // 4 * 4, J.c.min() // 4 * 4
    w2 = a.windows(local(J, r0, c0, (J.r.max() - r0 + 5, J.c.max() - c0 + 5)).astype(np.int64))
    print("JGD2011 固定\n", a.top_nonoverlap(w2, r0, c0, 6, 4).to_string(), "\nJGD2011 ずらし\n", a.top_nonoverlap(w2, r0, c0, 6).to_string())
