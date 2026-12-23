"""新幹線の駅のある街の人口の伸びを、駅の無い似た街と比べる。決まりは 00_design.md。

再現の手順 (リポジトリの根で実行する)
1. https://uub.jp/ncs/data/ncs_k2020.js (都道府県市区町村「国勢調査人口」、2020 年の区域に組み替えた 1920〜2025 年の人口) を
   tmp/.cache/shinkansen-towns-growth/web/ に置く。元は国勢調査の報告書。公的な値との照合は 02_check_population.py。
2. 街の境 tmp/.cache/lost-rail-cities/muni.parquet (jp-admin-2026-09) と、駅の位置と開業の年
   projects/_ideas/shinkansen-station-offset/research/distances.csv (国土数値情報 N02-25) を読むだけに使う。
3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     uv run --no-project --managed-python --with geopandas --with pyarrow --with scipy python projects/_ideas/shinkansen-towns-growth/trial/01_compare.py
出力: research/towns.csv (駅の街ごとの結果)、research/matches.csv (比べた相手)、標準出力に集計
"""
import json
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import stats

P = Path("projects/_ideas/shinkansen-towns-growth")
C = Path("tmp/.cache/shinkansen-towns-growth")
YEARS = [2025, 2020, 2015, 2010, 2005, 2000, 1995, 1990, 1985, 1980, 1975, 1970, 1965, 1960, 1955, 1950]
REGION = {}
for name, codes in {"北海道": [1], "東北": range(2, 8), "関東": range(8, 15), "甲信越と北陸": range(15, 21),
                    "東海": range(21, 25), "近畿": range(25, 31), "中国": range(31, 36), "四国": range(36, 40),
                    "九州": range(40, 47), "沖縄": [47]}.items():
    for c in codes:
        REGION[f"{c:02d}"] = name
# 在来線を走る山形新幹線と秋田新幹線の駅だけがある街、新幹線の線路を使う在来線 (博多南線) の駅がある街。比べる相手から外す
MINI = ["米沢市", "高畠町", "南陽市", "上山市", "山形市", "天童市", "東根市", "村山市", "大石田町", "新庄市",
        "雫石町", "仙北市", "大仙市", "秋田市", "春日市"]
HALF = ["燕市", "白河市"]  # 駅の名前か敷地にかかるが、ホームの中点は隣の市町村に入る。どちらの側にも入れない
INFILL = ["三島", "新富士", "掛川", "三河安城", "新尾道", "東広島", "厚狭", "くりこま高原", "水沢江刺", "新花巻", "本庄早稲田", "品川"]
# 駅のある県庁の市 (2016 年までの開業)
CAPITAL = ["青森市", "盛岡市", "仙台市", "福島市", "宇都宮市", "さいたま市", "新潟市", "富山市", "金沢市", "長野市", "静岡市", "岡山市",
           "広島市", "山口市", "福岡市", "熊本市", "鹿児島市"]
# 2011 年の津波と原発事故で人が大きく動いた市町村。決まりには無かった追加の確かめで、似た街から外す
QUAKE = ["宮古市", "大船渡市", "陸前高田市", "釜石市", "大槌町", "山田町", "石巻市", "気仙沼市", "名取市", "多賀城市", "岩沼市", "東松島市",
         "亘理町", "山元町", "女川町", "南三陸町", "南相馬市", "相馬市", "いわき市", "田村市", "広野町", "楢葉町", "富岡町", "川内村", "大熊町",
         "双葉町", "浪江町", "葛尾村", "新地町", "飯舘村"]
