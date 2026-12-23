"""1973 年 7 月に毎日の特急が止まった駅を、いま (2026 年 12 月) の公式の時刻で 3 つに分け、来ない駅に理由の区分を付ける。

決まりは 00_design.md。再現の手順 (リポジトリの根で実行する)
1. 昔の停車駅は、個人の転記サイト「時刻表置き場」の 1973 年 7 月の時刻から、毎日走る特急の停車駅だけを拾う。
   転記の表と、駅ごとの列車の一覧はリポジトリに入れない (tmp/.cache/stations-lost-express/union.json。駅 -> 年月 -> 列車)。
2. いまの停車駅は JR 各社の公式の時刻から拾う (同じ場所の now.json)。駅 -> [列車名, 運転日, ページ]。
   九州と北海道は、駅別と列車別の公式の時刻を見て、下の表に手で写した。
3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     uv run --no-project --managed-python --with geopandas --with pyarrow python projects/_ideas/stations-lost-express/trial/01_judge.py
出力: research/lost_stations.csv (来ない駅だけの一覧)、tmp/.cache/stations-lost-express/points.json、標準出力に集計
"""
import collections
import json
import re
from pathlib import Path

import geopandas as gpd

P = Path("projects/_ideas/stations-lost-express")
C = Path("tmp/.cache/stations-lost-express")
N02 = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"
Y = "1973/07"
OTHER_COMPANY = set("河津 伊豆稲取 伊豆熱川 伊豆高原 伊豆急下田".split())  # 1973 年から伊豆急行の駅
RENAMED = {"平": "いわき", "北福岡": "二戸", "小郡": "新山口", "西鹿児島": "鹿児島中央", "肥前山口": "江北", "上ノ山": "かみのやま温泉",
           "楯岡": "村山", "糠ノ目": "高畠", "城崎": "城崎温泉", "大鰐": "大鰐温泉", "陸中川尻": "ほっとゆだ", "行川ｱｲﾗﾝﾄﾞ": "行川アイランド",
           "沼宮内": "いわて沼宮内"}
# 公式の時刻を目で見て決めた物。1 = 在来線の特急、2 = 新幹線だけ、0 = どちらも来ない
KYUSHU = {**dict.fromkeys("門司港 門司 小倉 黒崎 直方 飯塚 博多 鳥栖 久留米 熊本 鹿児島中央 鹿児島 隼人 霧島神宮 都城 佐賀 江北 武雄温泉 早岐 佐世保 中津 別府 大分 臼杵 津久見 佐伯 延岡 日向市 宮崎".split(), 1),
          **dict.fromkeys("出水 川内 諫早 長崎".split(), 2), **dict.fromkeys("大牟田 八代 水俣 阿久根 串木野 伊集院".split(), 0)}
HOKKAIDO = {**dict.fromkeys("函館 札幌 苫小牧 登別 東室蘭 洞爺 長万部 旭川 深川 滝川 岩見沢 網走 美幌 北見 留辺蘂 遠軽 上川 釧路 池田 帯広".split(), 1),
            **dict.fromkeys("富良野 小樽 倶知安".split(), 0)}
HAND = {**KYUSHU, **HOKKAIDO, "多治見": 1, "恵那": 1, "沼津": 1, "新山口": 1, "敦賀": 1, "金沢": 1, "静岡": 1, "豊橋": 1, "網代": 0, "久美浜": 0, "行川アイランド": 0}
SHINKANSEN_PAGES = {"W2229"}  # 山陽・九州新幹線のページ。在来線の特急に数えない
SLEEPER = set("さくら はやぶさ みずほ あさかぜ 富士 金星 月光 あかつき 明星 きりしま 彗星 出雲 瀬戸 日本海 つるぎ ゆうづる はくつる あけぼの".split())

