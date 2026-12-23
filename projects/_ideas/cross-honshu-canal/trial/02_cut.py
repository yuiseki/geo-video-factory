"""田邊朔郎の 1933 年の運河の形で、5 つの峠を同じ高さまで切り開くと、土は何 m3 になるか。

運河の形 (土木学会誌 19 巻 12 号、1933): 底幅 80 m、水深 10 m、法勾配 平均 1 割 (45 度)、いちばん高い水面は海抜 85 m (琵琶湖の水面)。
標高: 地理院タイル dem_png ズーム 14 (DEM10B)。4 画素ごとに平均して約 31 m の格子にする。無いタイルは 0.3 秒おきに取る。
方法: 1) 峠の両側の、海抜 85 m 以下の所をつなぐ道を、断面積の合計が小さくなるように選ぶ (MCP)。
      2) 道をならし (大きな船が曲がれるよう、約 1 km の移動平均)、線から離れるほど 45 度で上がる面で地形を切る。
      3) 切った高さ x 格子の面積を足す。水面より低い盛土と、閘門や堰は数えない。
検算: 新道野の答えを、田邊の切取総量 2 億 1,350 万 m3 と、最も深い所 175 m と比べる。
出力: trial/out/cuts.csv、trial/out/cut_lines.json、trial/out/profiles.json
実行: 01_passes.py と同じ囲みと --with で python -I .../02_cut.py
"""
import csv, importlib.util, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from skimage.graph import MCP_Geometric

HERE = Path(__file__).resolve().parent
src = (HERE / "01_passes.py").read_text().replace("\nmain()\n", "\n")
M = {"__file__": str(HERE / "01_passes.py")}
exec(compile(src, "01_passes.py", "exec"), M)
tile, xy, ll = M["tile"], M["xy"], M["ll"]

# 名前: (西, 南, 東, 北), 峠の位置, 両側の行き先 (水面 85 m 以下の所。lon, lat)
SITES = {
    "敦賀-琵琶湖 (新道野、深坂)": ((136.03, 35.49, 136.20, 35.68), (136.122, 35.577), (136.155, 35.505), (136.075, 35.635)),
    "加古川-由良川 (石生)": ((134.93, 35.02, 135.22, 35.32), (135.0618, 35.1502), (135.02, 35.09), (135.15, 35.27)),
    "桂川-由良川 (胡麻)": ((135.35, 34.97, 135.66, 35.37), (135.4532, 35.1996), (135.60, 35.00), (135.41, 35.33)),
    "揖斐川-琵琶湖 (関ケ原)": ((136.24, 35.28, 136.62, 35.44), (136.42, 35.36), (136.60, 35.36), (136.26, 35.34)),
    "市川-円山川 (生野)": ((134.68, 34.98, 134.90, 35.42), (134.7899, 35.1716), (134.76, 35.00), (134.83, 35.40)),
    "江合川-最上川 (堺田)": ((140.28, 38.55, 140.95, 38.85), (140.614, 38.7348), (140.93, 38.61), (140.32, 38.76)),
}
DEPTH, BOTTOM, F = 10.0, 80.0, 4
LEVELS = (85, 100, 130, 200, 260)  # いちばん高い水面
SMOOTH = (400, 1000)  # 線をならす長さ m


