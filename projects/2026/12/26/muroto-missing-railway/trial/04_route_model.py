"""途切れた区間に鉄道を通すと、トンネルがどれだけ要るかを標高から見積もる。

線路は海抜 15 m 前後をほぼ平らに走ると仮定し、地面が THR より高い所をトンネルと数える。
約 200 m 格子の上で「地上 1、トンネル k、海の上 6」の費用が最も小さい道筋を探す。
1 歩ごとに曲がれる角度を 1 段 (約 22 度) に限り、鉄道らしいゆるい曲線にする。k と THR は振って幅を見る。
同じ方法を、すでにある 海部-甲浦 と 奈半利-安芸 にあてはめ、OSM のトンネルの割合と比べる。
計画の線形そのものではない (公団の線形図は未入手)。途中の駅の位置は、2020 年の人口が集まる所に置いた仮の点。
"""
import json
import math
from heapq import heappop, heappush
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image

ROOT = Path(__file__).resolve().parents[6]
C = ROOT / "tmp/.cache/muroto-missing-railway"
Z, X0, X1, Y0, Y1 = 13, 7136, 7154, 3281, 3293
R = 12
H = np.full(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.nan, np.float32)
for x in range(X0, X1 + 1):
    for y in range(Y0, Y1 + 1):
        p = C / f"dem/{Z}_{x}_{y}.png"
        if p.exists() and p.stat().st_size:
            a = np.asarray(Image.open(p).convert("RGB")).astype(np.int64)
            v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            h = np.where(v == 2**23, np.nan, np.where(v > 2**23, v - 2**24, v) * 0.01)
            H[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = h
np.save(C / "dem.npy", H)
h, w = H.shape[0] // R, H.shape[1] // R
B = H[: h * R, : w * R].reshape(h, R, w, R).transpose(0, 2, 1, 3).reshape(h, w, -1)
land = np.isfinite(B).mean(-1) > 0.5
G = np.where(land, np.nanmedian(np.where(np.isfinite(B), B, 0), -1), np.nan)


def px(p):
    n = 256 * 2**Z
    y = math.asinh(math.tan(math.radians(p[1])))
    return (1 - y / math.pi) / 2 * n - Y0 * 256, (p[0] + 180) / 360 * n - X0 * 256


def lonlat(i, j):
    n = 256 * 2**Z
    x, y = (j + 0.5) * R + X0 * 256, (i + 0.5) * R + Y0 * 256
    return x / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))


CELL = 40075.0 * math.cos(math.radians(33.4)) / (256 * 2**Z) * R  # km


