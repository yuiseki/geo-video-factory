"""副の数: 100 ha 以上 300 ha 未満のニュータウンについて、いちばん近い駅までの距離のおおよそを出す。

  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/newtowns-without-rail/trial/07_wider.py <手元の公開データの根>
使う物: 国土交通省「全国のニュータウンリスト」(2022 地区)。連たんは施行面積を足して 1 つに数える。
街の場所は、同じ市町村の町丁字 (2020 年国勢調査) から、地区名か愛称の語幹で拾う。拾えない街は
trial/wider_towns.tsv に自分で書いた町名を使う。どちらでも場所が決まらない街は「場所が決まらない」と数える。
中心は町丁字の代表点の人口による重み付き平均で、02_distance.py (250 m メッシュ) より粗い。
"""
import re, sys, warnings
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[4]; H = Path(__file__).resolve().parent; P = Path(sys.argv[1]); C = ROOT / "tmp/.cache/newtowns-without-rail"
v = pd.read_excel(C / "mlit/001257060.xls", sheet_name=0, header=None).iloc[6:]
v = v[pd.to_numeric(v[0], errors="coerce").notna()]; v["ha"] = pd.to_numeric(v[7], errors="coerce")
v["key"] = v[6].where(v[6].notna(), v[0].astype(str))
M = {r[0]: r[1] for r in (l.rstrip("\n").split("\t") for l in open(H / "wider_towns.tsv")) if len(r) == 2}
st = gpd.read_file(ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson").to_crs(6668)
PREF = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()
CUT = r"ニュ[ー－]タウン|パークタウン|団地|ネオポリス|特定|第[一二三四五六七八九十0-9１-９、第]+|[（(].*|[0-9１-９].*|地区|住宅|駅.*|[ⅠⅡⅢ]"
cache = {}
def load(p):
    if p not in cache:
        d = pd.read_parquet(P / f"estat-boundary-2020/data/parquet/r2ka{PREF.index(p) + 1:02d}.parquet")
        q = gpd.GeoSeries.from_wkb(d.geometry, crs=6668).representative_point()
        cache[p] = pd.DataFrame(dict(c=d.CITY_NAME.fillna(""), s=d.S_NAME.fillna(""), n=pd.to_numeric(d.JINKO, errors="coerce").fillna(0), x=q.x.values, y=q.y.values, ha=pd.to_numeric(d.AREA, errors="coerce") / 1e4))
    return cache[p]
CITY = {"札幌市": "0110", "仙台市": "0410"}
out = []
for k, g in v.groupby("key", sort=False):
    ha = g.ha.sum()
    if not 100 <= ha < 300: continue
    r = g.iloc[0]; d = load(r[1]); cs = [c[:-1] for c in re.split("[、,]", str(r[3])) if c]; no = str(r[0]); how = "名前"
    DESIG = d.c.str.contains("|".join(map(re.escape, cs))) if r[3] not in ("札幌市", "仙台市", "千葉市", "横浜市", "川崎市", "名古屋市", "京都市", "大阪市", "堺市", "神戸市", "広島市", "北九州市", "福岡市", "さいたま市", "浜松市", "岡山市", "熊本市") else d.c.str.endswith("区")
    q = d[DESIG]
    if no in M: s = q[q.s.str.contains(M[no])]; how = "自分で指定"
    else:
        s = q[:0]
        for nm in [r[5], r[4]]:
            if nm != nm: continue
            t = re.sub(CUT, "", str(nm)).strip()
            t = re.sub("ヶ|ケ|が|ガ", "[ヶケがガ]", t)
            if len(t) >= 2: s = q[q.s.str.startswith(t[:12]) if "[" not in t else q.s.str.match(t)]
            if len(s): break
    s = s[s.n > 0]; rec = dict(no=int(no), pref=r[1], city=r[3], name=(r[5] if r[5] == r[5] else r[4]) if r[6] != r[6] else r[6], ha=ha, start=g[9 + 1 if False else 11].min() if False else r[11], plan_pop=r[18], how=how)
    if len(s) and s.n.sum() > 300:
        x, y = np.average(s.x, weights=s.n), np.average(s.y, weights=s.n)
        z = st[st.geometry.bounds.minx.between(x - .5, x + .5) & st.geometry.bounds.miny.between(y - .5, y + .5)]
        rec.update(n_town=len(s), town_ha=round(s.ha.sum()), pop=int(s.n.sum()), lon=round(x, 4), lat=round(y, 4), spread=round(max((s.x.max() - s.x.min()) * 91, (s.y.max() - s.y.min()) * 111), 1))
        if len(z):
            e = z.to_crs(f"+proj=tmerc +lat_0=35 +lon_0={x:.3f} +ellps=GRS80"); dd = e.distance(gpd.GeoSeries.from_xy([x], [y], crs=6668).to_crs(e.crs)[0]); i = dd.idxmin(); rec.update(km=round(dd[i] / 1000, 2), station=st.N02_005[i])
    out.append(rec)
R = pd.DataFrame(out).sort_values("km", ascending=False); R.to_csv(H.parent / "research/wider.csv", index=False)
print(len(R), "場所あり", R.km.notna().sum(), "2 km 超", (R.km > 2).sum()); print(R[R.km > 1.8].drop(columns=["pref", "lon", "lat"]).to_string())
print("NONE", " ".join(f"{r.no}:{r.city}{r['name']}" for _, r in R[R.km.isna()].iterrows()))
