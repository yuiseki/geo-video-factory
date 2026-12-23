"""別の境界 (国土数値情報 行政区域 2025 年版) の 5 道県で同じ数え方をして、結果が合うか確かめる。

再現の手順:
  - N03-20250101_{01,06,08,11,40}_GML.zip を <キャッシュ>/n03_2025/{01,06,08,11,40}.zip に置く (CC BY 4.0)
  - python3 -I 07_check_n03.py <キャッシュ> prep
  - 01_find_pieces.py $DATA <キャッシュ> muni n03_2025
  - python3 -I 07_check_n03.py <キャッシュ> cmp
"""
import collections, json, pathlib, sys
import geopandas as gpd, pyarrow as pa, pyarrow.parquet as pq, shapely

C = pathlib.Path(sys.argv[1])
PREF = {"01": "北海道", "06": "山形県", "08": "茨城県", "11": "埼玉県", "40": "福岡県"}
if sys.argv[2] == "prep":
    rows = []
    for p in PREF:
        d = gpd.read_file(f"zip://{C}/n03_2025/{p}.zip!N03-20250101_{p}.shp")
        g = collections.defaultdict(list)
        for r in d.itertuples():
            if r.N03_004:
                # 政令市は区を分けずに 1 つの市にまとめる
                g[r.N03_004].append(r.geometry) if r.N03_005 else g[(r.N03_003 or "") + r.N03_004].append(r.geometry)
        for n, v in g.items():
            rows.append(dict(code=p + n, pref=PREF[p], name=n, wkb=shapely.to_wkb(shapely.union_all(shapely.make_valid(v)))))
    pq.write_table(pa.Table.from_pylist(rows), C / "n03_2025.parquet")
    print(len(rows))
else:
    def poly(w):
        g = shapely.make_valid(shapely.from_wkt(w))
        return shapely.union_all([q for q in shapely.get_parts(shapely.get_parts(g)) if q.area > 0])

    def ok(r):
        return r["width"] >= 50 and 5 <= r["ha"] < 1500 and r["width"] / 2 + 100 <= r["depth"] < 4000 and r["ha"] / r["unit_ha"] < .15
    a = [r for r in map(json.loads, open(C / "classified.jsonl")) if r["width"] >= 50 and r["ha"] >= 5 and r["pref"] in PREF.values()]
    b = []
    for r in sorted((r for r in map(json.loads, open(C / "pieces_muni_n03_2025.jsonl")) if ok(r)), key=lambda r: -r["ha"]):
        r["g"] = poly(r["wkt"])
        if not any(q["code"] == r["code"] and shapely.intersection(q["g"], r["g"]).area > .5 * r["g"].area for q in b):
            b.append(r)
    for r in a:
        r["g"] = poly(r["wkt"])

    def hit(r, S):
        return any(shapely.intersection(r["g"], q["g"]).area > .5 * max(r["g"].area, q["g"].area) for q in S)
    for p in PREF.values():
        A, B = [r for r in a if r["pref"] == p], [r for r in b if r["pref"] == p]
        print(p, "国勢調査の境界", len(A), "N03", len(B), "重なる", sum(hit(r, B) for r in A))
    print("合計", len(a), len(b), sum(hit(r, b) for r in a))
    for r in a:
        if not hit(r, b): print("  国勢調査だけ", r["pref"], r["name"], r["river"], r["ha"], r["depth"])
    for r in b:
        if not hit(r, a): print("  N03 だけ", r["pref"], r["name"], r["river"], r["ha"], r["depth"])