LINE = {}
for line, names in {
    "東海道": "東京 品川 新横浜 小田原 熱海 三島 新富士 静岡 掛川 浜松 豊橋 三河安城 名古屋 岐阜羽島 米原 京都 新大阪",
    "山陽": "新神戸 西明石 姫路 相生 岡山 新倉敷 福山 新尾道 三原 東広島 広島 新岩国 徳山 新山口 厚狭 新下関 小倉 博多",
    "東北": "上野 大宮 小山 宇都宮 那須塩原 新白河 郡山 福島 白石蔵王 仙台 古川 くりこま高原 一ノ関 水沢江刺 北上 新花巻 盛岡 いわて沼宮内 二戸 八戸 七戸十和田 新青森",
    "上越": "熊谷 本庄早稲田 高崎 上毛高原 越後湯沢 浦佐 長岡 燕三条 新潟",
    "北海道": "奥津軽いまべつ 木古内 新函館北斗", "西九州": "武雄温泉 嬉野温泉 新大村 諫早 長崎",
    "九州": "新鳥栖 久留米 筑後船小屋 新大牟田 新玉名 熊本 新八代 新水俣 出水 川内 鹿児島中央"}.items():
    LINE.update(dict.fromkeys(names.split(), line))


def load_population():
    d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (C / "web/ncs_k2020.js").read_text(), re.S)[1])
    years = d["years"]
    # 列: 番号、種類、内訳、県、郡、名前、印、年ごとの人口
    rows = [[r[0], r[1], r[2], r[5]] + r[7:7 + len(years)] for r in d["rows"]]
    a = pd.DataFrame(rows, columns=["code", "kind", "sub", "name"] + years)
    return a


def towns(a):
    """市町村の表。政令指定都市は市で 1 つ、東京 23 区は 1 つ"""
    u = a[~a.kind.isin(["a", "b"]) & (a["sub"] != "8")]
    ku = u.code.between("13101", "13123")
    t = u[ku].iloc[0].copy()
    t["code"], t["name"] = "13100", "東京 23 区"
    t[YEARS] = u.loc[ku, YEARS].sum()
    return pd.concat([u[~ku], t.to_frame().T], ignore_index=True)


_cache = {}


def growth(p, y0, y1):
    if (id(p), y0, y1) not in _cache:
        _cache[id(p), y0, y1] = (p[y1] / p[y0] - 1) * 100
    return _cache[id(p), y0, y1]


def similar(p, meta, code, y0, k=5, lo=2 / 3, hi=1.5, scope="region", pre=False, banned=()):
    """駅の無い似た街を、前の人口が近い順に k 個"""
    base = p.at[code, y0]
    pool = meta.index[(~meta.has) & (meta.region != "沖縄")].difference([*banned, code])
    ratio = p.loc[pool, y0] / base
    pool = ratio.index[(ratio >= lo) & (ratio <= hi)]
    dist = np.log(p.loc[pool, y0] / base).abs()
    if pre:
        g = growth(p, y0 - 10, y0)
        gap = (g[pool] - g[code]).abs()
        pool = gap.index[gap <= 10]
        dist = dist[pool] / np.log(1.5) + gap[pool] / 10
    near = [c for c in pool if meta.at[c, scope] == meta.at[code, scope]]
    wide = False
    if len(near) < 3:
        if scope == "pref":
            return [], False
        near, wide = list(pool), True
    if len(near) < 3:
        return [], wide
    return list(dist[near].sort_values(kind="stable").index[:k]), wide


def gaps(p, meta, codes, span, **kw):
    """駅の街ごとの (伸び - 似た街の中央値)。span は (前からの始まり, 終わり)。終わりが 'now' なら 2025 年"""
    out = {}
    for c in codes:
        y0 = int(meta.at[c, "y0"])
        a, b = y0 + span[0], 2025 if span[1] == "now" else y0 + span[1]
        if b > 2025 or a not in p.columns or b not in p.columns:
            continue
        m, _ = similar(p, meta, c, y0, **kw)
        if m:
            g = growth(p, a, b)
            out[c] = g[c] - g[m].median()
    return pd.Series(out, dtype=float)


def line_text(s):
    n, w = len(s), int((s > 0).sum())
    if not n:
        return "0 街"
    return f"{w}/{n} = {w / n:.0%}、差の中央値 {s.median():+.1f} ポイント、二項検定 p {stats.binomtest(w, n).pvalue:.3f}"


