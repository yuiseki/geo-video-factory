"""JR の在来線 (もとの国鉄) が、何年にどこまで電化したかを地図にするための区間の表を作る。

再現の手順: ウィキペディア日本語版の JR の線 71 本の本文 (MediaWiki の API、2026-12-24 取得、CC BY-SA) を $C/wp/<線名>.txt に置き、01 のあとに
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
やり方: 主な区間の年は、各線の年表を読んで MAN の表に手で写した。残りは年表の行から「A駅 - B駅間が電化」を機械で拾う。
  N02 の同じ線の上で A から B への最短の道に年を付ける。手の表を優先する。いま電化している区間だけを数える。
  二次資料なので、合計を運輸白書の電化キロ (1968、1969、1970、1984 年度末) と突き合わせる。
出力: $C/spread.parquet、research/electrified-by-year.csv
"""
import re
from pathlib import Path
import geopandas as gpd, networkx as nx, numpy as np, pandas as pd, shapely
C = Path("tmp/.cache/towns-without-electric-trains"); R = Path(__file__).resolve().parents[1] / "research"
s = gpd.read_parquet(C / "sections.parquet"); t = gpd.read_parquet(C / "stations.parquet")
s = s[s.op.str.contains("旅客鉄道") & (s.biz == "2")].reset_index(drop=True); t = t[t.op.str.contains("旅客鉄道") & (t.biz == "2")]
# 新幹線の開業で別の会社に移った元の本線も入れる
EX = {"信越本線": ["しなの鉄道線", "北しなの線", "妙高はねうまライン"], "北陸本線": ["IRいしかわ鉄道線", "あいの風とやま鉄道線", "日本海ひすいライン", "ハピラインふくい線"],
      "東北本線": ["いわて銀河鉄道線", "青い森鉄道線"], "鹿児島本線": ["肥薩おれんじ鉄道線"], "江差線": ["道南いさりび鉄道線"]}
a = gpd.read_parquet(C / "sections.parquet"); b = gpd.read_parquet(C / "stations.parquet")
names = sorted({x for v in EX.values() for x in v}); print("N02 にある移管線", sorted(set(a.line) & set(names)), "無い", sorted(set(names) - set(a.line)))
s = pd.concat([s, a[a.line.isin(names) & (a.biz != "2")]], ignore_index=True); t = pd.concat([t, b[b.line.isin(names)]], ignore_index=True)
s["year"] = np.nan
key = lambda p: (round(p[0], 4), round(p[1], 4))
def clean(x):
    x = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", x, flags=re.S); x = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", x)
    x = re.sub(r"\{\{(?:駅|stn|駅link)[^|}]*\|([^|}]*)[^}]*\}\}", r"\1", x); return re.sub(r"'''?|&nbsp;", "", x)
SEP = r"\s*(?:-|－|–|―|〜|～|から)\s*"; ST = r"([^\s\-－–―〜～、。:：（）()・「」*]+?)(?:駅|信号場)?(?:（[^）]*）|\([^)]*\))?"
miss = []; got = []
G = {}
def graph(lines):
    k = tuple(lines)
    if k not in G:
        g = nx.Graph()
        for i, (l, geom, km) in enumerate(zip(s.line, s.geometry, s.km)):
            if l in lines:
                c = list(geom.coords); u, v = key(c[0]), key(c[-1])
                if not g.has_edge(u, v) or g[u][v]["w"] > km: g.add_edge(u, v, w=km, i=i)
        d = {}
        for n, l, geom in zip(t["name"], t.line, t.geometry):
            if l in lines:
                for p in geom.coords:
                    if key(p) in g: d.setdefault(n, []).append(key(p))
        G[k] = (g, d)
    return G[k]
