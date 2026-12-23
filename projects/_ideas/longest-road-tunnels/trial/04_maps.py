"""確認用の PNG を trial/out に描く (手順は 01_tunnels.py の冒頭)。
背景は国土地理院の地理院タイル (陰影起伏図、淡色地図、全国最新写真)、道は OpenStreetMap (ODbL)。
"""
import csv
import importlib.util
import json
import math
import time
import urllib.error
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
C = REPO / 'tmp/.cache/longest-road-tunnels'
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
for f in font_manager.findSystemFonts():
    if 'NotoSansCJK-Regular' in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Noto Sans CJK JP', 'font.size': 13, 'axes.spines.top': False, 'axes.spines.right': False})
RED, BLUE, GREEN, GREY = '#d1341f', '#1f6fb5', '#2f8f4e', '#777777'
P = json.load(open(C / 'passes.json'))


def tile(layer, z, x, y, ext):
    p = REPO / f'tmp/.cache/gsi/{layer}/{z}/{x}/{y}.{ext}'
    if not p.exists():
        try:
            q = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}', headers={'User-Agent': 'geo-video-factory/1.0'})
            b = urllib.request.urlopen(q, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            b = b''
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
        time.sleep(0.05)
    return Image.open(p).convert('RGB') if p.stat().st_size else Image.new('RGB', (256, 256), 'white')


def px(lon, lat, z):
    n = 2 ** z * 256
    return (lon / 360 + 0.5) * n, (0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)) * n


def base(ax, box, layer, z, ext='png', alpha=1.0):
    """box = 西南東北。画素の座標で敷く"""
    x0, y0 = px(box[0], box[3], z)
    x1, y1 = px(box[2], box[1], z)
    a, b, c, d = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    im = Image.new('RGB', ((c - a + 1) * 256, (d - b + 1) * 256))
    for i in range(a, c + 1):
        for j in range(b, d + 1):
            im.paste(tile(layer, z, i, j, ext), ((i - a) * 256, (j - b) * 256))
    ax.imshow(im, extent=(a * 256, (c + 1) * 256, (d + 1) * 256, b * 256), alpha=alpha)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    m = 156543.03 * math.cos(math.radians((box[1] + box[3]) / 2)) / 2 ** z
    return lambda q: px(q[0], q[1], z), m


def halo(ax, x, y, t, c='k', **k):
    ax.text(x, y, t, color=c, bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.5), **k)


def draw(ax, f, r, c, lw=3):
    q = [f(p) for p in r['xy']]
    x, y = zip(*q)
    ax.plot(x, y, c='white', lw=lw + 2.5, solid_capstyle='round')
    ax.plot(x, y, c=c, lw=lw, solid_capstyle='round')
    t = np.array(r['t'])
    ax.plot(np.where(t, x, np.nan), np.where(t, y, np.nan), c='white', lw=lw * .35, ls=(0, (2, 2)))


def m1_japan():
    fig, ax = plt.subplots(figsize=(13, 13))
    f, _ = base(ax, (128.5, 30.8, 146.2, 45.7), 'blank', 6, alpha=.8)
    kind = {'山手トンネル': GREY, '東京湾': BLUE}
    seen = []
    pts = []
    for x in csv.DictReader(open(C / 'osm_tunnels.csv')):
        L = float(x['length'] or 0)
        if L < 3000 or '建設中' in x['name'] or '未施工' in x['name'] or not (x['ref'] or x['name'] == '栗子トンネル') or '避難坑' in x['name']:
            continue
        p = f(((float(x['x1']) + float(x['x2'])) / 2, (float(x['y1']) + float(x['y2'])) / 2))
        if any(math.dist(p, q) < 6 for q in seen):
            continue
        seen.append(p)
        pts.append((L, p, x['name']))
    for L, p, n in sorted(pts):
        c = BLUE if 'アクアライン' in n else (GREY if any(k in n for k in ('山手', '外環', '横浜', '高速', '名古屋第二', '創成川', '大和川')) else RED)
        ax.scatter(*p, s=(L / 1000) ** 2 * 3.2, c=c, alpha=.75, ec='white', lw=.8)
    lab = {'山手トンネル': ('山手 18.2 km', 45, 40), '関越トンネル': ('関越 11.1 km', -190, -40), '飛驒トンネル': ('飛騨 10.7 km', -210, -110), '栗子トンネル': ('栗子 9.0 km', 40, -20),
           '恵那山トンネル': ('恵那山 8.6 km', -120, 130), '雁坂トンネル': ('雁坂 6.6 km', 90, 5), '肥後トンネル': ('肥後 6.3 km', -110, 40), '寒風山トンネル': ('寒風山 5.4 km', -10, 95)}
    for L, p, n in pts:
        if n in lab:
            t, dx, dy = lab.pop(n)
            ax.annotate(t, p, (p[0] + dx, p[1] + dy), arrowprops=dict(arrowstyle='-', color='k', lw=.8), bbox=dict(fc='white', ec='none', alpha=.85, pad=1.5), fontsize=14)
    ax.set_title(f'長さ 3 km 以上の道路トンネル (赤=おもに山、灰=都市の地下、青=海の下。上下線は 1 つ、{len(seen)} か所)', fontsize=14)
    fig.text(.13, .1, '出典: OpenStreetMap contributors (ODbL)、地理院タイル (白地図)。奄美と沖縄は枠の外', fontsize=10)
    fig.savefig(OUT / '01_japan.png', dpi=100, bbox_inches='tight')
    print('japan', len(seen))


