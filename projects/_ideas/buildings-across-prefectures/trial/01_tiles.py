"""県境の線が通るズーム 16 の最適化ベクトルタイル (国土地理院) を、1 本の接続で順に取る。

全体の順: 01 (取得)、02 (数える。gsi と osm)、03 (線を N03 と照合)、05 (組と名前と標本)、04 (目で見る画)、06 (集計とずらし検算)、08 (漏れの 40 点)、
07 と 09 (候補を登記所備付地図の筆と照合)、10 と 12 (境から 80 m 以内を筆で数え直し、画で見る)、11 (公開してよい画)。law_text.py は条文を読む道具。
置き場: C = tmp/.cache/buildings-across-prefectures
入力: borders.pkl (roadless-prefecture-borders の trial/01_borders.py が作る。国土数値情報 N03 2021-01-01 の県境の線)
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I 01_tiles.py <borders.pkl> <C>
出典: 国土地理院 最適化ベクトルタイル (地理院タイル、出典を書けば使える)。
"""
import http.client
import math
import pathlib
import pickle
import sys
import time

import numpy as np
import shapely

Z, N = 16, 2 ** 16
C = pathlib.Path(sys.argv[2])
D = C / "bv16"
D.mkdir(parents=True, exist_ok=True)
pairs = pickle.load(open(sys.argv[1], "rb"))["pairs"]
pickle.dump({k: (v["line"], v["km"]) for k, v in pairs.items() if v["km"] > 0}, open(C / "lines.pkl", "wb"))
S = set()
for k, v in pairs.items():
    g = v["line"]
    if g.is_empty or v["km"] == 0:
        continue
    # 40 m おきに点を打ち、30 m のずれも見込んで、点と上下左右 30 m のタイルを取る
    c = shapely.get_coordinates(shapely.segmentize(g, 40 / 111000))
    for dx, dy in ((0, 0), (3e-4, 0), (-3e-4, 0), (0, 3e-4), (0, -3e-4)):
        x = (c[:, 0] + dx + 180) / 360 * N
        y = (1 - np.arcsinh(np.tan(np.radians(c[:, 1] + dy))) / math.pi) / 2 * N
        S |= set(zip(x.astype(int).tolist(), y.astype(int).tolist()))
print("タイル", len(S), flush=True)
con, t0, got = None, time.time(), 0
for i, (x, y) in enumerate(sorted(S)):
    p = D / f"{x}_{y}.pbf"
    if p.exists():
        continue
    for k in range(6):
        try:
            con = con or http.client.HTTPSConnection("cyberjapandata.gsi.go.jp", timeout=40)
            con.request("GET", f"/xyz/optimal_bvmap-v1/{Z}/{x}/{y}.pbf")
            r = con.getresponse()
            b = r.read()
            if r.status == 404:
                b = b""
            elif r.status != 200:
                raise OSError(r.status)
            break
        except (OSError, http.client.HTTPException) as e:
            print(x, y, repr(e), flush=True)
            con = None
            time.sleep(3 * (k + 1))
    else:
        raise SystemExit("6 回続けて取れなかった")
    q = p.with_suffix(".tmp")
    q.write_bytes(b)
    q.rename(p)
    got += 1
    time.sleep(.01)
    if got % 1000 == 0:
        print(i, got, round(time.time() - t0), "秒", flush=True)
print("== done ==", got)
