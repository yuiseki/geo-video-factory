"""N02 の線路と駅に、電化しているかどうかの印を付ける。

再現の手順 (リポジトリの根で実行する。C は tmp/.cache/towns-without-electric-trains)
  1. osmium tags-filter <japan-260831.osm.pbf> w/railway=rail,light_rail,subway,tram,narrow_gauge,monorail -o $C/rail.osm.pbf
     osmium export $C/rail.osm.pbf -f geojsonseq -u type_id --geometry-types=linestring -x print_record_separator=false -o $C/rail.geojsonl
  2. N02-25_GML.zip (国土数値情報 鉄道 2025 年度、CC BY 4.0) を tmp/.cache/lost-rail-cities/n02 に展開する
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
やり方: N02 の線を約 200 m ごとに区切り、80 m 以内の OSM の本線 (service の印が無い線) を探す。線の名前が合う線を先に選び、
  無ければいちばん近い線を選ぶ。1 つの区間の中で多いほうを、その区間の値にする。
  新幹線、モノレール、案内軌条、浮上式は、種類だけで電化とする。鋼索線は外す。
  OVERRIDE は会社や国の資料で確かめて直した区間 (根拠は research/findings.md)。
出力: $C/sections.parquet、$C/stations.parquet
"""
import json, re
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd, shapely
from shapely import STRtree
C = Path("tmp/.cache/towns-without-electric-trains")
N = Path("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8")
J = "東日本旅客鉄道"; H = "北海道旅客鉄道"; W = "西日本旅客鉄道"; K = "九州旅客鉄道"
OVERRIDE = {**{k: 0.0 for k in [("JR東海交通事業", "城北線"), (K, "肥薩線"), (K, "日田彦山線"), (K, "日南線"), (K, "指宿枕崎線"), (K, "三角線"), (H, "日高線"), (H, "留萌線"),
    (H, "宗谷線"), (W, "美祢線"), (W, "姫新線"), (J, "左沢線"), (J, "石巻線"), (J, "飯山線"), (J, "陸羽西線"), (J, "男鹿線"), (J, "烏山線"), ("東海旅客鉄道", "紀勢線"), ("東海旅客鉄道", "高山線"), ("三陸鉄道", "南リアス線"), ("津軽鉄道", "津軽鉄道線"),
    ("関東鉄道", "竜ヶ崎線"), ("嵯峨野観光鉄道", "嵯峨野観光線")]},
  **{k: 1.0 for k in [("京王電鉄", "動物園線"), ("伊豆箱根鉄道", "大雄山線"), ("伊豆箱根鉄道", "駿豆線"), ("名古屋市", "6号線桜通線"), ("名古屋市", "上飯田線"),
    ("西武鉄道", "多摩川線"), ("豊橋鉄道", "東田本線"), ("近畿日本鉄道", "長野線"), ("阪急電鉄", "箕面線"), ("鹿児島市", "第一期線")]}}
CRS = "+proj=lcc +lat_1=33 +lat_2=43 +lat_0=37 +lon_0=137 +ellps=GRS80"

def osm():
    g, e, nm = [], [], []
    for l in open(C / "rail.geojsonl"):
        f = json.loads(l); p = f["properties"]
        if p.get("service"): continue
        g.append(shapely.linestrings(f["geometry"]["coordinates"]))
        v = p.get("electrified")
        e.append(np.nan if v is None else 0.0 if v == "no" else 1.0)
        nm.append(" ".join(str(p.get(k, "")) for k in ("name", "name:ja", "official_name", "alt_name")))
    return gpd.GeoDataFrame(dict(e=e, nm=nm), geometry=g, crs=4326).to_crs(CRS)

def main():
    o = osm(); og = o.geometry.values; tree = STRtree(og); oe = o.e.values; onm = o.nm.values
    s = gpd.read_file(N / "N02-25_RailroadSection.geojson").rename(columns=dict(N02_001="kind", N02_002="biz", N02_003="line", N02_004="op"))
    s = s[s.kind != "13"].reset_index(drop=True)
    geod = s.set_crs(4326, allow_override=True).geometry
    from pyproj import Geod
    G = Geod(ellps="GRS80"); s["km"] = [G.geometry_length(x) / 1000 for x in geod]
    m = s.set_crs(6668, allow_override=True).to_crs(CRS)
    s["always"] = (s.biz == "1") | s.kind.isin(["14", "15", "16", "17", "22", "23", "24", "25"])
    share, hit, named = [], [], []
    for i, geom in enumerate(m.geometry.values):
        if s.always[i]: share.append(1.0); hit.append(1.0); named.append(1.0); continue
        L = geom.length; k = max(1, int(L // 200) + 1)
        pts = shapely.line_interpolate_point(geom, (np.arange(k) + .5) / k * L)
        key = re.sub(r"(本線|線)$", "", s.line[i]); vals = []; nn = 0
        for p in pts:
            c = tree.query(p, predicate="dwithin", distance=80)
            c = c[~np.isnan(oe[c])]
            if not len(c): continue
            w = [j for j in c if key and key in onm[j]]
            if w: nn += 1; c = np.array(w)
            d = shapely.distance(og[c], p); vals.append(oe[c[d.argmin()]])
        share.append(np.mean(vals) if vals else np.nan); hit.append(len(vals) / k); named.append(nn / k)
    s["share"], s["hit"], s["named"] = share, hit, named
    s["elec"] = np.where(s.share.isna(), np.nan, s.share >= .5)
    for (op, line), v in OVERRIDE.items():
        q = (s.op == op) & (s.line == line); assert q.any(), (op, line); s.loc[q, "elec"] = v
    # 津軽線は新中小国信号場 (北緯 41.09 度あたり) より北が非電化
    q = (s.op == J) & (s.line == "津軽線") & (geod.bounds.maxy > 41.10); s.loc[q, "elec"] = 0.0
    s.to_parquet(C / "sections.parquet")
    t = gpd.read_file(N / "N02-25_Station.geojson").rename(columns=dict(N02_001="kind", N02_002="biz", N02_003="line", N02_004="op", N02_005="name", N02_005c="code", N02_005g="grp"))
    t = t[t.kind != "13"].reset_index(drop=True)
    # 駅の値: 同じ会社、同じ線の区間のうち、駅の線に重なるか触れる区間。1 つでも電化なら電化、非電化もあれば境目の駅
    idx = {k: g for k, g in s.groupby(["op", "line"])}
    a, b = [], []
    for r in t.itertuples():
        g = idx[(r.op, r.line)]; d = shapely.distance(g.geometry.values, r.geometry)
        e = g.elec.values[d <= max(d.min(), 1e-6) + 1e-9]
        a.append(bool((e == 1).any())); b.append(bool((e == 0).any()))
    t["el"], t["non"] = a, b
    t.to_parquet(C / "stations.parquet")
    q = s.groupby(["op", "line"]).apply(lambda g: pd.Series(dict(km=g.km.sum(), el=(g.km * (g.elec == 1)).sum(), non=(g.km * (g.elec == 0)).sum(), unk=(g.km * g.elec.isna()).sum(), named=(g.named * g.km).sum() / g.km.sum())), include_groups=False)
    q.round(1).to_csv(C / "lines.csv")
    print("合計", q[["km", "el", "non", "unk"]].sum().round(0).to_dict())
    print("混ざる線か不明"); print(q[((q.el > .2) & (q.non > .2)) | (q.unk > .2)].round(1).to_string())
if __name__ == "__main__": main()
