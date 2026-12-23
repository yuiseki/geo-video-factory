"""国土交通省「無料開放された道路」の PDF を 1 行 1 路線の CSV にする。

再現の手順 (リポジトリの根で):
  D=tmp/.cache/toll-roads-now-free/mlit; mkdir -p $D
  https://www.mlit.go.jp/road/toukei_chousa/road_db/pdf/2026/9-3.pdf を $D/9-3.pdf に置く
  python3 projects/_ideas/toll-roads-now-free/trial/01_parse_list.py
出力: research/freed-roads.csv。番号が 1..80 と 1..203 で欠けていないことを検査する。
日付の行が崩れる 9 行 (区間ごとに開通日が違う) は OVERRIDE に、PDF を目で読んで書いた。
"""
import csv, datetime as dt, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
D = ROOT / "tmp/.cache/toll-roads-now-free/mlit"
OUT = Path(__file__).resolve().parents[1] / "research/freed-roads.csv"
txt = subprocess.run(["pdftotext", "-layout", str(D / "9-3.pdf"), "-"], capture_output=True, text=True).stdout
txt = txt.translate(str.maketrans("０１２３４５６７８９．", "0123456789."))
head, tail = txt.split("事業譲渡道路", 2)[-1].split("(2)地方公共団体等") if "(2)地方公共団体等" in txt.split("事業譲渡道路", 2)[-1] else txt.split("(2)地方公共団体等")
head = txt.split("(2)地方公共団体等")[0]
tail = txt.split("(2)地方公共団体等")[1]
D1 = r"(昭|平|令)?\s*(\d{1,2})\s*\.\s*(\d{1,2})\s*\.\s*(\d{1,2})"

def west(era, y):
    return {"昭": 1925, "平": 1988, "令": 2018}[era] + int(y)

def dates(line, open_default="昭"):
    r = []
    era = open_default
    for m in re.finditer(D1, line):
        era = m.group(1) or era
        r.append(dt.date(west(era, m.group(2)), int(m.group(3)), int(m.group(4))))
    return r

# 番号: (名前, 最初の開通, 無料開放)
OVERRIDE = {
    ("公団", 39): ("伊香保榛名道路", "1958-06-21", "1981-09-01"),
    ("公団", 42): ("阪奈道路", "1958-12-25", "1981-12-25"),
    ("公団", 43): ("東伊豆道路(熱川・稲取・下田区間)", "1957-12-12", "1982-04-01"),
    ("公団", 45): ("日光道路", "1954-10-01", "1984-10-01"),
    ("公団", 48): ("遠笠山道路", "1960-01-01", "1985-08-01"),
    ("公団", 49): ("霧島道路", "1957-11-19", "1985-12-01"),
    ("公団", 51): ("高野山道路", "1959-06-17", "1987-04-01"),
    ("公団", 59): ("別府阿蘇道路", "1964-06-25", "1994-06-25"),
    ("公団", 60): ("富士宮道路(北山上井出区間)", "1971-07-30", "1995-09-28"),
    ("公団", 71): ("湖西道路", "1986-06-25", "2005-08-01"),
    ("公団", 73): ("中部縦貫自動車道(油坂峠道路)", "1999-04-26", "2005-09-30"),
    ("公団", 47): ("蔵王道路", "1962-07-15", "1985-07-15"),
    ("公団", 46): ("乙女道路", "1964-10-28", "1984-12-21"),
    ("公団", 44): ("南伊豆道路", "1972-12-12", "1983-08-01"),
    ("公団", 50): ("湘南道路(逗子区間)", "1964-10-09", "1986-07-01"),
    ("公団", 20): ("東伊豆道路(伊東区間)", "1956-07-01", "1972-04-01"),
    ("公団", 31): ("湘南道路(鎌倉区間)", "1956-07-01", "1975-03-01"),
    ("公団", 74): ("山陰道(米子道路)", "1998-03-20", "2006-04-01"),
    ("公団", 75): ("三陸縦貫自動車道(鳴瀬奥松島-石巻河南)", "1998-03-20", "2008-01-24"),
    ("公団", 76): ("那覇空港自動車道(西原JCT-南風原南)", "2000-06-28", "2009-03-28"),
    ("公団", 23): ("名四道路", "1963-02-16", "1972-12-27"),
    # 原本は「10. 6.22」で元号の字が無い。並びでは昭和に読めるが、道は 1998 年の開通なので平成とした
    ("地方", 113): ("清里高原道路", "1998-06-22", "2005-06-07"),
    ("地方", 194): ("広島熊野道路", "1990-12-06", "2020-12-06"),
}
rows = []
def add(kind, n, name, op, fr, pref=""):
    rows.append(dict(kind=kind, no=n, name=name, pref=pref, opened=op, freed=fr))