# 理由。線の区間ごとに決める。番号は 00_design.md と同じ
SECTIONS = [
    (2, "しなの鉄道とえちごトキめき鉄道 (旧信越本線)", "中軽井沢 小諸 戸倉 妙高高原"),
    (2, "あいの風とやま鉄道とハピラインふくい (旧北陸本線)", "魚津 高岡 武生"),
    (2, "IGR いわて銀河鉄道と青い森鉄道 (旧東北本線)", "一戸 三戸 三沢 野辺地 浅虫温泉"),
    (2, "肥薩おれんじ鉄道 (旧鹿児島本線)", "水俣 阿久根"),
    (3, "山陽本線", "糸崎 尾道 宮島口 大竹 岩国 柳井 光 下松 防府 宇部 小野田 下関"),
    (3, "鹿児島本線 (JR)", "大牟田 八代 串木野 伊集院"),
    (3, "東北本線 (JR)", "黒磯 白河 須賀川 二本松 白石 長町 小牛田 水沢 花巻"),
    (3, "奥羽本線 (新庄と大曲の間)", "湯沢 十文字 横手"),
    (3, "上越線", "水上 六日町 小出 小千谷"),
    (3, "信越本線 (高崎と横川の間)", "横川"),
    (4, "中央本線 (1983 年に塩嶺トンネルへ)", "辰野"),
    (4, "根室本線 (1981 年に石勝線へ)", "富良野"),
    (4, "函館本線 (1986 年に室蘭本線の経由へ)", "倶知安 小樽"),
    (4, "関西本線 (1973 年に伊勢線の経由へ)", "亀山"),
    (4, "宇野線 (1988 年に瀬戸大橋へ)", "宇野"),
    (5, "内房線 (君津より南)", "青堀 大貫 佐貫町 上総湊 浜金谷 保田 安房勝山 館山 千倉"),
    (5, "磐越西線", "磐梯熱海 猪苗代 会津若松"),
    (5, "北上線", "ほっとゆだ"),
    (5, "山陰本線 (益田より西)", "東萩 長門市"),
    (5, "京都丹後鉄道 (旧宮津線、途中から快速)", "久美浜"),
    (6, "常磐線", "四ツ倉 小高"),
    (6, "伊東線", "網代"),
    (6, "外房線", "行川アイランド"),
]
LABEL = {1: "駅が無くなった", 2: "新幹線ができ、線路が別の会社へ", 3: "新幹線に役目が移り、線路は JR のまま", 4: "特急の道が別の在来線へ",
         5: "昼の特急が廃止か、途中から快速に", 6: "特急は走るが通過", 7: "寝台特急だけが止まっていた"}
# 毎日ではない特急なら 2026 年にも止まる駅 (JR東日本のデジタル時刻表)
SEASONAL = set("会津若松 猪苗代 磐梯熱海 館山 浜金谷 保田 千倉 上総湊 水上 小牛田".split())
REGION = {}
for name, codes in {"北海道": [1], "東北": range(2, 8), "関東": range(8, 15), "甲信越と北陸": range(15, 21), "東海": range(21, 25),
                    "近畿": range(25, 31), "中国": range(31, 36), "四国": range(36, 40), "九州": range(40, 47)}.items():
    for c in codes:
        REGION[f"{c:02d}"] = name


def norm(s):
    return re.sub(r"[（(].*", "", s).replace("ケ", "ヶ").replace("ｹ", "ヶ")


def daily(d):
    return d in ("", "全日", "平日") or d.startswith("時変") or "除く、土曜・休日" in d


def count_trains(items):
    """上下の本数。列車番号が抜けた写しと、つないで走る 4001D のような写しは 1 本に数える"""
    best = collections.defaultdict(set)
    for base, _, no in items:
        best[base].add(re.sub(r"\D", "", no)[-3:].lstrip("0") if no else "")
    return sum(max(1, len(v - {""})) for v in best.values())


