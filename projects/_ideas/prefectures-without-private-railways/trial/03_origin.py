"""いまの JR の在来線のうち、もとは民間の会社が造った線は何割か。

再現の手順: 01_now.py と同じ N02-25 と cut.parquet (01_now.py が作る) を使う。リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/prefectures-without-private-railways/trial/03_origin.py
方法: 国が買った会社の線を、いまの駅の名前の組で書き、JR の在来線の網の上で最も短い道をたどって印を付ける。
会社ごとの区間は、一般の知識として知られる開業の区間を手で書いた (二次の知識)。主な数字は findings.md の一次資料と突き合わせる。
官営の幌内鉄道が造って北海道炭礦鉄道に渡った 小樽、札幌、岩見沢の間は、民間が造った線に入れない。
造ったあとに道筋を付け替えた所 (丹那のような新しい線) も、駅の組が同じなら民間の線に数える。複線の片側だけの差は見ない。
"""
from collections import defaultdict
from pathlib import Path

import geopandas as gpd
import networkx as nx
import pandas as pd

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/prefectures-without-private-railways"
OUT = ROOT / "projects/_ideas/prefectures-without-private-railways/research"
N02 = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
# 会社 | 国が買った年 | 駅の列 (いまの JR の線に残る所だけ)
ROUTES = """北海道炭礦鉄道|1906|岩見沢-砂川-滝川;岩見沢-追分-苫小牧-東室蘭-室蘭;追分-新夕張
北海道鉄道 (初代)|1907|函館-長万部-倶知安-小樽
日本鉄道|1906|日暮里-赤羽-大宮-小山-宇都宮-白河-福島-岩沼-仙台-一ノ関-盛岡;赤羽-池袋-新宿-品川;大宮-熊谷-高崎-前橋-桐生-小山;小山-友部-水戸;日暮里-我孫子-友部-水戸-いわき-広野-富岡-大野-双葉-浪江-原ノ町-岩沼;池袋-田端;宇都宮-日光;八戸-陸奥湊;日暮里-上野
岩越鉄道|1906|郡山-会津若松-喜多方
甲武鉄道|1906|御茶ノ水-飯田橋-新宿-立川-八王子
総武鉄道|1907|両国-千葉-佐倉-成東-銚子
房総鉄道|1907|千葉-大網-大原;大網-東金
関西鉄道|1907|名古屋-四日市-亀山-柘植-加茂-木津-奈良-王寺-天王寺-JR難波;柘植-草津;亀山-津;京橋-木津;天王寺-京橋-大阪;奈良-桜井-高田;王寺-高田-五条-和歌山;京都-木津
京都鉄道|1907|京都-園部
阪鶴鉄道|1907|尼崎-宝塚-篠山口-福知山
西成鉄道|1906|大阪-西九条-桜島
山陽鉄道|1906|神戸-姫路-岡山-広島-三原-岩国-柳井-徳山-下関;兵庫-和田岬;姫路-和田山;厚狭-美祢;高松-多度津-琴平
徳島鉄道|1907|徳島-川田
七尾鉄道|1907|津幡-七尾
北越鉄道|1907|柏崎-長岡-新津-新潟;直江津-柏崎
参宮鉄道|1907|津-多気-伊勢市
九州鉄道|1907|門司港-小倉-折尾-博多-鳥栖-久留米-熊本-宇土-八代;鳥栖-佐賀-江北-武雄温泉-早岐-大村-諫早-長与-長崎;早岐-佐世保;小倉-行橋-柳ケ浦;若松-折尾-直方-新飯塚-桂川;久保田-西唐津;宇土-三角
横浜鉄道|1917|東神奈川-八王子
仙北軽便鉄道|1919|小牛田-石巻
中越鉄道|1920|高岡-城端;高岡-氷見
成田鉄道 (初代)|1920|佐倉-成田-佐原;成田-我孫子
美祢軽便鉄道|1920|美祢-重安
長州鉄道|1925|幡生-小串
越後鉄道|1927|柏崎-吉田-白山;弥彦-吉田-東三条
陸奥鉄道|1927|川部-五所川原
水戸鉄道|1927|水戸-上菅谷-常陸太田;上菅谷-常陸大宮
苫小牧軽便鉄道、日高拓殖鉄道|1927|苫小牧-鵡川
両備鉄道|1933|福山-府中
新宮鉄道|1934|新宮-紀伊勝浦
簸上鉄道|1934|宍道-木次
秋田鉄道|1934|大館-十和田南-鹿角花輪
阿南鉄道|1936|中田-羽ノ浦
阿波国共同汽船|1917|徳島-中田
岩手軽便鉄道|1936|花巻-遠野-足ケ瀬
芸備鉄道|1937|広島-三次-備後庄原
信濃鉄道|1937|松本-信濃大町
北九州鉄道|1937|唐津-姪浜;山本-伊万里
富士身延鉄道|1941|富士-甲府
北海道鉄道 (2 代)|1943|沼ノ端-南千歳-苗穂
宇部鉄道、宇部電気鉄道|1943|新山口-居能-宇部;居能-雀田-長門本山;雀田-小野田
小野田鉄道|1943|小野田-雀田
小倉鉄道|1943|城野-添田
産業セメント鉄道|1943|田川後藤寺-新飯塚
鶴見臨港鉄道|1943|鶴見-浅野-扇町;浅野-海芝浦;武蔵白石-大川
豊川鉄道、鳳来寺鉄道、三信鉄道、伊那電気鉄道|1943|豊橋-本長篠-天竜峡-辰野
播丹鉄道|1943|加古川-谷川
青梅電気鉄道|1944|立川-御嶽
五日市鉄道|1944|拝島-武蔵五日市
南武鉄道|1944|川崎-立川;尻手-浜川崎
奥多摩電気鉄道|1944|御嶽-奥多摩
宮城電気鉄道|1944|あおば通-石巻
博多湾鉄道汽船|1944|西戸崎-香椎-宇美
中国鉄道|1944|岡山-津山;岡山-備中高松-総社
飯山鉄道|1944|豊野-十日町
阪和電気鉄道|1944|天王寺-和歌山;鳳-東羽衣
相模鉄道|1944|茅ケ崎-橋本


def key(c):
    return (round(c[0], 5), round(c[1], 5))


def main():
    s = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
    s = s[s.N02_002 == "2"].reset_index(drop=True)
    t = gpd.read_file(N02 / "N02-25_Station.geojson")
    t = t[t.N02_002 == "2"]
    geod = s.crs.get_geod()
    G = nx.Graph()
    for i, g in enumerate(s.geometry):
        c = list(g.coords)
        km = geod.geometry_length(g) / 1000
        a, b = key(c[0]), key(c[-1])
        if a != b and (not G.has_edge(a, b) or G[a][b]["km"] > km):
            G.add_edge(a, b, km=km, i=i)
    st = defaultdict(list)
    for r in t.itertuples():
        c = list(r.geometry.coords)
        st[r.N02_005.replace("ヶ", "ケ")].append((key(c[0]), key(c[-1]), r.N02_005g))
        a, b = key(c[0]), key(c[-1])
        if not G.has_edge(a, b):
            G.add_edge(a, b, km=geod.geometry_length(r.geometry) / 1000, i=-1)
    # 同じ駅の、違う線のホームを短い渡りでつなぐ
    grp = defaultdict(list)
    for v in st.values():
        for a, b, g in v:
            grp[g] += [a, b]
    for v in grp.values():
        for x in v[1:]:
            if not G.has_edge(v[0], x):
                G.add_edge(v[0], x, km=0.5, i=-1)
    # 線の端のわずかな切れ目 (約 100 m まで) もつなぐ
    from scipy.spatial import cKDTree
    nd = list(G.nodes)
    for a, b in cKDTree([(x * 0.82, y) for x, y in nd]).query_pairs(0.0009):
        if not G.has_edge(nd[a], nd[b]):
            G.add_edge(nd[a], nd[b], km=0.3, i=-1)
    owner, log = {}, []
    for line in ROUTES.splitlines():
        co, yr, rt = line.split("|")
        tot = 0
        for seq in filter(None, rt.split(";")):
            names = seq.split("-")
            for u, v in zip(names, names[1:]):
                if u not in st or v not in st:
                    print("駅が無い", co, u, v); continue
                best = None
                for a in {x[0] for x in st[u]}:
                    if a not in G: continue
                    d, p = nx.single_source_dijkstra(G, a, weight="km")
                    for b in {x[0] for x in st[v]}:
                        if b in d and (best is None or d[b] < best[0]):
                            best = (d[b], p[b])
                if best is None:
                    print("つながらない", co, u, v); continue
                a0, b0 = best[1][0], best[1][-1]
                straight = geod.inv(*a0, *b0)[2] / 1000
                if best[0] > 2.2 * straight + 5:
                    print("遠回りに見える", co, u, v, round(best[0], 1), "直線", round(straight, 1)); continue
                k = 0
                for a, b in zip(best[1], best[1][1:]):
                    e = G[a][b]
                    if e["i"] >= 0:
                        k += e["km"]
                        owner.setdefault(e["i"], (co, int(yr)))
                tot += k
                log.append((co, yr, u, v, round(k, 1)))
        if tot: print(f"{co} {yr} {tot:.0f} km")
    pd.DataFrame(log, columns=["company", "year", "from", "to", "km"]).to_csv(OUT / "origin-routes.csv", index=False)
    s["km"] = [geod.geometry_length(g) / 1000 for g in s.geometry]
    # 並んだ同じ区間 (上下線など) は、近い線にも印を付ける
    s["co"] = [owner.get(i, ("", 0))[0] for i in s.index]
    s["yr"] = [owner.get(i, ("", 0))[1] for i in s.index]
    m = s.to_crs(3857)
    for ln, d in m.groupby("N02_003"):
        a, b = d[d.yr > 0], d[d.yr == 0]
        if len(a) and len(b):
            mid = gpd.GeoDataFrame(geometry=b.geometry.interpolate(0.5, normalized=True), crs=3857)
            j = gpd.sjoin_nearest(mid, a[["co", "yr", "geometry"]], max_distance=125)
            j = j[~j.index.duplicated()]
            s.loc[j.index, ["co", "yr"]] = j[["co", "yr"]]
    s.to_parquet(CACHE / "origin.parquet")
    g = nx.Graph()
    print("JR 在来線", round(s.km.sum()), "km / もと民間", round(s[s.yr > 0].km.sum()), f"= {100*s[s.yr>0].km.sum()/s.km.sum():.1f} %",
          "/ 1906〜07 年", round(s[(s.yr > 0) & (s.yr < 1908)].km.sum()), "/ 1917〜41 年", round(s[(s.yr > 1908) & (s.yr < 1942)].km.sum()), "/ 1943〜44 年", round(s[s.yr > 1942].km.sum()))
    l = s.groupby("N02_003").apply(lambda d: pd.Series(dict(km=d.km.sum(), priv=d[d.yr > 0].km.sum()))).reset_index()
    l["share"] = 100 * l.priv / l.km
    l = l.sort_values("km", ascending=False).round(1)
    l.to_csv(OUT / "origin-lines.csv", index=False)
    print(l.head(45).to_string(index=False))
    big = l[l.km >= 100]
    print("100 km 以上の線", len(big), "半分以上がもと民間", (big.share >= 50).sum(), "1 割以上", (big.share >= 10).sum())


if __name__ == "__main__":
    main()
