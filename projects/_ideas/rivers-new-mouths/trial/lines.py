"""OpenStreetMap の水路と駅を、使う川だけの小さな JSON にまとめる (置き場は gsi.CACHE、ODbL)。

前もって (hf の osm-japan-src の PBF から):
  osmium tags-filter japan.osm.pbf w/waterway w/natural=coastline -o ww.osm.pbf
  osmium export ww.osm.pbf -f geojsonseq -o ww.seq
  駅は大阪、新潟、東京の枠を osmium extract で切り、n/railway=station,halt で絞って <名前>.seq にする
"""
import json
from gsi import CACHE

WANT = {
    "yamato": ((135.40, 34.53, 135.70, 34.75), "長瀬川 玉串川 大和川 石川 平野川 第二寝屋川 寝屋川 大川 安治川 淀川 恩智川 吉田川"),
    "agano": ((139.0, 37.80, 139.25, 38.0), "通船川 阿賀野川 信濃川 栗ノ木川"),
    "ara": ((139.6, 35.6, 139.95, 35.85), "隅田川 荒川 中川"),
    "yahagi": ((136.9, 34.74, 137.2, 34.95), "矢作古川 矢作川"),
    "omono": ((139.98, 39.62, 140.18, 39.80), "旧雄物川 雄物川 秋田運河"),
    "akagawa": ((139.74, 38.78, 139.92, 38.96), "赤川 最上川 大山川 新井田川"),
    "tokachi": ((143.4, 42.64, 143.75, 42.80), "十勝川 浦幌十勝川 下頃辺川"),
    "kikuchi": ((130.48, 32.82, 130.62, 32.95), "菊池川 唐人川"),
    "kitakami": ((141.2, 38.38, 141.5, 38.65), "北上川 旧北上川 追波川"),
    "shinano": ((138.7, 37.5, 139.2, 38.0), "信濃川 大河津分水路 関屋分水路"),
    "yoshino": ((134.42, 34.05, 134.65, 34.18), "吉野川 旧吉野川 今切川"),
}
out = {k: {"lines": {}, "stations": []} for k in WANT}
for l in open(CACHE / "ww.seq", encoding="utf8"):
    if '"waterway"' not in l:
        continue
    f = json.loads(l.strip("\x1e\n"))
    n, g = f["properties"].get("name"), f["geometry"]
    if not n or g["type"] != "LineString":
        continue
    for k, (b, names) in WANT.items():
        if n in names.split() and any(b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3] for p in g["coordinates"]):
            out[k]["lines"].setdefault(n, []).append(g["coordinates"])
for k, s in (("yamato", "osaka"), ("agano", "niigata"), ("ara", "tokyo")):
    for l in open(CACHE / f"{s}.seq", encoding="utf8"):
        f = json.loads(l.strip("\x1e\n"))
        if f["properties"].get("railway") in ("station", "halt") and f["geometry"]["type"] == "Point":
            out[k]["stations"].append([f["properties"].get("name", ""), *f["geometry"]["coordinates"]])
json.dump(out, open(CACHE / "lines.json", "w"), ensure_ascii=False)
for k, v in out.items():
    print(k, {n: len(x) for n, x in v["lines"].items()}, len(v["stations"]))
