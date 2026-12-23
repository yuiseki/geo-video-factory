"""集めた一覧の漏れを、総務省の別の資料「合併協議における再出発事例」(2005 年 2 月、44 事例) で測る。

再現の手順: https://www.soumu.go.jp/gapei/gapei_jirei.html の文字だけを、表のセルの切れ目を | にして
tmp/.cache/broken-mergers-map/src/jirei.txt に置く。01 のあとに、リポジトリの根で python3 -I で実行する。
"""
import csv
import re
import unicodedata
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/broken-mergers-map/trial/out"
k = lambda s: re.sub(r"\s", "", unicodedata.normalize("NFKC", s)).replace("ヶ", "ケ")
C = [(r["pref"], set(k(r["members"]).split("・")), r) for r in csv.DictReader(open(OUT / "councils.csv"))]
blk = re.split(r"@@(\w+)@@", (ROOT / "tmp/.cache/broken-mergers-map/src/jirei.txt").read_text())[1:]
n = {"載っている": 0, "顔ぶれが少し違う": 0, "載っていない": 0}
for a, b in zip(blk[::2], blk[1::2]):
    pref = k(re.search(r"都道府県名\|\s*(\S+?)\|", b)[1])
    f = [k(x) for x in b[b.find("構成市町村"):b.find("法定協議会の経緯")].split("|")][1:]
    for i in range(1, len(f)):
        if not re.search(r"[市町村][、,・]", f[i]):
            continue
        st = f[i + 1] if i + 1 < len(f) else ""
        if not re.search("廃止|解散|休止|中断|不調", st):
            continue
        mem = {x for x in re.split(r"[、,・]", re.sub(r"\(.*?\)", "", f[i])) if x}
        s, r = max(((len(mem & m) / len(mem | m), r["members"]) for p, m, r in C if p == pref), default=(0, ""))
        c = "載っている" if s == 1 else "顔ぶれが少し違う" if s >= 0.6 else "載っていない"
        n[c] += 1
        if s < 1:
            print(a, f[i - 1], st, round(s, 2), "・".join(sorted(mem)), "/ いちばん近い組:", r)
print("総務省の事例のうち、解散か休止した協議会", sum(n.values()), n)
