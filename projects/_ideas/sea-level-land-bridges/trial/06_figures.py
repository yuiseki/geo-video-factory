"""確認用の図 3 枚: つながる順番、4 段階の地図、津軽と対馬の海峡をいちばん浅い道で歩いた断面。

入力: 02 から 04 と同じ格子、trial/out/links.csv、trial/out/straits.json。出力: trial/out/{order,maps,sections}.png
断面の道: つながる深さより深いマスを避けた中で、いちばん短い道 (上下左右)。
帰属の争いがある島は、名前を出さず、色も分けない。
実行: 上限を付けて python3 -I 06_figures.py
"""
import importlib.util, json
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.colors import ListedColormap
from skimage.graph import MCP_Geometric

H = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('links', H / '02_links.py'); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
plt.rcParams.update({'font.family': 'Noto Sans CJK JP', 'font.size': 15, 'axes.spines.top': False, 'axes.spines.right': False})
SRC = '海底の地形: GEBCO Bathymetric Compilation Group 2026, The GEBCO_2026 Grid から計算。航海には使えません'
S = json.load(open(H / 'out/straits.json'))


def order():
    v = [('本州と九州 (関門海峡)', 12, '国の資料の航路の水深'), ('本州と四国', S['本州と四国 (瀬戸内海)']['4方向'], ''), ('九州と壱岐', 47, ''),
         ('北海道とサハリン、大陸', S['宗谷海峡']['4方向'], ''), ('本州と隠岐', 82, ''), ('九州と屋久島、種子島', 103, ''), ('九州と対馬', S['対馬海峡東水道 (九州と対馬)']['4方向'], ''),
         ('対馬と朝鮮半島', S['対馬海峡西水道 (対馬と朝鮮半島)']['4方向'], '論文では 約 130 m'), ('本州と北海道 (津軽海峡)', S['津軽海峡']['4方向'], '公的な資料では 約 140 m'),
         ('本州と佐渡島', 230, ''), ('本州と伊豆大島', 491, ''), ('北海道と奥尻島', 565, ''), ('台湾と宮古島、石垣島', 721, ''), ('九州と沖縄島', 780, '')]
    fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
    y = np.arange(len(v)); d = [a[1] for a in v]
    ax.barh(y, d, color=['#2f6f9f' if a <= 134 else '#b9c4cc' for a in d], height=.66)
    ax.axvspan(116, 134, color='#f5e2be', zorder=0, lw=0); ax.text(140, -.95, '氷河期の海面の下がり方 (研究の幅 116〜134 m)', color='#8a5a00', va='center')
    for i, (n, a, t) in enumerate(v): ax.text(max(a, 0) + (22 if 95 < a < 134 else 8), i, f'{a} m' + (f'  ({t})' if t else ''), va='center')
    ax.set_yticks(y, [a[0] for a in v]); ax.invert_yaxis(); ax.set_xlim(0, 900); ax.set_xlabel('海面を何 m 下げると、海の底を歩いてつながるか')
    ax.set_title('日本の島は、何 m でどことつながる？', loc='left', fontsize=24, pad=24); fig.text(.01, .01, SRC, fontsize=10, color='#666')
    fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(H / 'out/order.png'); plt.close(fig)