for f in sorted((C / "wp").glob("*.txt")):
    n = f.stem; base = re.sub(r"本線$|線$", "", n); own = [x for x in set(s.line) if re.sub(r"本線$|線$", "", x) == base] + EX.get(n, [])
    # 線の名前が変わった区間のために、JR の全部の線の網も控えに使う
    g0, d0 = graph(own); year = None
    for l in clean(f.read_text()).splitlines():
        if not l.startswith("*"): continue
        m = re.match(r"\*+\s*(1[89]\d\d|20\d\d)年", l)
        if m: year = int(m[1])
        if "電化" not in l or year is None or re.search("非電化|計画|認可|着工|工事に着手|起工", l): continue
        for q in re.finditer(ST + SEP + ST + r"(?:間|\s*\()", l):
            rest = l[q.end():]
            h = re.search("電化", rest)
            if not h or re.search("開業|複線化|延伸|廃止|改称", rest[:h.start()]) and not re.search("[・、]", rest[:h.start()]): continue
            u, v = (re.sub(r"^.*(?:が|は|の|に|、|の貨物支線)", "", z) if z not in d0 else z for z in q.groups())
            if u in d0 and v in d0:
                best = None
                for x in d0[u]:
                    for y in d0[v]:
                        try: w = nx.dijkstra_path_length(g0, x, y, "w")
                        except nx.NetworkXNoPath: continue
                        if best is None or w < best[0]: best = (w, x, y)
                if best:
                    p = nx.dijkstra_path(g0, best[1], best[2], "w")
                    for x, y in zip(p, p[1:]):
                        i = g0[x][y]["i"]; s.loc[i, "year"] = np.nanmin([s.year[i], year])
                    got.append((n, year, u, v, round(best[0], 1))); continue
            miss.append((n, year, u, v))
