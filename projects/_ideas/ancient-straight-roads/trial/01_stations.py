"""『延喜式』の駅を数え、比定地の点を作る。

再現の手順 (リポジトリの根から。tmp/.cache/ancient-straight-roads/ に原データを置いたあと):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/ancient-straight-roads/trial/01_stations.py <abr-src-2026-09 の data/parquet>
原データ:
  engishiki/v28-wikisource.txt  中国語版ウィキソース「延喜式 卷第廿八」(?action=raw)
  abr-src-2026-09 アドレス・ベース・レジストリ (デジタル庁) の町字の点。CC BY 4.0
  nihu/nrct.csv 『日本歴史地名大系』地名項目データセット (CODH作成) CC BY 4.0 doi:10.20676/00000448
出力: research/engishiki_stations.csv、research/stations.csv
"""
import csv, re, sys, collections
import pandas as pd
C = "tmp/.cache/ancient-straight-roads/"; P = "projects/_ideas/ancient-straight-roads/"
t = open(C + "engishiki/v28-wikisource.txt").read(); t = t[t.index("諸国駅伝馬"):t.index("太宰府兵馬")]
num = {"廿": 20, "〓": None}
rows = []; road = "畿内"
for line in t.split("\n"):
    line = line.strip()
    if line in ("東海道", "東山道", "北陸道", "山陰道", "山陽道", "南海道", "西海道"): road = line; continue
    for m in re.finditer(r"([^\s　／∥■]{1,3}?)(?:国|嶋)駅[馬〓]／(.*?)∥", line):
        kuni, body = m.group(1), m.group(2).replace("／", "")
        body = re.sub(r"〓[０-９]+", "〓", body).replace("「", "").replace("」", "")
        body = re.sub(r"通充伝馬。?", "", body)
        for seg in body.split("。"):
            seg = seg.strip()
            seg = re.sub(r"(各)?(〓|[一二三四五六七八九十廿卅]+)[疋隻]$|^渡戸船.*|船.*$", lambda q: "渡戸" if q.group(0).startswith("渡戸") else "", seg)
            seg = re.sub(r"(各|駅)?$", "", seg) if len(seg) > 1 and seg != "頭駅" else seg
            if seg: rows.append((road, kuni, seg))
print("名の切れ目で割った数", len(rows))
# 底本の翻刻で切れ目の「。」が落ちている所と、「渡船」の「船」に当たって落ちた駅を手で直す
FIX = {"猪鼻栗原": ["猪鼻", "栗原"], "箕輪浜田": ["箕輪", "浜田"], "鳥篭横川": ["鳥篭", "横川"], "方県各務": ["方県", "各務"], "布勢各五疋佐味": ["布勢", "佐味"], "宇鹿附": ["鹿附"], "新分": ["新分", "船越"]}
rows = [(a, k, y) for a, k, e in rows for y in FIX.get(e, [e])]; print("直したあとの駅の数", len(rows))

with open(P + "research/engishiki_stations.csv", "w") as f:
    w = csv.writer(f); w.writerow(["道", "国", "駅"]); w.writerows(rows)
by = collections.OrderedDict()
for r in rows: by.setdefault((r[0], r[1]), []).append(r[2])
for k, v in by.items(): print(k[0], k[1], len(v), " ".join(v))
print(collections.Counter(r[0] for r in rows))

