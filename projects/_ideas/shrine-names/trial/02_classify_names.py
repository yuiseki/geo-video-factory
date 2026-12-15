"""OSM の神社の名前を系統 (信仰の系統) に分け、全国と都道府県ごとの数と割合を出す。

データ: REPO/tmp/.cache/shrine-names/shrines.parquet (01_extract_shrines.py の出力)

方法:
  - name (無ければ tags の name:ja) を見て、下の RULES を上から順に当て、最初に当たった系統にする。
    名前に含まれる語で決めるので「若宮八幡神社」は八幡、「八坂神社」「八雲神社」「須賀神社」「津島神社」は祇園系にまとめる。
  - 名前の無い神社、どの語にも当たらない神社は「その他・名前なし」。
  - 系統の分け方は、神社本庁の全国神社祭祀祭礼総合調査の系統 (八幡、伊勢、天神、稲荷、熊野、諏訪 など) に近づけた。
    ただし名前からは祭神が分からない社 (例: 村の名を冠した社) は数えられないので、どの系統も実際より少なく出る。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with pandas --with pyarrow --with numexpr --with bottleneck python -I trial/02_classify_names.py
出力: REPO/tmp/.cache/shrine-names/shrines_classified.parquet と、標準出力の集計
      projects/_ideas/shrine-names/research/data/ に CSV (全国、都道府県×系統)
"""
import os
import re
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
CACHE = os.path.join(REPO, "tmp/.cache/shrine-names")
OUTD = os.path.abspath(os.path.join(HERE, "../research/data"))
os.makedirs(OUTD, exist_ok=True)

# (系統, 正規表現)。上から順に当てる。
RULES = [
    ("八幡", r"八幡|八旛|宇佐"),
    ("稲荷", r"稲荷|稻荷|いなり"),
    ("神明 (伊勢)", r"神明|皇大神|皇太神|大神宮|天祖|伊勢|天照|豊受|豐受"),
    ("天神 (天満)", r"天満|天滿|天神|菅原|北野|菅生"),
    ("熊野", r"熊野|十二所"),
    ("諏訪", r"諏訪|諏方|諏佐"),
    ("祇園 (八坂・八雲・須賀・津島)", r"八坂|八雲|祇園|須賀|津島|牛頭|素盞|素戔|素鵞|天王"),
    ("白山", r"白山"),
    ("日吉 (日枝・山王)", r"日吉|日枝|山王"),
    ("春日", r"春日"),
    ("愛宕", r"愛宕"),
    ("秋葉", r"秋葉"),
    ("住吉", r"住吉"),
    ("浅間 (富士)", r"浅間|淺間|富士|冨士"),
    ("金毘羅", r"金刀比羅|金比羅|金毘羅|琴平|事比羅|金刀毘羅"),
    ("鹿島・香取", r"鹿島|鹿嶋|香取"),
    ("厳島・宗像・弁天", r"厳島|嚴島|宗像|市杵島|弁財天|弁天|辯財天"),
    ("三島・大山祇", r"三島|三嶋|大山祇|大山積|大山津見"),
    ("氷川", r"氷川"),
    ("山の神", r"^山神|山の神|山ノ神"),
    ("賀茂・貴船", r"賀茂|加茂|鴨|貴船|貴布祢|貴布禰"),
    ("御嶽", r"御嶽|御岳|御嶽"),
    ("出羽三山・羽黒", r"羽黒|湯殿|月山|三山"),
    ("古峯・三峯", r"古峯|古峰|三峯|三峰"),
    ("大歳", r"大歳|大年"),
    ("恵比寿", r"恵比寿|恵比須|恵美須|蛭子|戎|夷|胡子|えびす"),
    ("荒神", r"荒神"),
    ("水神", r"水神|水天|龍神|竜神"),
]
CRX = [(k, re.compile(v)) for k, v in RULES]
# 神社の中の建物に名前が付いただけの行 (本殿、拝殿など)。系統には数えない。
PARTS = re.compile(r"^(本殿|拝殿|幣殿|手水舎|社務所|神楽殿|神輿庫|社殿|祠|寺社|神社|鳥居)$")


def classify(name):
    if not name:
        return "名前なし"
    if PARTS.match(name):
        return "建物の名・総称"
    for k, rx in CRX:
        if rx.search(name):
            return k
    return "その他"


c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2;")
rows = c.execute(f"""
SELECT src, osm_id, coalesce(name, json_extract_string(tags, '$."name:ja"')) AS nm,
       way_area, lon, lat, pref_code, pref
FROM '{CACHE}/shrines.parquet'
""").fetchall()
import pandas as pd  # noqa: E402  (uv の --with pandas が要る)

df = pd.DataFrame(rows, columns=["src", "osm_id", "name", "way_area", "lon", "lat", "pref_code", "pref"])
df["kei"] = df["name"].map(classify)
df.to_parquet(f"{CACHE}/shrines_classified.parquet")

nat = df["kei"].value_counts()
named = (df["kei"] != "名前なし").sum()
print("total", len(df), "named", named)
print(nat.to_string())
nat.rename("n").to_csv(f"{OUTD}/national_by_lineage.csv")

ct = pd.crosstab(df["pref_code"].fillna("00") + "_" + df["pref"].fillna("不明"), df["kei"])
ct.to_csv(f"{OUTD}/pref_by_lineage.csv")