# 年表の文から拾えない区間。旧駅名、開業した時から電化、線名の変更など。年は各線の年表の値を、いまの駅名に置き換えたもの
MAN = """山陽線 1942 下関 門司|山陽線 1960 厚狭 下関|山陽線 1961 新山口 厚狭|山陽線 1964 横川 広島|山陽線 1961 倉敷 三原|山陽線 1962 三原 広島|山陽線 1960 上郡 倉敷|山陽線 1960 岡山 倉敷|山陽線 1959 姫路 上郡
常磐線 1962 勝田 高萩|常磐線 1963 高萩 草野|常磐線 1949 松戸 取手|常磐線 1961 取手 勝田|常磐線 1936 日暮里 松戸
中央線 1906 御茶ノ水 中野|中央線 1922 中野 国分寺|中央線 1929 国分寺 立川|中央線 1930 立川 高尾|中央線 1931 高尾 甲府|中央線 1964 甲府 上諏訪|中央線 1965 上諏訪 塩尻|中央線 1973 中津川 塩尻|中央線 1968 瑞浪 中津川|中央線 1966 名古屋 瑞浪|中央線 1983 岡谷 塩尻
山陰線 1982 伯耆大山 西出雲|山陰線 1986 福知山 城崎温泉|山陰線 1990 京都 園部|山陰線 1996 園部 綾部|山陰線 1995 綾部 福知山
日豊線 1967 新田原 幸崎|日豊線 1974 幸崎 南宮崎|日豊線 1979 南宮崎 鹿児島|日豊線 1966 小倉 新田原
紀勢線 1978 新宮 和歌山|紀勢線 1930 和歌山 和歌山市|飯田線 1900 豊橋 豊川|飯田線 1925 豊川 三河川合|飯田線 1937 三河川合 天竜峡|飯田線 1927 天竜峡 辰野
東海道線 1925 東京 国府津|東海道線 1928 国府津 熱海|東海道線 1934 熱海 沼津|東海道線 1949 沼津 浜松|東海道線 1953 浜松 名古屋|東海道線 1955 名古屋 米原|東海道線 1956 米原 京都|東海道線 1937 京都 吹田|東海道線 1934 吹田 神戸|東海道線 1955 大垣 美濃赤坂|東海道線 1914 東京 横浜
あいの風とやま鉄道線 1964 倶利伽羅 富山|あいの風とやま鉄道線 1965 富山 泊|あいの風とやま鉄道線 1969 泊 市振|日本海ひすいライン 1969 市振 直江津|IRいしかわ鉄道線 1964 金沢 倶利伽羅|IRいしかわ鉄道線 1963 大聖寺 金沢|ハピラインふくい線 1962 敦賀 福井|ハピラインふくい線 1963 福井 大聖寺
津軽線 1988 青森 中小国|道南いさりび鉄道線 1988 五稜郭 木古内|呉線 1970 三原 海田市|越後線 1984 柏崎 新潟|高崎線 1952 大宮 高崎|武蔵野線 1973 府中本町 新松戸|武蔵野線 1978 新松戸 西船橋|田沢湖線 1982 盛岡 大曲|湖西線 1974 山科 近江塩津|阪和線 1930 天王寺 和歌山|阪和線 1929 鳳 東羽衣
東北線 1958 大宮 宇都宮|東北線 1932 赤羽 大宮|東北線 1959 宇都宮 黒磯|東北線 1960 黒磯 福島|東北線 1961 福島 仙台|東北線 1965 仙台 盛岡|東北線 1909 上野 田端|東北線 1928 田端 赤羽|東北線 1985 赤羽 武蔵浦和|東北線 1985 武蔵浦和 大宮|東北線 1962 岩切 利府|いわて銀河鉄道線 1968 盛岡 目時|青い森鉄道線 1968 目時 青森
千歳線 1980 沼ノ端 白石|千歳線 1992 南千歳 新千歳空港|室蘭線 1980 室蘭 沼ノ端|長崎線 1976 鳥栖 肥前浜|佐世保線 1976 江北 佐世保|水戸線 1967 小山 友部|仙石線 1928 あおば通 石巻|加古川線 2004 加古川 谷川
関西線 1973 奈良 JR難波|関西線 1984 木津 奈良|関西線 1988 加茂 木津|関西線 1982 名古屋 亀山|京葉線 1986 蘇我 西船橋|京葉線 1988 西船橋 新木場|京葉線 1990 新木場 東京|身延線 1927 富士 身延|身延線 1928 身延 甲府|横浜線 1932 東神奈川 町田|横浜線 1941 町田 八王子
上越線 1931 水上 越後湯沢|上越線 1947 高崎 水上|上越線 1947 越後湯沢 宮内|日光線 1959 宇都宮 日光|青梅線 1923 立川 青梅|青梅線 1929 青梅 御嶽|青梅線 1944 御嶽 奥多摩|草津線 1980 草津 柘植|南武線 1930 川崎 立川|南武線 1930 尻手 浜川崎|相模線 1991 茅ヶ崎 橋本|白新線 1972 新潟 新発田|本四備讃線 1988 茶屋町 宇多津|川越線 1985 大宮 高麗川
仙山線 1957 仙台 作並|仙山線 1937 作並 山寺|仙山線 1960 山寺 羽前千歳|宇部線 1929 新山口 宇部|宇部線 1931 宇部 宇部新川|宇部線 1950 宇部新川 居能|大糸線 1932 松本 信濃大町|大糸線 1959 信濃大町 白馬|大糸線 1967 白馬 南小谷|篠栗線 2001 桂川 吉塚|福塩線 1927 福山 府中|奥羽線 1949 福島 米沢|奥羽線 1968 米沢 山形|奥羽線 1960 山形 羽前千歳|奥羽線 1975 羽前千歳 秋田|奥羽線 1971 秋田 青森
七尾線 1991 津幡 和倉温泉|両毛線 1968 小山 前橋|両毛線 1957 前橋 新前橋|吾妻線 1967 渋川 長野原草津口|吾妻線 1971 長野原草津口 大前|総武線 1935 千葉 御茶ノ水|総武線 1968 千葉 佐倉|総武線 1974 佐倉 銚子|総武線 1972 錦糸町 東京|成田線 1968 佐倉 成田|成田線 1973 成田 我孫子|成田線 1974 成田 松岸|成田線 1991 成田 成田空港|鹿島線 1974 香取 鹿島サッカースタジアム|外房線 1972 蘇我 安房鴨川|内房線 1968 蘇我 木更津|内房線 1969 木更津 千倉|内房線 1971 千倉 安房鴨川|東金線 1973 大網 成東
羽越線 1972 新津 秋田|片町線 1932 京橋 四条畷|片町線 1950 四条畷 長尾|片町線 1989 長尾 木津|おおさか東線 2008 放出 久宝寺|おおさか東線 2019 放出 新大阪|和歌山線 1980 王寺 五条|和歌山線 1984 五条 和歌山|桜井線 1980 奈良 高田|奈良線 1984 京都 木津|福知山線 1956 尼崎 塚口|福知山線 1981 塚口 宝塚|福知山線 1986 宝塚 福知山|伯備線 1982 倉敷 伯耆大山|赤穂線 1961 相生 播州赤穂|赤穂線 1969 播州赤穂 東岡山|宇野線 1960 岡山 宇野
函館線 1968 小樽 滝川|函館線 1969 滝川 旭川|函館線 2016 函館 新函館北斗|札沼線 2012 桑園 北海道医療大学|予讃線 1987 高松 観音寺|予讃線 1992 観音寺 新居浜|予讃線 1992 今治 伊予北条|予讃線 1993 新居浜 今治|予讃線 1990 伊予北条 伊予市|土讃線 1987 多度津 琴平
鹿児島線 1961 門司港 久留米|鹿児島線 1965 久留米 熊本|鹿児島線 1970 熊本 八代|鹿児島線 1970 川内 鹿児島|肥薩おれんじ鉄道線 1970 八代 川内|豊肥線 1999 熊本 肥後大津|筑豊線 2001 折尾 桂川|筑肥線 1983 姪浜 唐津|唐津線 1983 唐津 西唐津|大村線 1992 早岐 ハウステンボス|宮崎空港線 1996 田吉 宮崎空港|日南線 1996 南宮崎 田吉
信越線 1962 高崎 横川|しなの鉄道線 1963 軽井沢 篠ノ井|北しなの線 1966 長野 妙高高原|妙高はねうまライン 1966 妙高高原 直江津|信越線 1963 篠ノ井 長野|信越線 1969 直江津 宮内|信越線 1962 長岡 新潟|信越線 1962 宮内 長岡|篠ノ井線 1973 篠ノ井 松本|篠ノ井線 1965 松本 塩尻|御殿場線 1968 国府津 沼津|伊東線 1935 熱海 網代|伊東線 1938 網代 伊東|横須賀線 1925 大船 横須賀|横須賀線 1944 横須賀 久里浜|八高線 1996 八王子 高麗川|五日市線 1925 拝島 武蔵五日市|根岸線 1964 横浜 磯子|根岸線 1973 磯子 大船|鶴見線 1926 鶴見 扇町|弥彦線 1984 弥彦 東三条|磐越西線 1967 郡山 会津若松|武豊線 2015 大府 武豊|小浜線 2003 敦賀 東舞鶴|舞鶴線 1999 綾部 東舞鶴|播但線 1998 姫路 寺前|北陸線 1957 米原 敦賀|可部線 1929 横川 可部|可部線 2017 可部 あき亀山|小野田線 1929 居能 小野田|小野田線 1929 雀田 長門本山|桜島線 1961 西九条 桜島|大阪環状線 1961 天王寺 新今宮|赤羽線 1909 池袋 赤羽|山手線 1909 品川 田端|関西空港線 1994 日根野 関西空港|JR東西線 1997 京橋 尼崎|境線 1982 米子 後藤"""
man = set()
for r in MAN.replace("\n", "|").split("|"):
    l, yr, u, v = r.split(" "); 
    if l not in set(s.line): print("線が無い", r); continue
    g0, d0 = graph([l])
    if u not in d0 or v not in d0: print("駅が無い", r); continue
    best = None
    for x in d0[u]:
        for y in d0[v]:
            try: w = nx.dijkstra_path_length(g0, x, y, "w")
            except nx.NetworkXNoPath: continue
            if best is None or w < best[0]: best = (w, x, y)
    if best is None: print("道が無い", r); continue
    p = nx.dijkstra_path(g0, best[1], best[2], "w")
    for x, y in zip(p, p[1:]):
        i = g0[x][y]["i"]
        s.loc[i, "year"] = int(yr) if i not in man else min(int(yr), s.year[i]); man.add(i)
