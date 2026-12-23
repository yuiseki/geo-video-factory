"""確認用の図を描き、計算の速さを湖底で測った速さと比べる。01 と 02 のあとに実行する。

出力: trial/out/lake-lifetimes.png  湖ごとの「埋まるまでの年数」(諏訪湖と同じ割合で土砂が来たら)
      trial/out/depth-area.png      面積と最大の深さ
      trial/out/suwa-level.png      諏訪湖の水面を上げたときに水につかる範囲 (DEM5A、ズーム 15。湖につながる画素だけ)
      research/lakes.csv            図のもとになる表
"""
import csv, io, json, math, time, urllib.request, urllib.error
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
W = REPO / 'tmp/.cache/lake-suwa-depth'
OUT = HERE / 'out'
plt.rcParams['font.family'] = next(f.name for f in font_manager.fontManager.ttflist if 'Noto Sans CJK JP' in f.name)
# 成因は国土交通省「日本の主な湖沼」(理科年表 平成14年版、面積 4 km2 以上) のとおり。表に無い湖は灰色
CAUSE = {
    'カルデラ': '屈斜路湖 支笏湖 洞爺湖 十和田湖 田沢湖 摩周湖 阿寒湖 池田湖 芦ノ湖 倶多楽湖'.split(),
    '構造 (地面の動き)': '琵琶湖 猪苗代湖 諏訪湖 水月湖'.split(),
    '堰止': '中禅寺湖 桧原湖 印旛沼 山中湖 河口湖 大沼 本栖湖 野尻湖'.split(),
    '海跡': '霞ヶ浦 サロマ湖 中海 宍道湖 浜名湖 小川原湖 能取湖 風蓮湖 北浦 網走湖 厚岸湖 八郎潟調整池 十三湖 クッチャロ湖(大沼) 涛沸湖 久美浜湾 湖山池 塘路湖 外浪逆浦 温根沼 猪鼻湖 コムケ湖 阿蘇海 河北潟 東郷池'.split(),
}
COL = {'カルデラ': '#c8442f', '構造 (地面の動き)': '#2a6f97', '堰止': '#d99a2b', '海跡': '#8a8f3c', '表に無い': '#999999'}
# 湖底で測った堆積の速さ (mm/年)。出典は research/findings.md
MEASURED = {'諏訪湖': (10, 20), '琵琶湖': (1, 3), '霞ヶ浦': (1.5, 1.5), '猪苗代湖': (0.3, 1.0), '野尻湖': (0.2, 0.2), '水月湖': (0.7, 0.7)}
UNRELIABLE = {'倶多楽湖', '小沼', '外浪逆浦', '印旛沼', '八郎潟調整池', 'ペンケ沼', 'パンケ沼', '内沼', 'クッチャロ湖(小沼)', 'クッチャロ湖(大沼)', '菅湖', '久々子湖'}


def r2(v):
    return f'{float(f"{v:.2g}"):,.0f}'


def color(L):
    return COL[cause(L)]


def cause(L):
    return next((k for k, v in CAUSE.items() if L['name'] in v), '表に無い')


def legend(ax):
    ax.legend(handles=[plt.Line2D([], [], marker='s', ls='', color=c, label=k) for k, c in COL.items()], title='成因 (国土交通省の表)', loc='lower right')


def dem5a(x, y):
    p = REPO / f'tmp/.cache/gsi/dem5a_png/15/{x}/{y}.png'
    if not p.exists():
        try:
            data = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/dem5a_png/15/{x}/{y}.png', timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            data = b''
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); time.sleep(0.05)
    b = p.read_bytes()
    if not b:
        return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int64)
    r = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    return np.where(r == 2 ** 23, np.nan, np.where(r > 2 ** 23, r - 2 ** 24, r) * 0.01)


