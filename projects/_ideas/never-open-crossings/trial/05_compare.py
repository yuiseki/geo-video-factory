"""開かずの踏切がなぜそこに集まるかを、数で比べる (手順は 01_fetch.py の冒頭)。

比べ方は、計算の前に次のように決めた (2026-12-24、カルテの数字を集計する前に書いた)。

母集団
  P1: カルテのある踏切 (全国 1,336 か所)。開かずの踏切と、そうでない踏切を比べる。
      この中の「開かずでない踏切」は、交通量や事故などのほかの理由で選ばれた踏切で、全国のふつうの踏切ではない。
  P2: OpenStreetMap の全国の踏切 (約 3 万)。駅からの距離だけを、ふつうの踏切の目安として使う。
比べる条件
  A 列車の数: 1 日の列車 (カルテの鉄道交通量)。200 本未満、200〜399、400〜599、600〜799、800 本以上
  B 線路の本数: カルテの横断本数。1、2、3、4 本以上。4 本以上を「複々線など」と数える
  C 駅の近さ: いちばん近い駅の点まで 150 m 未満、150〜349、350〜699、700 m 以上
  D 車庫の近さ: 側線 (service=yard) まで 500 m 未満か
効いているとみなす決まり
  - 1 つの条件だけの割合の差に加えて、列車の数を同じ区分にそろえた中でも差が残るかを見る
  - 区分の中の数が 20 未満のときは割合を語らない
  - 割合の差が 10 ポイント未満なら「差は見えない」と書く
出力: 画面と tmp/.cache/never-open-crossings/compare.json
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/never-open-crossings"

BINS = {
    "trains": [(0, 200), (200, 400), (400, 600), (600, 800), (800, 9999)],
    "tracks": [(1, 2), (2, 3), (3, 4), (4, 99)],
    "station_m": [(0, 150), (150, 350), (350, 700), (700, 99999)],
    "yard_m": [(0, 500), (500, 999999)],
}


def bin_of(key, v):
    return next(b for b in BINS[key] if b[0] <= v < b[1])


def table(rows, key):
    n, o = Counter(), Counter()
    for r in rows:
        if r[key] is None:
            continue
        b = bin_of(key, r[key])
        n[b] += 1
        o[b] += r["open"]
    return {f"{b[0]}-{b[1]}": [o[b], n[b], round(100 * o[b] / n[b], 1)] for b in BINS[key] if n[b]}


def main():
    rows = list(csv.DictReader(open(CACHE / "crossings_geo.csv")))
    for r in rows:
        for k in ("peak_min", "trains", "tracks", "station_m", "yard_m"):
            r[k] = float(r[k]) if r[k] not in ("", None) else None
        r["open"] = r["peak_min"] >= 40
    named = [r for r in rows if r["how"] == "name"]
    out = {}
    for key, base in (("trains", rows), ("tracks", rows), ("station_m", named), ("yard_m", named)):
        out[key] = table(base, key)
        print(key, out[key])
    print("== 列車の数をそろえた中で")
    for lo, hi in BINS["trains"]:
        g = [r for r in rows if r["trains"] is not None and lo <= r["trains"] < hi]
        for key in ("tracks", "station_m", "yard_m"):
            gg = g if key == "tracks" else [r for r in g if r["how"] == "name"]
            out[f"{key}|{lo}"] = table(gg, key)
            print(lo, key, out[f"{key}|{lo}"])
    print("== 位置が name と line の両方で (駅の近さの確かめ)")
    print(table([r for r in rows if r["how"] in ("name", "line")], "station_m"))
    d = json.load(open(CACHE / "all_station_m.json"))
    c = Counter(bin_of("station_m", x) for x in d)
    print("全国の踏切の駅までの距離", {k: round(100 * v / len(d), 1) for k, v in sorted(c.items())}, "中央値", median(d))
    for lab, g in (("開かず", True), ("カルテのほか", False)):
        v = [r["station_m"] for r in named if r["open"] == g]
        print(lab, "駅まで 中央値", median(v), len(v))
    op = [r for r in rows if r["open"]]
    print("開かずの列車 中央値", median(r["trains"] for r in op if r["trains"]), "線路", Counter(r["tracks"] for r in op))
    # 線路 2 本で 600 本以上の列車が通るのに、開かずでない踏切。同じ列車の数で何が違うかの手がかり
    g = [r for r in rows if r["tracks"] == 2 and r["trains"] and 550 <= r["trains"] < 700]
    by = defaultdict(list)
    for r in g:
        by[r["operator"], r["line"]].append(r["peak_min"])
    for k, v in sorted(by.items(), key=lambda x: -len(x[1]))[:14]:
        print(k, len(v), "ピーク時の遮断 中央値", median(v), min(v), max(v))
    json.dump(out, open(CACHE / "compare.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