def snap(p):
    i, j = (int(v // R) for v in px(p))
    c = [(a, b) for a in range(i - 5, i + 6) for b in range(j - 5, j + 6) if land[a, b]]
    return min(c, key=lambda q: (q[0] - i) ** 2 + (q[1] - j) ** 2)


# 16 方向。向きの順に並べる。1 歩は約 400 m
NB = np.array([(0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (2, -1), (2, -2), (1, -2), (0, -2), (-1, -2), (-2, -2), (-2, -1), (-2, 0), (-2, 1), (-2, 2), (-1, 2)])


@njit
def solve(cost, si, sj, ti, tj, NB):
    h, w = cost.shape
    D = np.full((h, w, 16), 1e18)
    P = np.full((h, w, 16), -1, np.int64)
    q_ = [(0.0, -1, -1, -1)]
    q_.pop()
    for d in range(16):
        D[si, sj, d] = 0
        heappush(q_, (0.0, si, sj, d))
    while q_:
        c, i, j, d = heappop(q_)
        if c > D[i, j, d]:
            continue
        if abs(i - ti) <= 1 and abs(j - tj) <= 1:
            return P, i, j, d
        for t in (-1, 0, 1):
            e = (d + t) % 16
            a, b = i + NB[e, 0], j + NB[e, 1]
            if not (0 <= a < h and 0 <= b < w):
                continue
            l = math.hypot(NB[e, 0], NB[e, 1])
            m = 0.5 * cost[(i + a) // 2, (j + b) // 2] + 0.5 * cost[a, b]
            n = c + l * m
            if n < D[a, b, e]:
                D[a, b, e] = n
                P[a, b, e] = (i * w + j) * 16 + d
                heappush(q_, (n, a, b, e))
    return P, -1, -1, -1


def route(pts, k, thr):
    """駅の間を 1 つずつ解いてつなぐ。返り値は 点の列、長さ、トンネル、海、最長トンネル"""
    cost = np.where(~land, 6.0, np.where(np.nan_to_num(G) > thr, k, 1.0))
    line = []
    for a, b in zip(pts, pts[1:]):
        s, t = snap(a), snap(b)
        P, i, j, d = solve(cost, *s, *t, NB)
        o = [t, (i, j)]
        while P[i, j, d] >= 0:
            q = P[i, j, d]
            d, j, i = q % 16, (q // 16) % w, q // 16 // w
            o.append((i, j))
        line += o[::-1]
    L = T = S = longest = cur = 0
    # 元の細かい標高 (約 16 m) の上で測り直す
    for u, v in zip(line, line[1:]):
        l = math.hypot(u[0] - v[0], u[1] - v[1]) * CELL
        n = max(1, round(l / 0.02))
        for q in range(n if l else 0):
            f = (q + 0.5) / n
            z = H[int((u[0] + (v[0] - u[0]) * f + 0.5) * R), int((u[1] + (v[1] - u[1]) * f + 0.5) * R)]
            L += l / n
            if z > thr:
                T += l / n
                cur += l / n
                longest = max(longest, cur)
            else:
                cur = 0
                S += l / n * (not np.isfinite(z))
    return line, L, T, S, longest


ln = json.load(open(C / "lines.json"))
st = ln["stations"]


def along(line, thr):
    L = T = 0
    for a, b in zip(line, line[1:]):
        k = math.cos(math.radians(33.5))
        l = 111.2 * math.hypot((a[0] - b[0]) * k, a[1] - b[1])
        n = max(1, int(l / 0.02))
        for i in range(n):
            f = (i + 0.5) / n
            r, c = px((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            if 0 <= r < H.shape[0] and 0 <= c < H.shape[1]:
                z = H[int(r), int(c)]
                L += l / n
                T += l / n * (z > thr)
    return L, T


print("実際の線の上で、地面が THR より高い割合")
for name in ("海部甲浦", "安芸奈半利", "後免安芸"):
    print(name, [(thr, f"{(lambda q: q[1]/q[0])(along(ln[name], thr)):.0%}") for thr in (20, 25, 30, 40)])
STOPS = {"野根": (134.2718, 33.5083), "佐喜浜": (134.2047, 33.3991), "室戸": (134.1500, 33.2915), "吉良川": (134.0981, 33.3345), "羽根": (134.0500, 33.3730)}
print("モデル: 区間 k thr 長さ トンネル 海 最長トンネル")
keep = {}
CASES = {
    "検算 海部-甲浦": [st["海部"], st["宍喰"], st["甲浦"]],
    "検算 奈半利-安芸": [st["奈半利"], st["安芸"]],
    "甲浦-室戸": [st["甲浦"], STOPS["野根"], STOPS["佐喜浜"], STOPS["室戸"]],
    "室戸-奈半利": [STOPS["室戸"], STOPS["吉良川"], STOPS["羽根"], st["奈半利"]],
}
for k in (1.5, 2.5, 4):
    for thr in (20, 25, 30):
        for nm, pts in CASES.items():
            o, L, T, S, m = route(pts, k, thr)
            print(nm, k, thr, f"{L:.1f} km トンネル {T:.1f} ({T/L:.0%}) 海 {S:.1f} 最長 {m:.1f}")
            if (k, thr) == (1.5, 25):
                keep[nm] = [lonlat(*q) for q in o]
json.dump({"stops": STOPS, "routes": keep}, open(C / "model.json", "w"))
print("山越えの国道493号の最高地点", round(max(float(np.nan_to_num(H[int(px(p)[0]), int(px(p)[1])])) for p in ln["山越"]), 0), "m (道の点の地面)")
print("海岸の国道55号の最高地点", round(max(float(np.nan_to_num(H[int(px(p)[0]), int(px(p)[1])])) for p in ln["海岸"]), 0), "m")