def m2_profiles():
    ids = ['kuriko', 'kanetsu', 'hida', 'ena', 'abo', 'kanpu', 'sasago', 'kakuto']
    fig, axs = plt.subplots(4, 2, figsize=(15, 17))
    cols = ['#8a5a2b', GREEN, RED]
    for ax, i in zip(axs.flat, ids):
        rs = [r for r in P[i]['routes'] if '冬の道' not in r['name'] and '神坂' not in r['name'] and not (i == 'sasago' and '高速道路の線' in r['name'])]
        for r, c in zip(rs, cols if len(rs) == 3 else [cols[0], RED]):
            d, h, t = np.array(r['d']) / 1000, np.array(r['h']), np.array(r['t'])
            ax.plot(d, h, c=c, lw=2, label=f"{r['name']} {r['km']:.1f} km、最高 {r['top']:.0f} m")
            ax.plot(np.where(t, d, np.nan), np.where(t, h, np.nan), c=c, lw=6, alpha=.35)
        ax.set_title(P[i]['title'], loc='left', fontsize=14)
        ax.set_xlabel('道のり (km)')
        ax.set_ylabel('標高 (m)')
        ax.set_ylim(0, 1900)
        ax.set_xlim(0, 62)
        ax.legend(fontsize=10, frameon=False, loc='upper right')
    fig.suptitle('同じ 2 点の間の、前の道と後の道の断面 (太い帯=トンネル、縦と横の目盛りは全部同じ)', fontsize=16, y=.995)
    fig.text(.02, .002, '出典: 道は OpenStreetMap contributors (ODbL、2026-08-31)、標高は国土地理院 DEM5A と DEM10B。トンネルの中は両口を直線で結んだ', fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / '02_profiles.png', dpi=80)


def m3_kuriko():
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(15, 13), height_ratios=[2.2, 1])
    f, m = base(ax, (140.15, 37.80, 140.38, 37.92), 'hillshademap', 13)
    rs = P['kuriko']['routes']
    for r, c in zip(rs, ('#8a5a2b', GREEN, RED)):
        draw(ax, f, r, c)
        d, h, t = np.array(r['d']) / 1000, np.array(r['h']), np.array(r['t'])
        bx.plot(d, h, c=c, lw=2.5, label=f"{r['name']} ({r['year']} 年) {r['km']:.1f} km、最高 {r['top']:.0f} m")
        bx.plot(np.where(t, d, np.nan), np.where(t, h, np.nan), c=c, lw=9, alpha=.35)
    for q, t, c in (((140.272, 37.8665), '1881 年と 1937 年 約 880 m', '#8a5a2b'), ((140.283, 37.8215), '1966 年 約 620 m', GREEN), ((140.292, 37.845), '2017 年 約 390〜440 m', RED), ((140.358, 37.826), '福島側', 'k'), ((140.155, 37.899), '米沢側', 'k')):
        halo(ax, *f(q), t, c, fontsize=15)
    x, y = f((140.155, 37.805))
    ax.plot([x, x + 5000 / m], [y, y], c='k', lw=4)
    halo(ax, x, y - 14, '5 km', fontsize=13)
    ax.set_title('福島と米沢の間の道は、掘り直すたびに低くなった (点線=トンネル)', fontsize=17, loc='left')
    bx.legend(frameon=False, fontsize=12)
    bx.set_xlabel('福島側からの道のり (km)')
    bx.set_ylabel('標高 (m)')
    bx.set_ylim(200, 1050)
    fig.text(.05, .005, '出典: 地理院タイル (陰影起伏図)、国土地理院の標高、OpenStreetMap contributors (ODbL)。初代と二代目は福島側の口がほぼ同じなので 1 本の線で描いた', fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / '03_kuriko.png', dpi=80)


