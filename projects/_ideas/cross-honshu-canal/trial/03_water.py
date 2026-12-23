"""閘門に使う水と、峠の上へ自然に流れて来る水を比べる。

閘室の大きさ: 田邊朔郎 (1933) の幅 21 m、長さ 220 m、1 段の昇降 14.5 m。1 日 18 隻は 1963 年の計画の「1 日の往復船舶の最大限」(滋賀県立公文書館)。
水の数え方: 船が 1 隻、海から峠へ上がり、反対の海へ下りると、峠の水を両側へ閘室 1 杯ずつ、合わせて 2 杯使う。
  続けて来る船が同じ水を使い回す工夫 (交互の通航、節水槽) は入れていない。逆に、門の漏れと蒸発も入れていない。
流域: tmp/.cache/watershed-japan/main_e_z10.npz の標高 (約 125 m) で、窪地を埋めてから 8 方向へ水を流す。
  石生の峠のまわり 4 km で、海抜 85 m 以上を通る川へ流れ込む面積の、いちばん大きいものを南北それぞれで取る。
実行: 01_passes.py と同じ囲みと --with で python -I .../03_water.py
"""
import heapq, math
from pathlib import Path
import numpy as np


ROOT = Path(__file__).resolve().parents[4]
LOCK = 21 * 220 * 14.5
print(f"閘室 1 杯 {LOCK:,.0f} m3、1 隻 {2*LOCK:,.0f} m3")
for n in (1, 18, 36):
    print(f"  1 日 {n} 隻: {2*LOCK*n/1e6:.2f} 百万 m3 = 毎秒 {2*LOCK*n/86400:.1f} m3 = 琵琶湖の水面 {2*LOCK*n/670e6*1000:.1f} mm")

d = np.load(ROOT / "tmp/.cache/watershed-japan/main_e_z10.npz")
dem = d["dem"]
ox, oy = d["origin"] * 256
N = 256 * 2 ** 10


def rc(lon, lat):
    return (int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N) - oy, int((lon + 180) / 360 * N) - ox)


r0, c0 = rc(134.55, 35.65)
r1, c1 = rc(135.65, 34.65)
h = np.where(np.isnan(dem[r0:r1, c0:c1]), -10, dem[r0:r1, c0:c1]).astype(np.float64)


def flow(h):
    H, W = h.shape
    done = np.zeros(h.shape, bool)
    par = np.full(h.size, -1, np.int64)
    order = []
    q = []
    for r in range(H):
        for c in range(W):
            if h[r, c] <= -5 or r in (0, H - 1) or c in (0, W - 1):
                done[r, c] = True
                heapq.heappush(q, (h[r, c], r, c))
    while q:
        z, r, c = heapq.heappop(q)
        order.append(r * W + c)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                i, j = r + a, c + b
                if 0 <= i < H and 0 <= j < W and not done[i, j]:
                    done[i, j] = True
                    par[i * W + j] = r * W + c
                    heapq.heappush(q, (max(z, h[i, j]), i, j))
    return np.array(order), par


order, par = flow(h)
cell = (156543.03392 * math.cos(math.radians(35.15)) / 2 ** 10) ** 2 / 1e6
acc = np.full(h.size, cell)
for k in order[::-1]:
    if par[k] >= 0:
        acc[par[k]] += acc[k]
acc = acc.reshape(h.shape)
pr, pc = rc(135.0618, 35.1502)
pr, pc = pr - r0, pc - c0
km = math.sqrt(cell)
for R in (2, 4, 6):
    k = int(R / km)
    a = acc[pr - k:pr + k + 1, pc - k:pc + k + 1]
    z = h[pr - k:pr + k + 1, pc - k:pc + k + 1]
    for lv in (85, 95):
        i = np.argmax(np.where(z >= lv, a, 0))
        i, j = np.unravel_index(i, a.shape)
        x, y = (pc - k + j + c0 + ox + .5) / N * 360 - 180, pr - k + i + r0 + oy + .5
        print(f"石生から {R} km 以内、海抜 {lv} m 以上でいちばん大きい川の流域 {a[i, j]:.0f} km2 ({x:.3f}, {math.degrees(math.atan(math.sinh(math.pi*(1-2*y/N)))):.3f}) 標高 {z[i, j]:.0f} m")
# 検算: 加古川の河口に近い所
k = rc(134.82, 34.75)
print("検算 加古川の下流 (高砂の近く) の流域", round(float(acc[k[0]-r0-25:k[0]-r0+40, k[1]-c0-25:k[1]-c0+25].max())), "km2 (公表 1,730)")

# 石生の頂上 (水面 85 m) に自然に流し込める川は、いちばん大きくても佐治川などの約 173 から 223 km2。
# 国包 (加古川の下流) の平均渇水 毎秒 7.4 m3、平均低水 12.8 m3、10 年に 1 回の渇水 4.7 m3 (昭和 46 から令和 4 年、加古川水系の河川整備基本方針の新旧対照) を、面積の割合で割り当てる。
# 国包の流域は水系全体の 1,730 km2 より少し小さいので、この割り当ては少し小さめに出る。水面 95 m 以上なら 127 km2。
for a in (127, 173, 223):
    print(f"流域 {a} km2:", "、".join(f"{n} 毎秒 {q*a/1730:.2f} m3 で 1 日 {q*a/1730*86400/(2*LOCK):.1f} 隻" for n, q in (("平均低水", 12.8), ("平均渇水", 7.4), ("10 年に 1 回の渇水", 4.7))))
print(f"瀬田川の平均 毎秒 138.5 m3 に対する 18 隻分 {2*LOCK*18/86400/138.5*100:.0f} %、渇水 毎秒 60.9 m3 に対して {2*LOCK*18/86400/60.9*100:.0f} %")