T = pd.read_parquet(sys.argv[1] + "/mt_town_all.parquet"); X = pd.read_parquet(sys.argv[1] + "/mt_town_pos_all.parquet")
T = T.merge(X[["lg_code", "machiaza_id", "rep_lat", "rep_lon"]].drop_duplicates(["lg_code", "machiaza_id"]), on=["lg_code", "machiaza_id"])
def norm(s): return s.replace("ケ", "ヶ").replace("邇", "迩")
T = T.fillna(""); T["m"] = T.pref.astype(str) + T.county + T.city + T.ward; T["o"] = T.oaza_cho.map(norm); T["k"] = T.koaza.map(norm)
T["rep_lat"] = pd.to_numeric(T.rep_lat); T["rep_lon"] = pd.to_numeric(T.rep_lon); T = T.dropna(subset=["rep_lat", "rep_lon"])
NR = list(csv.DictReader(open(C + "nihu/nrct.csv"))); CP = pd.read_parquet(sys.argv[1] + "/mt_city_pos_all.parquet"); CN = pd.read_parquet(sys.argv[1] + "/mt_city_all.parquet").fillna("").merge(CP[["lg_code", "rep_lat", "rep_lon"]], on="lg_code")
def one(lat, lon, nm, city=""): return pd.DataFrame([dict(rep_lat=float(lat), rep_lon=float(lon), city=city, ward="", county="", oaza_cho=nm, koaza="")])
def find(pref, muni, name):
    if muni.startswith("nrct:"):
        h = [x for x in NR if x["都道府県コード"] == muni[5:] and x["名称"] == name]
        assert h, (muni, name); return one(h[0]["緯度"], h[0]["経度"], name)
    if name == "*":
        h = CN[CN.pref.isin(pref) & (CN.city == muni)].iloc[0]; return one(h.rep_lat, h.rep_lon, "役場", muni)
    name = norm(name); c = T[T.m.str.contains(muni, regex=False) & T.pref.isin(pref)]
    for h in (c[c.o.isin([name, name + "町", name + "村"])], c[c.o.str.startswith(name)], c[c.o.str.contains(name, regex=False)], c[c.k.str.startswith(name)], c[c.k.str.contains(name, regex=False)]):
        if len(h): return h
    return c[:0]
PREF = dict(l.split() for l in """近江 滋賀県
伊勢 三重県
志摩 三重県
尾張 愛知県
参河 愛知県
遠江 静岡県
駿河 静岡県
甲斐 山梨県
相模 神奈川県
武蔵 東京都,神奈川県
安房 千葉県
上總 千葉県
下總 千葉県
下総 千葉県
常陸 茨城県
美濃 岐阜県
飛騨 岐阜県
信濃 長野県
上野 群馬県
下野 栃木県
陸奥 福島県,宮城県,岩手県
出羽 山形県,秋田県
若狭 福井県
越前 福井県
加賀 石川県
能登 石川県
越中 富山県
越後 新潟県
丹波 京都府,兵庫県
但馬 兵庫県
因幡 鳥取県
伯耆 鳥取県
出雲 島根県
石見 島根県
山城 京都府
摂津 大阪府,兵庫県
河内 大阪府
和泉 大阪府
播磨 兵庫県
備前 岡山県
備中 岡山県
備後 広島県
安芸 広島県
周防 山口県
長門 山口県
紀伊 和歌山県
淡路 兵庫県
阿波 徳島県
讃岐 香川県
伊予 愛媛県
土佐 高知県
筑前 福岡県
筑後 福岡県
豊前 福岡県,大分県
豊後 大分県
肥前 佐賀県,長崎県
肥後 熊本県
大隅 鹿児島県
薩摩 鹿児島県
日向 宮崎県""".split("\n"))
out = []; route = None; seq = 0
for l in open(P + "research/stations_src.txt"):
    l = l.rstrip("\n")
    if not l or l[0] == "#": continue
    if l[0] == "@": route = l[1:]; seq = 0; continue
    k, e, g, s, m, n = l.split(" "); h = find(PREF[k].split(","), m, n); seq += 1
    if not len(h): print("見つからない", l); out.append([route, seq, k, e, g, s, m, n, "", "", "", 0]); continue
    lat = h.rep_lat.median(); lon = h.rep_lon.median(); sp = max((h.rep_lat.max() - h.rep_lat.min()) * 111, (h.rep_lon.max() - h.rep_lon.min()) * 91)
    r = h.assign(q=abs(h.rep_lat - lat) + abs(h.rep_lon - lon)).sort_values("q").iloc[0]; nm = r.city + r.ward + r.county * 0 + r.oaza_cho + r.koaza
    if sp > 5: print("候補が割れる", l, round(sp, 1), h.oaza_cho.unique()[:8])
    out.append([route, seq, k, e, g, s, m, n, nm, round(r.rep_lat, 5), round(r.rep_lon, 5), round(sp, 1)])
with open(P + "research/stations.csv", "w") as f:
    w = csv.writer(f); w.writerow("道筋 順 国 駅 確かさ 出どころ 市町村 大字 点の名 緯度 経度 候補の散らばりkm".split()); w.writerows(out)
print(len(out), "うち点あり", sum(1 for o in out if o[8]))
