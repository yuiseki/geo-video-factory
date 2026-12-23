"""図を 3 種類書く (trial/out/)。map.png 全国の地図、profile.png 標高の断面、air_*.png 昔と今の空中写真。
使い方: 11_figs.py   先に 05_tally.py と 06_today.py。写真は国土地理院の地理院タイル (gazo1 = 1974〜1978 年、seamlessphoto = 最新)。"""
import importlib
import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
M = importlib.import_module('07_miss')
C, OUT = M.C, Path(__file__).parent / 'out'
FP = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font_manager.fontManager.addfont(FP)
plt.rcParams['font.family'] = font_manager.FontProperties(fname=FP).get_name()
OLD, NEW, INK = '#d9541e', '#1f6fd6', '#222222'
CRED = '出典: 国土地理院 (地理院タイル、標高タイル)、© OpenStreetMap contributors、国土交通省 道路メンテナンス年報。加工して作成'
S = pickle.load(open(C / 'today.pkl', 'rb'))
F = [r for r in S if r['grade'] == 'A' and r['judge'] != '外す']
PREF = pickle.load(open(C / 'pref.pkl', 'rb'))


def thin(q, d=None):    # 断面: (距離 m, 標高 m) の 2 列
    a = np.asarray(q, float)
    return a if a.shape[1] == 2 else a.T


def country():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120, facecolor='#f4f1ea')
    ax.set_position([0, 0, 1, 1]); ax.axis('off')
    for g in PREF.values():
        for p in getattr(g, 'geoms', [g]):
            if p.area > .002:
                x, y = p.simplify(.01).exterior.xy
                ax.fill(x, y, fc='#dcd6c8', ec='#ffffff', lw=.6)
    for r in F:
        ax.scatter(*r['pts'][0][:2], s=30 + r['drop'] * 1.1, c=OLD, ec='white', lw=.8, zorder=3)
    off = {'松姫峠': (2.0, -1.3), '安房峠': (-3.2, 1.9), '地芳峠': (1.3, -2.1), '細尾峠': (4.0, -.3), '高見峠': (.8, -2.0), '鬼首峠': (4.6, .2), '久七峠': (-4.4, -.6), '瞽女が峠': (-3.6, .9)}
    for r in F:
        if r['name'] in off:
            x, y = r['pts'][0][:2]; a, b = off[r['name']]
            ax.annotate(f"{r['name']} {r['drop']:.0f} m 低く", (x, y), (x + a, y + b), fontsize=17, color=INK, ha='center', arrowprops=dict(arrowstyle='-', color=INK, lw=1))
    ax.set_xlim(118.5, 152); ax.set_ylim(29.8, 46.1); ax.set_aspect(1.24, adjustable='datalim')
    ax.text(.03, .93, f'トンネルに役目を譲った国道の峠 {len(F)}', transform=ax.transAxes, fontsize=34, color=INK, va='top')
    ax.text(.03, .845, '名前と道と完成年度が機械でつながり、地図で見て残った峠\n数え落としがあるので「少なくとも」の数。円が大きいほど、道の最高地点が低くなった', transform=ax.transAxes, fontsize=17, color=INK, va='top')
    ax.text(.985, .02, CRED + '\n奄美大島の 1 か所は枠の外', transform=ax.transAxes, fontsize=11, color=INK, ha='right')
    fig.savefig(OUT / 'map.png'); plt.close(fig)


