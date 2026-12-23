"""Put every station on its line's own track, then measure every pair again.

なぜ: 05_detours_nationwide.py は、駅を「OSM の駅の点から 800 m 以内で、その路線からたどれる標準軌の頂点のうち、
      いちばん近いもの」に置く。その頂点が本線でなく、本線の先で分かれて戻ってくる線 (福島の山形新幹線へのホーム、
      盛岡の秋田新幹線へのホーム、名古屋の側線) の上にあると、最初の駅からの線路の距離が、行って戻る分だけ長く出る。
      すると、その駅から先の区間の線路の長さが短く出て、倍率が 1 を下回る (福島〜白石蔵王 0.88 など)。
方法: 05 が書いた shinkansen_tracks.json の、端の駅から端の駅までの線 (200 m ごとの点と、最初の駅からの km) を使う。
      途中の駅は、05 が選んだ頂点を、この線のいちばん近い所へ垂直に下ろす。下ろした点の位置と km を、その駅の位置と km にする。
      両端の駅は、線の端そのものなので変えない。
      線路の長さ = km の差。まっすぐの長さ = 下ろした点どうしの大圏の距離。全部の組を、この同じ定義で測り直す。
確かめること: 倍率が 1 を下回る組が無いこと (線路がまっすぐより短いことは無い)。
入力: REPO/tmp/.cache/route-terrain/shinkansen_tracks.json、shinkansen_detours.json (05 の出力。書き換えない)
出力: 標準出力と REPO/tmp/.cache/shinkansen-detours/detours_on_track.json、tracks_on_track.json (05 の出力と同じ形)
使い方: systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 09_station_on_track.py
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from terrain import REPO, dist  # noqa: E402

SRC = REPO / "tmp/.cache/route-terrain"
OUT = REPO / "tmp/.cache/shinkansen-detours"
old_tracks = json.loads((SRC / "shinkansen_tracks.json").read_text(encoding="utf-8"))
old = json.loads((SRC / "shinkansen_detours.json").read_text(encoding="utf-8"))


def drop(p, line):
    """点 p を、折れ線 line ([経度, 緯度, km] の列) のいちばん近い所へ下ろす。(経度, 緯度, km, 動かした m) を返す。"""
    best = None
    for a, b in zip(line, line[1:]):
        k = math.cos(math.radians((a[1] + b[1]) / 2))  # 経度の 1 度を、緯度の 1 度と同じ長さにそろえる
        ax, ay, bx, by, px, py = a[0] * k, a[1], b[0] * k, b[1], p[0] * k, p[1]
        den = (bx - ax) ** 2 + (by - ay) ** 2
        f = 0.0 if den == 0 else min(1.0, max(0.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / den))
        q = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        d = dist(p[:2], q)
        if best is None or d < best[3]:
            best = (q[0], q[1], a[2] + (b[2] - a[2]) * f, d)
    return best


tracks, pairs, lines = {}, [], {}
for name, t in old_tracks.items():
    order = list(t["stations"])
    first, last = t["stations"][order[0]], t["stations"][order[-1]]
    line = [first] + [q for q in t["track"] if first[2] < q[2] < last[2]] + [last]
    st = {}
    for n in order:
        x, y, km = t["stations"][n]
        if n in (order[0], order[-1]):
            st[n] = [x, y, km]
            continue
        qx, qy, qkm, moved = drop((x, y), line)
        st[n] = [round(qx, 5), round(qy, 5), round(qkm, 3)]
        if abs(qkm - km) > 0.3:
            print(f"{name} {n}: 05 の km {km:.2f} → 線の上の km {qkm:.2f} ({qkm - km:+.2f} km)。05 の頂点は線から {moved:.0f} m")
    tracks[name] = {"stations": st, "track": t["track"]}
    lines[name] = {"stations": order, "km": {n: st[n][2] for n in order}, "broken": []}
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            track, straight = st[b][2] - st[a][2], dist(st[a][:2], st[b][:2]) / 1000
            pairs.append({"line": name, "from": a, "to": b, "track_km": track, "straight_km": straight,
                          "extra_km": track - straight, "ratio": track / straight, "hops": order.index(b) - i})

was = {(r["line"], r["from"], r["to"]): r for r in old["pairs"]}
print(f"組の数 {len(pairs)} (05 は {len(was)})")
below = [r for r in pairs if r["ratio"] < 1]
print("倍率が 1 を下回る組:", [(r["line"], r["from"], r["to"], round(r["ratio"], 4)) for r in below] or "なし")
assert not below, "線路がまっすぐより短い組が残っている"

ends = [r for r in pairs if r["from"] == lines[r["line"]]["stations"][0] and r["to"] == lines[r["line"]]["stations"][-1]]
print("路線の端から端まで (05 と同じはず)")
for r in ends:
    o = was[(r["line"], r["from"], r["to"])]
    print(f"  {r['line']}: 線路 {r['track_km']:.1f} km、直線 {r['straight_km']:.1f} km、{r['ratio']:.3f} 倍 (05 は {o['ratio']:.3f} 倍)")
print(f"  合計: 線路 {sum(r['track_km'] for r in ends):.1f} km、直線より +{sum(r['extra_km'] for r in ends):.1f} km")

adj = [r for r in pairs if r["hops"] == 1 and r["line"] != "西九州"]
ratios = sorted(r["ratio"] for r in adj)
median = ratios[len(ratios) // 2] if len(ratios) % 2 else (ratios[len(ratios) // 2 - 1] + ratios[len(ratios) // 2]) / 2
print(f"隣り合う駅 {len(adj)} 組 (西九州を除く 7 路線): 中央値 {median:.4f}、最小 {ratios[0]:.4f}、"
      f"1.05 倍未満 {sum(r < 1.05 for r in ratios)} 組、1.2 倍以上 {sum(r >= 1.2 for r in ratios)} 組")
for r in sorted(adj, key=lambda r: -r["ratio"])[:6]:
    print(f"  {r['line']} {r['from']}〜{r['to']}: 線路 {r['track_km']:.1f} km、直線 {r['straight_km']:.1f} km、{r['ratio']:.3f} 倍")
for r in sorted(adj, key=lambda r: r["ratio"])[:4]:
    print(f"  小さい方 {r['line']} {r['from']}〜{r['to']}: {r['ratio']:.4f} 倍")

print("05 から倍率が 0.005 以上変わった組の数:", sum(abs(r["ratio"] - was[(r["line"], r["from"], r["to"])]["ratio"]) >= 0.005 for r in pairs))
far = sorted((r for r in pairs if r["straight_km"] >= 50), key=lambda r: -r["ratio"])[:3]
print("直線 50 km 以上で倍率の大きい組:", [(r["line"], r["from"], r["to"], round(r["ratio"], 3)) for r in far])
for line, a, b in (("東海道", "東京", "新大阪"), ("東海道", "東京", "名古屋"), ("東海道", "名古屋", "京都"), ("東海道", "東京", "三島"),
                   ("東北", "東京", "八戸"), ("東北", "東京", "新青森"), ("北陸", "高崎", "長野"), ("北陸", "長野", "富山"), ("北陸", "上田", "富山"),
                   ("北陸", "高崎", "敦賀"), ("上越", "高崎", "新潟"), ("山陽", "新下関", "小倉"), ("北海道", "奥津軽いまべつ", "木古内"),
                   ("北陸", "安中榛名", "軽井沢"), ("北陸", "高崎", "安中榛名")):
    r = next(r for r in pairs if (r["line"], r["from"], r["to"]) == (line, a, b))
    o = was[(line, a, b)]
    print(f"  {line} {a}〜{b}: 線路 {r['track_km']:.1f} km (05 は {o['track_km']:.1f})、直線 {r['straight_km']:.1f} km (05 は {o['straight_km']:.1f})、"
          f"{r['ratio']:.3f} 倍 (05 は {o['ratio']:.3f})")

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "detours_on_track.json").write_text(json.dumps({"pairs": pairs, "lines": lines}, ensure_ascii=False), encoding="utf-8")
(OUT / "tracks_on_track.json").write_text(json.dumps(tracks, ensure_ascii=False), encoding="utf-8")