def mosaic(b):
    (x0, y0), (x1, y1) = xy(b[0], b[3], 14), xy(b[2], b[1], 14)
    x0, y0, x1, y1 = (int(v // 256) for v in (x0, y0, x1, y1))
    g = np.vstack([np.hstack([tile(x, y) for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)])
    g = np.nan_to_num(g, nan=0.0)
    g = g.reshape(g.shape[0] // F, F, g.shape[1] // F, F).mean((1, 3))
    return g, x0 * 256, y0 * 256


rows, lines, profs = [], {}, {}
for name, (b, ps, pa, pb) in SITES.items():
    h, ox, oy = mosaic(b)
    lat = (b[1] + b[3]) / 2
    cell = 156543.03392 * math.cos(math.radians(lat)) / 2 ** 14 * F

    def rc(p):
        x, y = xy(p[0], p[1], 14)
        r, c = int((y - oy) / F), int((x - ox) / F)
        w = 40  # まわり約 1.2 km でいちばん低い所
        s = h[max(0, r - w):r + w, max(0, c - w):c + w]
        i, j = np.unravel_index(s.argmin(), s.shape)
        return max(0, r - w) + i, max(0, c - w) + j

    A, B = rc(pa), rc(pb)
    for LEVEL in LEVELS:
        d = np.maximum(0, h - (LEVEL - DEPTH))
        mcp = MCP_Geometric(np.where(h > LEVEL, BOTTOM * d + d * d, 0) + 300.0)
        mcp.find_costs([A], [B])
        path = np.array(mcp.traceback(B), float)
        for smooth in SMOOTH:
            k = max(3, int(smooth / cell) | 1)
            sm = np.column_stack([ndi.uniform_filter1d(path[:, i], k, mode="nearest") for i in (0, 1)])
            hh = ndi.map_coordinates(h, sm.T, order=1)
            above = np.nonzero(hh > LEVEL)[0]
            if len(above) < 2:
                continue
            seg = sm[above[0]:above[-1] + 1]
            mask = np.ones(h.shape, bool)
            fine = np.vstack([np.linspace(seg[i], seg[i + 1], 4) for i in range(len(seg) - 1)])
            mask[np.round(fine[:, 0]).astype(int), np.round(fine[:, 1]).astype(int)] = False
            dist, (ir, ic) = ndi.distance_transform_edt(mask, return_indices=True)
            dist *= cell
            surf = (LEVEL - DEPTH) + np.maximum(0, dist - BOTTOM / 2)
            ends = np.zeros(h.shape, bool)  # 線の両端より外は切らない
            for e in {tuple(np.round(seg[0]).astype(int)), tuple(np.round(seg[-1]).astype(int))}:
                ends |= (ir == e[0]) & (ic == e[1])
            cut = np.where(ends, 0, np.maximum(0, h - surf))
            vol = cut.sum() * cell ** 2
            L = np.hypot(*np.diff(seg, axis=0).T).sum() * cell
            top = float(hh.max())
            edge = [bool((cut[q] > 0).any()) for q in (np.s_[0], np.s_[-1], np.s_[:, 0], np.s_[:, -1])]
            row = [name, LEVEL, smooth, round(top, 1), round(top - LEVEL + DEPTH, 1), round(L / 1000, 1), round(vol / 1e6, 1), round(cut.max()), any(edge)]
            rows.append(row)
            print(*row, flush=True)
            if LEVEL == 85 and smooth == 400:
                lines[name] = [[round(v, 5) for v in ll(c * F + ox, r * F + oy, 14)] for r, c in sm[::4]]
                s = np.r_[0, np.cumsum(np.hypot(*np.diff(sm, axis=0).T))] * cell / 1000
                j = int(np.argmax(hh))
                t = sm[min(j + 6, len(sm) - 1)] - sm[max(j - 6, 0)]
                t /= np.hypot(*t)
                off = np.arange(-600, 601, 20) / cell
                pts = np.array([sm[j][0] + off * -t[1], sm[j][1] + off * t[0]])
                profs[name] = {"km": [round(float(v), 2) for v in s[::4]], "h": [round(float(v), 1) for v in hh[::4]],
                               "cross": [round(float(v), 1) for v in ndi.map_coordinates(h, pts, order=1, mode="nearest")]}

with open(HERE / "out/cuts.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["峠", "最高水面m", "線をならす長さm", "線の最高点m", "掘る深さm(水底まで)", "掘る長さkm", "土量 百万m3", "法面まで含む最大の切取m", "枠からはみ出し"])
    w.writerows(rows)
(HERE / "out/cut_lines.json").write_text(json.dumps(lines, ensure_ascii=False) + "\n")
(HERE / "out/profiles.json").write_text(json.dumps(profs, ensure_ascii=False) + "\n")
