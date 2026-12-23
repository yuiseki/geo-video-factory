"""まっすぐ結んだ線の下の地面の高さ。長編の章で、遠回りの理由になっている山を見せるために使う。

  python3 trial/08_straight_profiles.py

入力: tmp/.cache/route-terrain/shinkansen_tracks.json (05_detours_nationwide.py)、国土地理院の標高タイル (z12、約 40 m の画素)
出力: tmp/.cache/shinkansen-detours/straight_profiles.json
      組ごとに、直線の長さ、地面のいちばん高い所 (高さ、起点からの km、経度と緯度)、
      標高 1000 m、2000 m を超える長さの合計、500 m ごとの (km, 高さ)。
「まっすぐ」は 2 つの駅を大圏で結んだ線で、国鉄や JR の計画の線ではない。
"""
import json
import math
import pathlib

import numpy as np

import terrain

REPO = terrain.REPO
SRC = REPO / "tmp/.cache/route-terrain/shinkansen_tracks.json"
OUT = REPO / "tmp/.cache/shinkansen-detours/straight_profiles.json"
PAIRS = [("北陸", "長野", "富山"), ("北陸", "高崎", "長野"), ("北陸", "高崎", "敦賀"), ("東海道", "東京", "名古屋"), ("東海道", "東京", "新大阪"),
         ("東海道", "名古屋", "京都"), ("上越", "高崎", "新潟"), ("東北", "東京", "新青森")]
STEP = 0.5  # km


def great_circle(a, b, n):
    """a から b まで、大圏の上に等しい間隔で n 個の点 (経度, 緯度)。"""
    def vec(p):
        lo, la = math.radians(p[0]), math.radians(p[1])
        return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    u, v = vec(a), vec(b)
    w = math.acos(float(np.clip(u @ v, -1, 1)))
    t = np.linspace(0, 1, n)[:, None]
    p = (np.sin((1 - t) * w) * u + np.sin(t * w) * v) / math.sin(w)
    return np.degrees(np.arctan2(p[:, 1], p[:, 0])), np.degrees(np.arcsin(p[:, 2]))


def main():
    tracks = json.loads(SRC.read_text(encoding="utf-8"))
    dem, out = terrain.Dem(12), {}
    for line, a, b in PAIRS:
        st = tracks[line]["stations"]
        pa, pb = st[a][:2], st[b][:2]
        km = terrain.dist(pa, pb) / 1000
        n = int(km / STEP) + 1
        lon, lat = great_circle(pa, pb, n)
        h = np.nan_to_num(np.array([dem.sample(x, y) for x, y in zip(lon, lat)]), nan=0.0)
        s = np.linspace(0, km, n)
        i = int(h.argmax())
        out[f"{a}〜{b}"] = {
            "line": line, "from": a, "to": b, "straight_km": round(km, 2), "track_km": round(abs(st[b][2] - st[a][2]), 2),
            "max_m": round(float(h[i])), "max_at_km": round(float(s[i]), 1), "max_lonlat": [round(float(lon[i]), 4), round(float(lat[i]), 4)],
            "above_1000_km": round(float((h > 1000).sum() * km / (n - 1)), 1), "above_2000_km": round(float((h > 2000).sum() * km / (n - 1)), 1),
            "profile": [[round(float(x), 2), round(float(y), 1), round(float(lo), 4), round(float(la), 4)] for x, y, lo, la in zip(s, h, lon, lat)],
        }
        r = out[f"{a}〜{b}"]
        print(f"{a}〜{b}: 直線 {km:.1f} km、線路 {r['track_km']:.1f} km、最高 {r['max_m']} m ({r['max_at_km']} km、{r['max_lonlat']})、"
              f"1000 m 超 {r['above_1000_km']} km、2000 m 超 {r['above_2000_km']} km")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT.relative_to(REPO))


if __name__ == "__main__":
    main()