def profile():
    pick = ['安房峠', '松姫峠', '地芳峠', '高見峠', '久七峠', '石榑峠']
    fig, axs = plt.subplots(2, 3, figsize=(16, 9), dpi=120, facecolor='#f4f1ea')
    fig.subplots_adjust(left=.05, right=.985, top=.83, bottom=.11, hspace=.42, wspace=.17)
    for ax, n in zip(axs.flat, pick):
        r = next(x for x in F if x['name'] == n)
        o, w = thin(r['po']), thin(r['pn'])
        ax.set_facecolor('#f4f1ea')
        ax.plot(o[:, 0] / 1000, o[:, 1], c=OLD, lw=3.5)
        ax.plot(w[:, 0] / 1000, w[:, 1], c=NEW, lw=5)
        ax.set_xlim(0, 17.5); m = r['newtop']; ax.set_ylim(min(o[:, 1].min(), w[:, 1].min()) - 60, min(o[:, 1].min(), w[:, 1].min()) + 720)
        ax.set_title(f"{n} (国道 {r['no']} 号)  {r['L']/1000:.1f} → {r['Lnew']/1000:.1f} km", fontsize=18, color=INK, loc='left')
        ax.text(.98, .93, f"最高 {r['top']:.0f} → {r['newtop']:.0f} m\nカーブ {r['curves']} → {r['ncurves']}", transform=ax.transAxes, ha='right', va='top', fontsize=15, color=INK)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        ax.tick_params(labelsize=12)
    fig.text(.05, .93, '峠を越える道と、トンネルの道', fontsize=32, color=INK)
    fig.text(.56, .94, '橙 旧道', fontsize=22, color=OLD); fig.text(.66, .94, '青 いまの国道', fontsize=22, color=NEW)
    fig.text(.985, .02, '横は道のり (km)、縦は標高 (m)。縦の幅は 6 つとも同じ。長さと高さは地図からの計算で、公式の値と少し違う\n' + CRED, fontsize=11, color=INK, ha='right')
    fig.savefig(OUT / 'profile.png'); plt.close(fig)


def air(name, lon, lat, z, year, note):
    W, H, ft = 930, 900, ImageFont.truetype(FP, 34)
    X, Y = M.px(lon, lat, z)
    im = Image.new('RGB', (1920, 1080), '#f4f1ea')
    for k, (lay, ext, cap) in enumerate([('gazo1', 'jpg', '1974〜1978 年'), ('seamlessphoto', 'jpg', '最新の写真')]):
        q = Image.new('RGB', (W, H), 'white')
        for i in range(int((X - W / 2) // 256), int((X + W / 2) // 256) + 1):
            for j in range(int((Y - H / 2) // 256), int((Y + H / 2) // 256) + 1):
                p = M.REPO / f'tmp/.cache/gsi/{lay}/{z}/{i}/{j}.{ext}'
                if not p.exists():
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(M.urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{lay}/{z}/{i}/{j}.{ext}', timeout=60).read()); M.time.sleep(.05)
                q.paste(Image.open(p).convert('RGB'), (int(i * 256 - X + W / 2), int(j * 256 - Y + H / 2)))
        im.paste(q, (20 + k * 950, 90))
        ImageDraw.Draw(im).text((24 + k * 950, 30), cap + ('' if k else f'  {name}'), font=ft, fill=INK)
    d = ImageDraw.Draw(im)
    d.text((24, 1000), note, font=ImageFont.truetype(FP, 26), fill=INK)
    d.text((24, 1042), '出典: 国土地理院 地理院タイル (空中写真 gazo1、全国最新写真)', font=ImageFont.truetype(FP, 20), fill=INK)
    im.convert('P', palette=Image.ADAPTIVE, colors=32).save(OUT / f'air_{year}.png', optimize=True)


if __name__ == '__main__':
    country(); profile()
    r = next(x for x in F if x['name'] == '椎坂峠')
    print('椎坂', r['new'][0][:2], r['new'][-1][:2], r['pts'][0][:2])
    for n, tag in (('椎坂峠', 'shiisaka'), ('久七峠', 'kyushichi')):
        r = next(x for x in F if x['name'] == n)
        t = r['new'][0]
        air(f'{n}のトンネルの口', t[0], t[1], 16, tag, f"{r['tname']}は {r['tyear']} 年度の完成。左の写真には、まだトンネルの道が無い")