def main():
    LK = json.loads((W / 'lakes2.json').read_text())
    with open(HERE.parent / 'research/lakes.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow('湖,都道府県,測量年,面積km2,最大の深さm,平均の深さm,水の量km3,流域km2(湖を含む),年数の下限,年数の上限,備考'.split(','))
        for L in LK:
            g = lambda k, n: '' if L.get(k) is None else round(L[k], n)
            bad = L['name'] in UNRELIABLE or not L.get('years_fast_total')
            w.writerow([L['name'], L['pref'], L['survey'], L['area_gsi'], L['depth_gsi'], g('mean_depth', 1), g('volume_km3', 4), '' if bad else g('catch_total', 1),
                        '' if bad else float(f"{L['years_fast_total']:.2g}") if L.get('years_fast_total') else '', '' if bad else float(f"{L['years_slow_total']:.2g}") if L.get('years_slow_total') else '', '流域の計算を採らない' if bad else ''])
    print('深さと面積 (max/sqrt(A)、面積 1 km2 以上)')
    q = sorted([(L['depth_gsi'] / math.sqrt(L['area_gsi'] * 1e6), L['name'], L['area_gsi'], L['depth_gsi']) for L in LK if L['area_gsi'] and L['area_gsi'] >= 1])
    print('浅い', q[:8]); print('深い', q[-8:])
    print('諏訪湖の順位 (浅い方から)', [x[1] for x in q].index('諏訪湖') + 1, '/', len(q))
    sea = [L['name'] for L in LK if float(L['level'].split('（')[0]) < 1]
    print('水面の標高 1 m 未満', len(sea), '/', len(LK))
    for k in COL:
        d = sorted((L['depth_gsi'], L['name']) for L in LK if cause(L) == k)
        print(k, len(d), '最大の深さの中央値', d[len(d) // 2][0], '最も深い', d[-1], '最も浅い', d[0])
    print('深い順', [(L['name'], L['depth_gsi'], cause(L)) for L in sorted(LK, key=lambda L: -L['depth_gsi'])[:8]])
    print('計算の速さ (平均の深さ / 年数) と測った速さ mm/年')
    for n, m in MEASURED.items():
        L = next(x for x in LK if x['name'] == n)
        md = L.get('mean_depth') or L['volume_km3'] * 1e3 / L['area_gsi']
        print(' ', n, '平均の深さ', round(md, 1), '計算', round(md * 1e3 / L['years_slow_total'], 2), '-', round(md * 1e3 / L['years_fast_total'], 2), '測定', m)

    S = sorted([L for L in LK if L.get('years_fast_total') and L['name'] not in UNRELIABLE], key=lambda L: L['years_fast_total'])
    fig, ax = plt.subplots(figsize=(11, 13), dpi=100)
    for i, L in enumerate(S):
        ax.plot([L['years_fast_total'], L['years_slow_total']], [i, i], lw=7, color=color(L), solid_capstyle='round')
        ax.text(L['years_slow_total'] * 1.25, i, f"約 {r2(L['years_fast_total'])}〜{r2(L['years_slow_total'])} 年", va='center', fontsize=8, color='#444')
    ax.set_yticks(range(len(S)), [L['name'] for L in S], fontsize=9)
    ax.set_xscale('log'); ax.set_xlim(5, 3e7)
    ax.set_xlabel('埋まるまでの年数 (対数)'); ax.grid(axis='x', alpha=.3)
    ax.set_title('もしも、どの湖にも諏訪湖と同じ割合で土砂が来たら (予測ではなく、湖どうしの比べ方)\n沈降と浚渫は入れていない', fontsize=12)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    fig.text(.01, .005, '出典: 国土地理院 湖沼調査、地理院タイル (湖水深、標高) を加工。土砂の量は地質調査所の堆積の速さで合わせた', fontsize=8)
    legend(ax); fig.tight_layout(rect=(0, .015, 1, 1)); fig.savefig(OUT / 'lake-lifetimes.png'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 8), dpi=100)
    for L in LK:
        if L['area_gsi']:
            ax.scatter(L['area_gsi'], L['depth_gsi'], s=40, color=color(L))
            if L['depth_gsi'] > 90 or L['area_gsi'] > 60 or L['name'] in ('諏訪湖', '水月湖', '十三湖', 'ウトナイ湖', '伊豆沼'):
                ax.annotate(L['name'], (L['area_gsi'], L['depth_gsi']), xytext=(5, 5), textcoords='offset points', fontsize=9)
    ax.set_xscale('log'); ax.set_yscale('log'); ax.invert_yaxis()
    ax.set_xlabel('面積 km2 (対数)'); ax.set_ylabel('最大の深さ m (対数、下ほど深い)'); ax.grid(alpha=.3)
    ax.set_title('国土地理院が測った 80 の湖の、広さと深さ')
    legend(ax); fig.tight_layout(); fig.savefig(OUT / 'depth-area.png'); plt.close(fig)

    n = 2 ** 15
    X = lambda lon: (lon + 180) / 360 * n
    Y = lambda lat: (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x0, x1, y0, y1 = int(X(138.04)), int(X(138.18)), int(Y(36.09)), int(Y(35.98))
    g = np.vstack([np.hstack([dem5a(x, y) for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)])
    px = (40075.016686 / n / 256 * math.cos(math.radians(36.04))) ** 2
    c = (int((Y(36.0483) - y0) * 256), int((X(138.0836) - x0) * 256))
    print('湖心の DEM5A', g[c], '高島城の所', g[int((Y(36.0393) - y0) * 256), int((X(138.1122) - x0) * 256)])
    base = np.nan_to_num(g, nan=759.0)
    fig, ax = plt.subplots(figsize=(11, 10.5), dpi=100)
    gy, gx = np.gradient(ndi.gaussian_filter(base, 1.5))
    ax.imshow(np.clip(.75 - .12 * (gx + gy), 0, 1), cmap='gray', vmin=0, vmax=1)
    cols = {760: '#0b3c5d', 761: '#2a7fb0', 762: '#6fb6d9', 763: '#b5dcef'}
    done = np.zeros(g.shape, bool)
    for lv, col in cols.items():
        lab, _ = ndi.label(base < lv)
        m = lab == lab[c]
        area = m.sum() * px
        print('水面', lv, 'm ->', round(area, 1), 'km2')
        im = np.zeros(g.shape + (4,)); im[m & ~done] = matplotlib.colors.to_rgba(col, .8)
        ax.imshow(im); done |= m
        ax.plot([], [], 's', color=col, label=f'標高 {lv} m まで: {area:.1f} km2')
    ax.plot((X(138.1122) - x0) * 256, (Y(36.0393) - y0) * 256, 'r^', ms=11, label='高島城')
    ax.legend(loc='upper left', fontsize=11); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title('諏訪湖の水面を、いまの地形のまま上げると (江戸時代の湖の復元図ではない)')
    ax.set_xlabel('出典: 国土地理院 地理院タイル (標高タイル DEM5A) を加工')
    fig.tight_layout(); fig.savefig(OUT / 'suwa-level.png')
    print('== done ==')


if __name__ == '__main__':
    main()