def prepare():
    a = towns(load_population())
    p = a.set_index("code")[YEARS].astype(float)
    g = gpd.read_parquet("tmp/.cache/lost-rail-cities/muni.parquet")
    g["c5"] = g.code5.astype(str)
    st = pd.read_csv("projects/_ideas/shinkansen-station-offset/research/distances.csv")[["station", "opened", "x", "y"]]
    sj = gpd.sjoin(gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st.x, st.y), crs=4326), g[["c5", "name", "pref", "geometry"]], predicate="within")
    assert len(sj) == len(st), set(st.station) - set(sj.station)
    sj.loc[sj.c5.between("13101", "13123"), "c5"] = "13100"
    meta = pd.DataFrame({"name": a.set_index("code")["name"]})
    meta["pref"] = meta.index.str[:2]
    meta["region"] = meta.pref.map(REGION)
    pt = g.set_index("c5")[["rep_lon", "rep_lat"]].astype(float)
    pt.loc["13100"] = [139.768, 35.681]
    meta = meta.join(pt)
    first = sj.sort_values(["opened", "station"]).groupby("c5").first()
    meta["station"], meta["opened"] = first.station, first.opened
    meta["line"] = meta.station.map(LINE).fillna("北陸").where(meta.station.notna())
    # 1990 年 3 月のように、国勢調査の年でも 10 月 1 日より前に開いた駅は 5 年前へ。2010 年 12 月の開業だけは 2010 年
    y0 = (meta.opened - 1) // 5 * 5
    meta["y0"] = y0.where(meta.opened != 2010, 2010)
    meta["has"] = meta.station.notna() | meta["name"].isin(MINI + HALF)
    missing = set(MINI + HALF) - set(meta["name"])
    assert not missing, missing
    for city, (x, y) in {"tokyo": (139.768, 35.681), "osaka": (135.495, 34.702), "nagoya": (136.882, 35.171)}.items():
        dx = np.radians(meta.rep_lon - x) * np.cos(np.radians(35))
        meta[f"km_{city}"] = 6371 * np.hypot(dx, np.radians(meta.rep_lat - y))
    return p, meta