# N02 の線が途中で切れていて道が引けない区間は、両端の駅の経度か緯度の間にある区間へ年を付ける
MID = s.geometry.interpolate(.5, normalized=True); pt = lambda l, n: t[(t.line == l) & (t["name"] == n)].geometry.iloc[0].centroid
for l, yr, u, v, ax in [("山陽線", 1964, "横川", "新山口", "x"), ("常磐線", 1967, "草野", "岩沼", "y")]:
    lo, hi = sorted(getattr(pt(l, z), ax) for z in (u, v)); q = (s.line == l) & getattr(MID, ax).between(lo, hi); s.loc[q, "year"] = yr
s.loc[s.line == "海峡線", "year"] = 1988; s.loc[s.line == "博多南線", "year"] = 1990
# 並んで走る別の線や短い切れ端は、同じ線の中でいちばん近い区間の年を使う
s["filled"] = False
for l, d in s[s.elec == 1].groupby("line"):
    ok = d[d.year.notna()]; ng = d[d.year.isna()]
    if len(ok) and len(ng):
        for i in ng.index: s.loc[i, ["year", "filled"]] = [ok.year.iloc[int(np.argmin(shapely.distance(ok.geometry.values, s.geometry[i])))], True]
s["filled"] = s.filled.astype(bool); print("近い区間の年を使った長さ", round(s.km[s.filled].sum()))
s.to_parquet(C / "spread.parquet"); pd.DataFrame(got, columns=["line", "year", "a", "b", "km"]).to_csv(C / "spread_events.csv", index=False)
e = s[s.elec == 1]; print("拾えた", len(got), "拾えない", len(miss), "いま電化", round(e.km.sum()), "年が付いた", round(e.km[e.year.notna()].sum()))
print(e[e.year.isna()].groupby("line").km.sum().round(1).sort_values(ascending=False).head(45).to_dict())
print(sorted({x for x in miss if x[0].startswith("手の")}))
y = e.groupby("year").km.sum(); c = y.reindex(range(1904, 2026)).fillna(0).cumsum()
print({k: round(c[k]) for k in (1930, 1945, 1955, 1960, 1961, 1965, 1968, 1969, 1970, 1975, 1980, 1984, 1990, 2000, 2020)})
c.round(1).rename("km").to_csv(R / "electrified-by-year.csv")