def main():
    old = json.load(open(C / "union.json"))
    now = collections.defaultdict(set)
    for k, v in json.load(open(C / "now.json"))["out"].items():
        for name, day, page in v:
            if page not in SHINKANSEN_PAGES and daily(day):
                now[norm(k)].add((name, page))
    # 奈良県の郡山と、福島県の郡山は別の駅
    now["郡山"] = {t for t in now["郡山"] if t[1] not in ("W2298", "W2299")}
    shinkansen = set(json.load(open(C / "sk.json"))) | set("広島 福山 徳山 姫路 岡山 新大阪 京都 名古屋 静岡 浜松 豊橋 米原 三原 小倉 博多".split())
    reason = {s: (r, sec) for r, sec, names in SECTIONS for s in names.split()}
    rows = []
    for s, v in old.items():
        if Y not in v or s in OTHER_COMPANY:
            continue
        n = RENAMED.get(s, s)
        if n in HAND:
            j = HAND[n]
        elif now.get(norm(n)):
            j = 1
        else:
            j = 2 if norm(n) in shinkansen else 0
        names = {b for b, _, _ in v[Y]}
        rows.append(dict(old=s, now=n, j=j, trains=count_trains(v[Y]), sleeper=names <= SLEEPER, names=sorted(names)))
    lost = [r for r in rows if r["j"] == 0]
    miss = {r["now"] for r in lost} ^ set(reason)
    assert not miss, miss
    for r in lost:
        r["reason"], r["section"] = reason[r["now"]]
        if r["sleeper"] and r["reason"] != 1:
            r["reason"] = 7
    t = collections.Counter(r["j"] for r in rows)
    print("1973 年の駅", len(rows), "在来線の特急", t[1], "新幹線だけ", t[2], "来ない", t[0], f"{t[0] / len(rows):.1%}")
    print("臨時なら来る", sum(r["now"] in SEASONAL for r in lost))
    for k in range(1, 8):
        q = [r["now"] for r in lost if r["reason"] == k]
        print(k, LABEL[k], len(q), f"{len(q) / len(lost):.0%}", " ".join(q))
    print("寝台だけの駅も線の区間で分けたとき", collections.Counter(reason[r["now"]][0] for r in lost))
    print("多い順", [(r["now"], r["trains"]) for r in sorted(lost, key=lambda r: -r["trains"])[:14]])
    print("全駅の多い順", [(r["now"], r["trains"], r["j"]) for r in sorted(rows, key=lambda r: -r["trains"])[:16]])
    # 位置。同じ名前の駅は、JR と国鉄から移った会社の中で決める
    g = gpd.read_file(N02).to_crs(4326)
    g = g[g.N02_002.isin(["1", "2"]) | g.N02_004.str.contains("しなの鉄道|えちごトキめき|あいの風|IRいしかわ|ハピライン|IGR|アイジーアール|青い森|肥薩おれんじ|京都丹後|ＷＩＬＬＥＲ|WILLER|土佐くろしお|伊勢鉄道")]
    g["pt"] = g.geometry.representative_point()
    m = gpd.read_parquet("tmp/.cache/lost-rail-cities/muni.parquet").to_crs(4326)
    g = gpd.sjoin(g.set_geometry("pt")[["N02_003", "N02_004", "N02_005", "pt"]], m, how="left")
    code = next(c for c in m.columns if re.search("code|N03_007|muni", c))
    g["code"] = g[code].astype(str).str.zfill(5)
    PREF = {"郡山": "07", "大野": "07", "富岡": "07", "泉": "07", "白石": "04", "長町": "04", "福島": "07", "高田": "15", "大原": "12", "湯本": "07",
            "柏崎": "15", "平": "07", "相馬": "07", "中村": "39", "津": "24", "宮津": "26", "江原": "28", "浪江": "07", "光": "35", "横川": "10", "湯沢": "05",
            "三沢": "02", "高松": "37", "勝浦": "12", "札幌": "01", "府中": "", "小野田": "35", "宇部": "35", "下松": "35", "川内": "46", "加茂": "15", "日立": "08", "御坊": "30", "熊野市": "24"}
    for r in rows:
        q = g[g.N02_005.map(norm) == norm(r["now"])]
        if r["now"] in PREF and PREF[r["now"]]:
            q = q[q.code.str[:2] == PREF[r["now"]]]
        if q.empty:
            print("位置が無い", r["now"]); continue
        if q.code.str[:2].nunique() > 1:
            print("同じ名前", r["now"], sorted(set(zip(q.N02_004, q.N02_003, q.code))))
        p = q.pt.iloc[0]
        r.update(lon=round(p.x, 4), lat=round(p.y, 4), code=q.code.mode()[0])
    json.dump(rows, open(C / "points.json", "w"), ensure_ascii=False)
    # いま新幹線か毎日の特急が止まる駅がある市町村 (02_population.py で使う)
    served = collections.defaultdict(set)
    for _, q in g[g.N02_003.str.contains("新幹線")].iterrows():
        served[q.code].add(q.N02_005 + " (新幹線)")
    for _, q in g[g.N02_005.map(norm).isin({k for k, v in now.items() if v})].iterrows():
        served[q.code].add(q.N02_005 + " " + q.N02_003)
    json.dump({k: sorted(v) for k, v in served.items()}, open(C / "served.json", "w"), ensure_ascii=False)
    a = collections.Counter(REGION[r["code"][:2]] for r in rows if "code" in r)
    b = collections.Counter(REGION[r["code"][:2]] for r in lost if "code" in r)
    print("地方", {k: f"{b[k]}/{v}" for k, v in a.most_common()})
    import csv
    with open(P / "research/lost_stations.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["駅", "1973年の駅名", "市町村コード", "線の区間", "理由の番号", "理由", "寝台特急だけの駅", "毎日でない特急なら来る", "昔の根拠", "いまの根拠"])
        for r in sorted(lost, key=lambda r: (r["reason"], r["section"])):
            src = ("JR九州の駅別時刻表" if r["now"] in KYUSHU else "JR東日本のデジタル時刻表" if r["now"] == "横川" else "JR北海道の時刻表" if r["now"] in HOKKAIDO else
                   "JR西日本の時刻表" if r["code"][:2] in ("16", "18", "24", "26", "33", "34", "35") else "JR東日本のデジタル時刻表")
            w.writerow([r["now"], r["old"], r["code"], r["section"], r["reason"], LABEL[r["reason"]], int(r["sleeper"]), int(r["now"] in SEASONAL), "二次資料 (時刻の転記)", src])


if __name__ == "__main__":
    main()
