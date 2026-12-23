"""描画用の軽いキャッシュを書き出す (冒頭 opening/compose.py と本編 body/common.py が読む)。

データ: tmp/.cache/joya-no-kane/gsi_mesh.parquet (03 の出力)、gsi_temples.parquet (04 の出力)、
        --admin で渡す jp-admin-2026-09 の data/ (prefectures.parquet、municipalities.parquet)、
        --boundary で渡す令和2年国勢調査 小地域境界の parquet/ (r2ka01〜47.parquet)
出力: tmp/.cache/joya-no-kane/ に
      joya_gsi_mesh.npz    pref, pop, lon, lat, dist, n1k, ok_out, ok_in (250 m マスごと)
      joya_gsi_temples.npz lon, lat, pref
      joya_jp_low.json, joya_jp_hi.json  都道府県の陸の輪郭 (約 1.5 km と約 120 m に単純化)。
                           jp-admin の面は水面調査区 (HCODE 8154) を含み、東京湾や伊勢湾の海の上に
                           角ばった線が出るので、町丁・字 (HCODE 8101) だけを溶かして作る
      joya_stats.json      (宗教統計調査は dl_estat/r6_pref.xls) 台本の数字の検算と、章のグラフの元 (全国、都道府県、章で使う市区町村)
使い方: ホストの資源制限の下で
      python3 trial/09_export_render_cache.py --admin <jp-admin-2026-09/data> --boundary <estat-boundary-2020/data/parquet>
      輪郭だけ作り直すときは --outlines-only を足す
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import duckdb
import numpy as np

REPO = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp" / ".cache" / "joya-no-kane"
# 05_audible_distance.py の値 (m): 田舎、郊外、住宅の密集地、ビル街
REACH = {"out80": (4008, 1355, 477, 156), "out86": (6210, 2413, 901, 308),
         "in80": (593, 477, 273, 156), "in86": (1110, 901, 532, 308)}


def reach(dens: np.ndarray, r: tuple[int, ...]) -> np.ndarray:
    return np.where(dens < 1000, r[0], np.where(dens < 4000, r[1], np.where(dens < 10000, r[2], r[3])))


def prune(g: dict, tol: float) -> dict:
    """外周だけ残し、画面で 1 画素にもならない島を捨てて座標を丸める (読み込みを軽くするため)。"""
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    out = []
    for poly in polys:
        r = np.asarray(poly[0])
        if np.ptp(r, axis=0).max() >= tol * 1.5:
            out.append([np.round(r, 5).tolist()])
    return {"type": "MultiPolygon", "coordinates": out}


def write_outlines(con: duckdb.DuckDBPyConnection, admin: Path, boundary: Path) -> None:
    names = dict(con.execute(f"SELECT DISTINCT pref_code, pref FROM '{admin}/prefectures.parquet'").fetchall())
    feats: dict[str, list] = {"low": [], "hi": []}
    for code in sorted(names):
        # KIGO_D = D1 は、ほかの都府県の飛び地を囲む側の県が埋めている面 (同じ土地の二重どり)
        con.execute(f"CREATE OR REPLACE TEMP TABLE land AS SELECT ST_Union_Agg(ST_MakeValid(ST_GeomFromWKB(geometry))) g "
                    f"FROM '{boundary}/r2ka{code}.parquet' WHERE HCODE = '8101' AND KIGO_D IS DISTINCT FROM 'D1'")
        for name, tol in (("low", 0.015), ("hi", 0.0012)):
            g = con.execute(f"SELECT ST_AsGeoJSON(ST_SimplifyPreserveTopology(g, {tol})) FROM land").fetchone()[0]
            feats[name].append({"pref_code": code, "pref": names[code], "geom": prune(json.loads(g), tol)})
        print("outline", code, names[code], flush=True)
    for name, f in feats.items():
        (CACHE / f"joya_jp_{name}.json").write_text(json.dumps(f, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--admin", required=True, type=Path)
    ap.add_argument("--boundary", required=True, type=Path)
    ap.add_argument("--outlines-only", action="store_true")
    a = ap.parse_args()
    con = duckdb.connect()
    con.execute("SET memory_limit='5GB'; SET threads=4; INSTALL spatial; LOAD spatial;")

    write_outlines(con, a.admin, a.boundary)
    if a.outlines_only:
        return

    m = con.execute(f"SELECT * FROM '{CACHE}/gsi_mesh.parquet'").fetchnumpy()
    m = {k: np.asarray(v) for k, v in m.items()}
    pref = m["pref"].astype(str)
    np.savez(CACHE / "joya_gsi_mesh.npz", pref=pref.astype("U2"), pop=m["pop"].astype(np.int32),
             lon=m["lon"], lat=m["lat"], dist=m["dist"].astype(np.float32), n1k=m["n1k"].astype(np.int16),
             ok_out=m["ok_out"].astype(bool), ok_in=m["ok_in"].astype(bool))
    t = con.execute(f"SELECT lon, lat, pref_code FROM '{CACHE}/gsi_temples.parquet'").fetchnumpy()
    np.savez(CACHE / "joya_gsi_temples.npz", lon=np.asarray(t["lon"]), lat=np.asarray(t["lat"]),
             pref=np.asarray(t["pref_code"]).astype("U2"))

    pop, dist, n1k = m["pop"].astype(float), m["dist"], m["n1k"]
    dens = pop / 0.0625
    ok = {k: dist <= reach(dens, r) for k, r in REACH.items()}

    def summary(sel: np.ndarray) -> dict:
        p, d = pop[sel], dist[sel]
        o = np.argsort(d)
        cs = np.cumsum(p[o]) / p.sum()
        return {"pop": int(p.sum()), "w500": p[d <= 500].sum() / p.sum(), "w1000": p[d <= 1000].sum() / p.sum(),
                "w2000": p[d <= 2000].sum() / p.sum(), "over2000": int(p[d > 2000].sum()),
                "median": float(d[o][np.searchsorted(cs, 0.5)]), "p90": float(d[o][np.searchsorted(cs, 0.9)]),
                "n1k": float((n1k[sel] * p).sum() / p.sum()), **{k: p[v[sel]].sum() / p.sum() for k, v in ok.items()}}

    names = dict(con.execute(f"SELECT DISTINCT pref_code, pref FROM '{a.admin}/prefectures.parquet'").fetchall())
    stats: dict = {"japan": summary(np.ones(len(pop), bool)), "pref": {}, "muni": {}}
    for c in sorted(names):
        stats["pref"][c] = {"name": names[c], **summary(pref == c)}
    for key in ("w1000", "out80", "in80"):
        for i, c in enumerate(sorted(names, key=lambda c: -stats["pref"][c][key]), 1):
            stats["pref"][c]["rank_" + key] = i
    # 宗教統計調査 (令和 6 年度) と OSM の寺の数を県ごとに並べる
    import xlrd
    sh = xlrd.open_workbook(str(CACHE / "dl_estat" / "r6_pref.xls")).sheet_by_name("仏教系宗教団体")
    official = {f"{int(sh.cell_value(r, 0)):02d}": int(sh.cell_value(r, 3)) for r in range(9, sh.nrows)
                if isinstance(sh.cell_value(r, 0), float) and 1 <= sh.cell_value(r, 0) <= 47}
    for col, f in (("gsi", "gsi_temples"), ("osm", "temples")):
        n = dict(con.execute(f"SELECT pref_code, count(*) FROM '{CACHE}/{f}.parquet' GROUP BY 1").fetchall())
        for c in names:
            stats["pref"][c][col] = int(n.get(c, 0))
            stats["pref"][c]["official"] = official[c]
    # 累積分布 (距離 0〜3 km、20 m きざみ)
    edges = np.arange(0, 3001, 20)
    o = np.argsort(dist)
    cs = np.concatenate([[0.0], np.cumsum(pop[o]) / pop.sum()])
    stats["cdf"] = [[int(e), float(cs[np.searchsorted(dist[o], e, side="right")])] for e in edges]

    import pyarrow as pa
    con.register("mc", pa.table({"i": np.arange(len(pop)), "lon": m["lon"], "lat": m["lat"]}))
    want = {"港区": "pref_code='13' AND name LIKE '%港区'", "江東区": "pref_code='13' AND name LIKE '%江東区'",
            "東京23区": "pref_code='13' AND name LIKE '%区'", "京都市": "pref_code='26' AND city='京都市'",
            "大阪市中央区": "pref_code='27' AND city='大阪市' AND ward='中央区'",
            "千葉市美浜区": "pref_code='12' AND city='千葉市' AND ward='美浜区'", "浦安市": "pref_code='12' AND city='浦安市'",
            "うるま市": "city='うるま市'", "浦添市": "city='浦添市'", "宜野湾市": "city='宜野湾市'",
            "沖縄市": "city='沖縄市'", "滝沢市": "city='滝沢市'"}
    for n, cond in want.items():
        ii = [r[0] for r in con.execute(
            f"WITH g AS (SELECT ST_Union_Agg(geometry::GEOMETRY) g FROM '{a.admin}/municipalities.parquet' WHERE {cond} "
            "AND (NOT (city LIKE '%市' AND ward IS NULL AND "f"{'TRUE' if 'ward=' in cond else 'FALSE'}))) "
            "SELECT mc.i FROM mc, g WHERE ST_Intersects(g.g, ST_Point(mc.lon, mc.lat))").fetchall()]
        sel = np.zeros(len(pop), bool)
        sel[ii] = True
        stats["muni"][n] = summary(sel)
        if n == "江東区":  # 2 km より遠い人がどの緯度に住むか (湾岸の埋立地かどうかの確かめ)
            far = sel & (dist > 2000)
            stats["muni"][n]["far_south_of_35.665"] = float(pop[far & (m["lat"] < 35.665)].sum() / pop[far].sum())
    (CACHE / "joya_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=0), encoding="utf-8")
    print(json.dumps(stats["japan"], ensure_ascii=False))
    for n, s in stats["muni"].items():
        print(n, {k: round(v, 3) for k, v in s.items()})
    for c in ("13", "14", "27", "12", "11", "46", "47", "19", "16", "32", "41", "18"):
        s = stats["pref"][c]
        print(s["name"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
    print("== done ==")


if __name__ == "__main__":
    main()