def maps(D):
    f = 4; h, w = D.shape[0] // f * f, D.shape[1] // f * f
    M = D[:h, :w].reshape(h // f, f, w // f, f); m = np.median(M.transpose(0, 2, 1, 3).reshape(h // f, w // f, -1), -1)
    fig, ax = plt.subplots(2, 2, figsize=(14, 14.6), dpi=90)
    T = [(20, '20 m 下げる: 本州、四国、九州が 1 つに'), (60, '60 m 下げる: 北海道が大陸の側とつながる'), (120, '120 m 下げる: 氷河期のころの目安。細い海が残る'), (137, '137 m 下げる: 津軽海峡もつながる')]
    Z = {60: ('宗谷海峡', 140.6, 143.6, 44.9, 46.9), 120: ('対馬海峡', 127.8, 130.8, 33.4, 35.8), 137: ('津軽海峡', 139.5, 141.7, 40.8, 42.2)}
    for a, (lv, t) in zip(ax.ravel(), T):
        k = np.where(m == 0, 2, np.where(m <= lv, 1, 0))
        a.imshow(k, cmap=ListedColormap(['#a9cbe0', '#e2b04a', '#5f7f4f']), vmin=0, vmax=2, extent=(L.W, L.W + w * L.RES, L.N - h * L.RES, L.N), aspect=1 / np.cos(np.radians(37)), interpolation='nearest')
        a.set_xlim(125, 147); a.set_ylim(29.5, 47.5); a.set_title(t, loc='left', fontsize=17); a.set_xticks([]); a.set_yticks([])
        for q in a.spines.values(): q.set_visible(False)
        if lv in Z:  # 細い所は、格子をそのまま拡大する
            n, x0, x1, y0, y1 = Z[lv]; r0, c0 = L.rc(x0, y1); r1, c1 = L.rc(x1, y0); d = D[r0:r1, c0:c1]
            b = a.inset_axes([.56, .03, .42, .36]); b.imshow(np.where(d == 0, 2, np.where(d <= lv, 1, 0)), cmap=ListedColormap(['#a9cbe0', '#e2b04a', '#5f7f4f']), vmin=0, vmax=2, extent=(x0, x1, y0, y1), aspect='auto', interpolation='nearest')
            b.set_xticks([]); b.set_yticks([]); b.set_title(n + 'を拡大', fontsize=13)
            for q in b.spines.values(): q.set_visible(True)
    fig.text(.02, .012, '緑: いまの陸  黄: 海の底が陸になった所  青: 海   ' + SRC, fontsize=12); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(H / 'out/maps.png'); plt.close(fig)


def sections(D):
    fig, ax = plt.subplots(2, 1, figsize=(16, 10), dpi=100)
    B = [('津軽海峡', (139.0, 143.0, 40.2, 42.4), (140.8, 40.5), (140.4, 42.0), '本州', '北海道', 140, '青函トンネルの所の水深 140 m (JR 北海道)'),
         ('対馬海峡西水道', (127.0, 131.0, 33.6, 36.5), (129.25, 34.25), (128.6, 35.5), '対馬', '朝鮮半島', 130, '論文の値 約 130 m')]
    for a, (n, (w, e, s, nn), p, q, A, C, off, tx) in zip(ax, B):
        r0, c0 = L.rc(w, nn); r1, c1 = L.rc(e, s); d = D[r0:r1, c0:c1]; sill = S[n + (' (対馬と朝鮮半島)' if '対馬' in n else '')]['4方向']
        la = 111.2 * L.RES; lo = la * np.cos(np.radians((s + nn) / 2))
        # いまの陸の上はほぼ無料にし、海の部分を短くする
        cost = np.where(d > sill, -1, np.where(d == 0, .02, 1.0)); g = MCP_Geometric(cost, fully_connected=False, sampling=(la, lo))
        cell = lambda t: (int((nn - t[1]) / L.RES), int((t[0] - w) / L.RES))
        g.find_costs([cell(p)], [cell(q)]); path = np.array(g.traceback(cell(q)))
        z = d[path[:, 0], path[:, 1]]; i = np.nonzero(z > 20)[0]; path, z = path[i[0] - 6:i[-1] + 7], z[i[0] - 6:i[-1] + 7]
        x = np.r_[0, np.cumsum(np.hypot(np.diff(path[:, 0]) * la, np.diff(path[:, 1]) * lo))]
        a.fill_between(x, -z.astype(float), -190, color='#8a7356', lw=0); a.fill_between(x, 0, -z.astype(float), color='#a9cbe0', lw=0)
        a.axhspan(-134, -116, color='#e0a030', alpha=.45, lw=0)
        j = z.argmax(); a.plot(x[j], -z[j], 'v', color='#b03020', ms=12); a.annotate(f'いちばん深い所 {sill} m', (x[j], -z[j]), (x[j] + x[-1] * .02, -168), color='#b03020')
        a.set_xlim(0, x[-1]); a.set_ylim(-190, 12); a.set_ylabel('いまの海面から (m)'); a.set_title(f'{n}を、いちばん浅い道で {A}から{C}へ歩く   {tx}', loc='left', fontsize=18)
        a.text(0, 4, A); a.text(x[-1], 4, C, ha='right'); print(n, '道の長さ km', round(float(x[-1]), 1), '118 m より深い所の長さ km', round(float((np.diff(x) * (z[1:] > 118)).sum()), 1), '134 m より深い', round(float((np.diff(x) * (z[1:] > 134)).sum()), 1))
    ax[1].set_xlabel('道のり (km)'); fig.text(.01, .008, '黄: 氷河期の海面の高さ (研究の幅)   ' + SRC, fontsize=11); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(H / 'out/sections.png'); plt.close(fig)


if __name__ == '__main__':
    order(); _, _, D = L.load(); maps(D); sections(D)