def main():
    p, meta = prepare()
    st = meta.index[meta.station.notna()]
    print("駅のある街", len(st), "うち 2016 年まで", int((meta.loc[st, "opened"] <= 2016).sum()))
    rows, pairs = [], []
    for c in st:
        y0 = int(meta.at[c, "y0"])
        m, wide = similar(p, meta, c, y0) if c != "13100" else ([], False)
        r = {"code": c, "name": meta.at[c, "name"], "station": meta.at[c, "station"], "opened": int(meta.at[c, "opened"]),
             "line": meta.at[c, "line"], "y0": y0, "pop0": p.at[c, y0], "pop2025": p.at[c, 2025], "wide": wide,
             "similar": "|".join(meta.loc[m, "name"])}
        for tag, (s, e) in {"now": (0, "now"), "p10": (0, 10), "p20": (0, 20), "pre10": (-10, 0)}.items():
            a, b = y0 + s, 2025 if e == "now" else y0 + e
            if b <= 2025:
                g = growth(p, a, b)
                r[f"g_{tag}"] = g[c]
                if m:
                    r[f"s_{tag}"] = g[m].median()
                    r[f"d_{tag}"] = g[c] - g[m].median()
        rows.append(r)
        pairs += [{"code": c, "name": r["name"], "y0": y0, "similar_code": x, "similar": meta.at[x, "name"], "pop0": p.at[x, y0],
                   "pop2025": p.at[x, 2025]} for x in m]
    t = pd.DataFrame(rows)
    t.round(2).to_csv(P / "research/towns.csv", index=False)
    pd.DataFrame(pairs).to_csv(P / "research/matches.csv", index=False)
    print("比べる相手が無い", t[t.similar == ""]["name"].tolist(), "全国から選んだ", t[t.wide]["name"].tolist())
    main_t = t[(t.opened <= 2016) & (t.similar != "")]
    codes = main_t.code.tolist()
    print("\n開業の前から 2025 年まで人口が増えた駅の街", int((t[t.opened <= 2016].g_now > 0).sum()), "/", int((t.opened <= 2016).sum()))
    print("題の答え: 似た街より伸びた", line_text(main_t.set_index("code").d_now))
    print("10 年後", line_text(main_t.d_p10.dropna()), "\n20 年後", line_text(main_t.d_p20.dropna()), "\n開業の前の 10 年", line_text(main_t.d_pre10.dropna()))
    capital = [c for c in codes if meta.at[c, "name"] in CAPITAL]
    small = [c for c in codes if c not in capital and p.at[c, int(meta.at[c, "y0"])] < 300000]
    print("外した県庁の市", meta.loc[capital, "name"].tolist())
    print("1 大きな街を外す", line_text(gaps(p, meta, small, (0, "now"))))
    for km in (50, 70, 100):
        near = meta.index[(meta.km_tokyo <= km) | (meta.km_osaka <= km)]
        far = [c for c in codes if c not in near]
        print(f"2 東京と大阪から {km} km 以内を外す", line_text(gaps(p, meta, far, (0, "now"), banned=near)))
    near = meta.index[(meta.km_tokyo <= 70) | (meta.km_osaka <= 70)]
    print("1 と 2 の両方", line_text(gaps(p, meta, [c for c in small if c not in near], (0, "now"), banned=near)))
    q = meta.index[meta["name"].isin(QUAKE)]
    print("追加 津波と原発事故の市町村を似た街から外す", line_text(gaps(p, meta, codes, (0, "now"), banned=q)))
    own = [c for c in codes if not t.set_index("code").wide[c]]
    print("追加 同じ地方に似た街がある街だけ", line_text(main_t.set_index("code").d_now[own]))
    for tag, span in {"いま": (0, "now"), "10 年": (0, 10), "20 年": (0, 20), "前の 10 年": (-10, 0)}.items():
        print("4 前の伸びもそろえる", tag, line_text(gaps(p, meta, codes, span, pre=True)))
    for name, kw in {"3 つ": {"k": 3}, "10": {"k": 10}, "幅を狭く": {"lo": .8, "hi": 1.25}, "同じ県だけ": {"scope": "pref"}}.items():
        print("5 似た街", name, line_text(gaps(p, meta, codes, (0, "now"), **kw)))
    rng = np.random.default_rng(20261224)
    shares, meds = [], []
    for _ in range(300):
        q, fake = meta.copy(), []
        for c in codes:
            y0 = int(meta.at[c, "y0"])
            ok, _ = similar(p, meta, c, y0, k=10)
            f = rng.choice(ok)
            q.loc[f, ["has", "y0"]] = [True, y0]
            fake.append(f)
        s = gaps(p, q, list(dict.fromkeys(fake)), (0, "now"))
        shares.append((s > 0).mean()), meds.append(s.median())
    print("6 にせの駅 300 回: 割合の平均", f"{np.mean(shares):.1%}", "95% の幅", np.round(np.percentile(shares, [2.5, 97.5]), 3), "差の中央値の幅", np.round(np.percentile(meds, [2.5, 97.5]), 1))
    print("\n7 路線ごと")
    for line, d in t[t.similar != ""].groupby("line", sort=False):
        print(line, "いま", line_text(d.d_now), "| 10 年", line_text(d.d_p10.dropna()), "| 前", line_text(d.d_pre10.dropna()), "| 街の伸びの中央値", round(d.g_now.median(), 1))
    inf = main_t[main_t.station.isin(INFILL)]
    print("途中からの駅", line_text(inf.d_now), "| 10 年", line_text(inf.d_p10.dropna()), "| 20 年", line_text(inf.d_p20.dropna()), "| 前", line_text(inf.d_pre10.dropna()))
    print("途中からの駅 前の伸びもそろえる", line_text(gaps(p, meta, inf.code.tolist(), (0, "now"), pre=True)))
    print(inf[["name", "station", "opened", "pop0", "pop2025", "g_now", "s_now", "d_now", "d_pre10", "similar"]].round(1).to_string())
    pd.set_option("display.width", 250)
    s = t.sort_values("d_now", ascending=False)[["name", "station", "opened", "line", "y0", "pop0", "pop2025", "g_now", "s_now", "d_now", "d_p10", "d_p20", "d_pre10"]]
    print(s.round(1).to_string())


if __name__ == "__main__":
    main()