def m4_kanetsu():
    sp = importlib.util.spec_from_file_location('o', HERE / '02_osm.py')
    O = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(O)
    n, w = O.opl(C / 'ext/kanrail.osm.pbf')
    fig, ax = plt.subplots(figsize=(13, 14))
    f, m = base(ax, (138.74, 36.67, 139.06, 36.96), 'hillshademap', 12)
    draw(ax, f, P['kanetsu']['routes'][0], '#8a5a2b')
    draw(ax, f, P['kanetsu']['routes'][1], RED)
    for wid, c in ((180762056, '#5b3fa0'), (24399161, '#5b3fa0'), (401841253, BLUE)):
        ns = next(q for i, t, q in w if i == wid)
        x, y = zip(*[f(n[a]) for a in ns if a in n])
        ax.plot(x, y, c='white', lw=5)
        ax.plot(x, y, c=c, lw=2.5)
    for q, t, c in (((138.79, 36.775), '国道17号 三国峠\n51.9 km 最高 1,081 m', '#8a5a2b'), ((138.80, 36.822), '関越トンネル 11.1 km (1985)', RED), ((138.93, 36.862), '清水トンネル 9.7 km (1931)', '#5b3fa0'),
                    ((138.945, 36.822), '新清水トンネル 13.5 km (1967)', '#5b3fa0'), ((138.755, 36.905), '大清水トンネル 22.2 km (新幹線)', BLUE), ((138.955, 36.896), '清水峠 1,438 m\n国道291号は車が通れない', 'k'), ((138.985, 36.683), '月夜野', 'k'), ((138.80, 36.947), '湯沢', 'k')):
        halo(ax, *f(q), t, c, fontsize=14)
    ax.plot(*f((138.947577, 36.894392)), '^k', ms=10)
    x, y = f((138.75, 36.68))
    ax.plot([x, x + 5000 / m], [y, y], c='k', lw=4)
    halo(ax, x, y - 6, '5 km', fontsize=13)
    ax.set_title('上越国境: 道路と鉄道のトンネルは、谷川岳のまわりの同じ狭い範囲に集まる', fontsize=16)
    fig.text(.13, .1, '出典: 地理院タイル (陰影起伏図)、OpenStreetMap contributors (ODbL)、標高は国土地理院', fontsize=10)
    fig.savefig(OUT / '04_kanetsu.png', dpi=80, bbox_inches='tight')


def m5_record():
    # (年, 長さ m, 名前)。findings.md の「1 位の移り変わり」と同じ
    R = [(1876, 207, ''), (1881, 876, '栗子山 876 m'), (1958, 3461, '関門 3,461 m'), (1975, 8489, '恵那山 8,489 m'), (1985, 10926, '関越 10,926 m'), (2015, 18200, '山手 18.2 km')]
    fig, ax = plt.subplots(figsize=(15, 8))
    x = [r[0] for r in R] + [2026]
    y = [r[1] / 1000 for r in R] + [18.2]
    ax.step(x, y, where='post', c=RED, lw=3)
    for a, b, t in R:
        if t:
            ax.annotate(t, (a, b / 1000), (a - 1, b / 1000 + .5), ha='right' if a > 1900 else 'left', fontsize=14)
    ax.annotate('少なくとも 1949 年までの 68 年、1 位は栗子峠', (1915, .9), (1886, 4), arrowprops=dict(arrowstyle='->'), fontsize=15)
    ax.set_ylabel('長さ (km)')
    ax.set_title('日本でいちばん長い道路トンネルの長さ (一般の車が通る道。工事や電力会社の専用の道は除く)', fontsize=15, loc='left')
    fig.tight_layout()
    fig.savefig(OUT / '05_record.png', dpi=80)


def m6_old():
    S = [('栗子山の旧道 (福島側の口のあたり)', (140.2712, 37.8607)), ('安房峠 (旧道は夏だけ通れる)', (137.5840, 36.1942)), ('旧寒風山隧道の南口 (町道への入口)', (133.2664, 33.7999)),
         ('三国トンネル 群馬側 (旧と新が並ぶ)', (138.8272, 36.7614)), ('天生峠 (夏だけ通れる)', (136.9634, 36.2578)), ('清水峠 (国道291号、車は通れない)', (138.9476, 36.8944))]
    fig, axs = plt.subplots(2, 3, figsize=(17, 12))
    for ax, (t, (x, y)) in zip(axs.flat, S):
        dx = .0045
        f, m = base(ax, (x - dx, y - dx * .82, x + dx, y + dx * .82), 'seamlessphoto', 17, 'jpg')
        ax.plot(*f((x, y)), 'o', mfc='none', mec='yellow', ms=26, mew=2)
        a, b = f((x - dx * .93, y - dx * .74))
        ax.plot([a, a + 200 / m], [b, b], c='white', lw=4)
        ax.text(a, b - 12, '200 m', color='white')
        ax.set_title(t, fontsize=14)
    fig.text(.02, .005, '出典: 地理院タイル (全国最新写真 シームレス)', fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / '06_old_passes.png', dpi=80)


for g in (m1_japan, m2_profiles, m3_kuriko, m4_kanetsu, m5_record, m6_old):
    g()