# 県庁所在地の市の駅に、もとの国鉄の在来線の電車が来た年 (いま電化している区間だけ)
g = gpd.read_parquet(C / "muni.parquet"); cap = "札幌市 青森市 盛岡市 仙台市 秋田市 山形市 福島市 水戸市 宇都宮市 前橋市 さいたま市 千葉市 新宿区 横浜市 新潟市 富山市 金沢市 福井市 甲府市 長野市 岐阜市 静岡市 名古屋市 津市 大津市 京都市 大阪市 神戸市 奈良市 和歌山市 鳥取市 松江市 岡山市 広島市 山口市 徳島市 高松市 松山市 高知市 福岡市 佐賀市 長崎市 熊本市 大分市 宮崎市 鹿児島市 那覇市".split()
k = g[g.name.isin(cap)]; m = s[["year", "elec", "line", "geometry"]].set_crs(4326, allow_override=True); m["geometry"] = m.geometry.interpolate(.5, normalized=True)
j = gpd.sjoin(m, k[["name", "geometry"]], predicate="within"); f = j[(j.elec == 1)].sort_values("year").groupby("name").first()[["year", "line"]]
f = k.set_index("name")[["pref", "n_st", "n_el", "lines"]].join(f).sort_values("year"); f.to_csv(R / "capitals.csv"); print(f[["pref", "n_st", "n_el", "year", "line"]].to_string())