seen = set()
for ln in head.splitlines():
    m = re.match(r"\s*(\d{1,2})\s+(\S.*)", ln)
    if not m: continue
    n = int(m.group(1))
    if not 1 <= n <= 80 or n in seen or n != max(seen, default=0) + 1: continue
    seen.add(n)
    if ("公団", n) in OVERRIDE:
        a, b, c = OVERRIDE["公団", n]; add("公団", n, a, b, c); continue
    rest = m.group(2)
    f = re.search(D1, rest)
    name = re.sub(r"\s", "", rest[: f.start()])
    ds = dates(rest)
    assert len(ds) == 2, (n, ln, ds)
    add("公団", n, name, *map(str, ds))
seen = set()
prev = ""
for ln in tail.splitlines():
    m = re.match(r"\s*(\d{1,3})\s+(\S.*)", ln)
    if not m: continue
    n = int(m.group(1))
    if n != max(seen, default=0) + 1: continue
    seen.add(n)
    rest = m.group(2)
    # 路線名の末尾の数字を日付に混ぜないよう、行末の 2 つの日付だけを使う
    mm = re.search(D1 + r"\s+" + D1 + r"\s*$", rest)
    cells = [c for c in re.split(r"\s{2,}", rest.strip())]
    if ("地方", n) in OVERRIDE:
        a, b, c = OVERRIDE["地方", n]; add("地方", n, a, b, c, {113: "山梨", 194: "広島"}[n]); prev = {113: "山梨", 194: "広島"}[n]; continue
    assert mm, (n, ln)
    g = mm.groups()
    op = dt.date(west(g[0] or "昭", g[1]), int(g[2]), int(g[3]))
    fr = dt.date(west(g[4] or "昭", g[5]), int(g[6]), int(g[7]))
    # 道路名は最初の県名か「〃」の前まで
    left = rest[: mm.start()]
    P = "北海道|青森|岩手|宮城|秋田|山形|福島|茨城|栃木|群馬|埼玉|千葉|東京|神奈川|新潟|富山|石川|福井|山梨|長野|岐阜|静岡|愛知|三重|滋賀|大阪|兵庫|奈良|和歌山|鳥取|島根|岡山|広島|山口|徳島|香川|愛媛|高知|福岡|佐賀|長崎|熊本|大分|宮崎|鹿児島"
    pm = re.search(r"\s((?:%s)(?:[･・]\s*(?:%s))*|〃)\s" % (P, P), " " + left)
    name = re.sub(r"\s", "", (" " + left)[: pm.start()]) if pm else re.sub(r"\s", "", cells[0])
    pref = pm.group(1) if pm else "?"
    if name == "" and pref == "〃":  # 道路名が「〃」で、県名が続く行 (八幡平、鳥海)
        name = rows[-1]["name"]
        pref = re.search(P, rest[: mm.start()]).group(0)
    if pref == "〃": pref = prev
    prev = pref
    add("地方", n, name, str(op), str(fr), pref.replace("・", "･"))
for r in rows:
    a, b = dt.date.fromisoformat(r["opened"]), dt.date.fromisoformat(r["freed"])
    assert a < b, r
    r["years"] = round((b - a).days / 365.2425, 2)
k = [r["no"] for r in rows if r["kind"] == "公団"]; c = [r["no"] for r in rows if r["kind"] == "地方"]
assert k == list(range(1, 81)), k
assert c == list(range(1, 204)), c[-3:]
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, ["kind", "no", "name", "pref", "opened", "freed", "years"], lineterminator="\n")
    w.writeheader(); w.writerows(rows)
print(len(rows), "行")
