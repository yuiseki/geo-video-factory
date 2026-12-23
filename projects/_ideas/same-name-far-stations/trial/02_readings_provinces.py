"""読みの違い、旧国名の付く駅、別の市町村にある駅を数える。

再現の手順 (リポジトリの根で、01_count.py のあと):
  1. OpenStreetMap の日本の抽出 (ODbL、2026-08-31) から駅の点を取り出す
     osmium tags-filter -R japan-260831.osm.pbf n/railway=station,halt,tram_stop -o osm_stations.osm.pbf
     osmium export osm_stations.osm.pbf -f geojsonseq -x print_record_separator=false -o osm_stations.geojsonl
     を tmp/.cache/same-name-far-stations/ に置く。
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 projects/_ideas/same-name-far-stations/trial/02_readings_provinces.py
出力: research/provinces.csv (旧国名の付く駅)。読みが違う組は画面に出す。
読みは OSM の name:ja-Hira を先に、無ければ name:en のローマ字を使う。読みの数は約の値として扱う。
"""
from pathlib import Path
import json, re, unicodedata
import geopandas as gpd, numpy as np, pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/same-name-far-stations"
HERE = Path(__file__).resolve().parents[1]

PROV = ("山城 大和 河内 和泉 摂津 伊賀 伊勢 志摩 尾張 三河 遠江 駿河 伊豆 甲斐 相模 武蔵 安房 上総 下総 常陸 近江 美濃 飛騨 信濃 上野 下野 "
        "陸奥 陸中 陸前 磐城 岩代 出羽 羽前 羽後 若狭 越前 加賀 能登 越中 越後 佐渡 丹波 丹後 但馬 因幡 伯耆 出雲 石見 隠岐 播磨 美作 備前 備中 備後 "
        "安芸 周防 長門 紀伊 淡路 讃岐 伊予 阿波 土佐 筑前 筑後 豊前 豊後 肥前 肥後 日向 大隅 薩摩 壱岐 対馬 "
        "渡島 後志 胆振 石狩 天塩 北見 日高 釧路 十勝 根室 千島").split()
SHORT = "遠州 上州 信州 甲州 紀州 播州 野州 武州 雲州 泉州".split()
# 頭の字は国の名と同じでも、国の名を付けて区別した駅ではないもの (地名、施設、市の名、国の名だけ)
NOT = set("""紀伊 摂津 大和 河内 山城 石見 播磨 磐城 岩代 但馬 安芸 伊賀 淡路 日向 上野 釧路 北見 根室 伊予市 伊勢市 出雲市 長門市 美濃市 日向市 摂津市 播磨町 上野市
伊勢佐木長者町 伊勢田 伊勢原 伊勢崎 武蔵野台 武蔵塚 三河内 三河島 信濃町 阿波座 大和田 越中島 上野芝 上野部 上野毛 上野広小路 上野御徒町 上野原 上野尻 上野目 上野幌 上野間
日向和田 出雲崎 出雲大社前 出雲科学館パークタウン前 長門峡 伊豆急下田 伊豆高原 安芸津 肥後橋 近江神宮前 和泉多摩川 和泉中央 遠州病院 相模原 相模湖 伊賀屋 能登部 能登川 下野宮 下野代
丹波橋 丹波口 天塩川温泉 淡路町 釧路湿原 加賀温泉 甲州街道""".split())


def roma(p):
    k = p.get("name:ja-Hira")
    e = p.get("name:en") or p.get("name:ja_rm") or p.get("name:ja-Latn") or ""
    e = "".join(c for c in unicodedata.normalize("NFKD", e) if not unicodedata.combining(c)).lower()
    e = re.sub(r"\b(station|sta\.?|eki)\b|\(.*?\)|[^a-z]", "", e)
    return k, e


if __name__ == "__main__":
    st = pd.read_parquet(C / "stations.parquet")
    st = st.drop(columns=[c for c in ("geometry",) if c in st])
    o = []
    for l in open(C / "osm_stations.geojsonl"):
        f = json.loads(l); p = f["properties"]
        if f["geometry"]["type"] != "Point" or not p.get("name"): continue
        o.append((p["name"].replace("ヶ", "ケ").strip(), *f["geometry"]["coordinates"], *roma(p)))
    o = pd.DataFrame(o, columns=["name", "lon", "lat", "kana", "en"])
    kana, en = [], []
    by = {k: g for k, g in o.groupby(o.name.str.replace(r"駅$|\(.*\)|（.*）", "", regex=True))}
    for r in st.itertuples():
        g = by.get(re.sub("（.*）", "", r.name)); a = b = None
        if g is not None:
            d = np.hypot((g.lon - r.lon) * 91, (g.lat - r.lat) * 111); g = g[d < 1.5]
            a = next((x for x in g.kana if x), None); b = next((x for x in g.en if x), None)
        kana.append(a); en.append(b)
    st["kana"], st["en"] = kana, en
    n = st.name.value_counts(); dup = st[st.name.isin(n[n > 1].index)]
    print("同じ名前の駅", len(dup), "読みの手がかりなし", list(dup[dup.kana.isna() & dup.en.isna()].name))
    norm = lambda e: re.sub("ou", "o", re.sub("oo", "o", re.sub("uu", "u", re.sub("m(?=[bmp])", "n", e)))) if e else None
    diff = []
    for k, g in dup.groupby("name"):
        v = {norm(x) for x in g.en if x}
        if len(v) > 1: diff.append((k, " / ".join(f"{a or b}({c}{d})" for a, b, c, d in zip(g.kana, g.en, g.pref, g.muni))))
    print("ローマ字が違う組", len(diff))
    for d in diff: print(" ", *d)
    st.to_parquet(C / "stations_read.parquet")

    pr = []
    for r in st.itertuples():
        p = next((p for p in PROV + SHORT if r.name.startswith(p)), None)
        if p and r.name not in NOT: pr.append((p, r.name, r.name[len(p):], r.pref, r.muni, r.ops, r.lines, p in SHORT))
    pr = pd.DataFrame(pr, columns="国 駅名 国を外した名 都道府県 市区町村 会社 路線 略した国名".split())
    full = pr[~pr.略した国名]
    print("旧国名の付く駅", len(full), "国の数", full.国.nunique(), "略した国名", len(pr) - len(full))
    print(full.国.value_counts().to_dict())
    have = set(st.name)
    pr["外した名の駅が今ある"] = pr.国を外した名.isin(have)
    f = pr[~pr.略した国名]
    print("国を外した名の駅が、今も別にある", f.外した名の駅が今ある.sum(), "ない", (~f.外した名の駅が今ある).sum())
    lone = f[~f.外した名の駅が今ある]
    b = lone.国を外した名.value_counts()
    print("国違いで同じ名を持つ (国を外すと重なる) ", f.国を外した名.value_counts().head(20).to_dict())
    print("単独 (外しても、今は誰とも重ならない)", (f.国を外した名.map(f.国を外した名.value_counts()).eq(1) & ~f.外した名の駅が今ある).sum())
    pr.sort_values(["略した国名", "国", "駅名"]).to_csv(HERE / "research/provinces.csv", index=False)
    # もし旧国名が無かったら
    s2 = st.copy(); m = dict(zip(f.駅名, f.国を外した名)); s2["name"] = s2.name.replace(m)
    v = s2.name.value_counts(); print("旧国名を外したら 同じ名前の組", (v > 1).sum(), "駅", v[v > 1].sum(), v.head(12).to_dict())
    JR = r"旅客鉄道"
    jr = st[st.ops.str.contains(JR)]; vj = jr.name.value_counts()
    print("JR どうしで同じ名前", (vj > 1).sum(), "駅", vj[vj > 1].sum(), vj[vj > 1].to_dict())
    j2 = jr.assign(name=jr.name.replace(m)); w = j2.name.value_counts(); print("JR で旧国名を外したら", (w > 1).sum())
