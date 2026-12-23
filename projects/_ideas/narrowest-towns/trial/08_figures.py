"""確認用の PNG を作る (1 枚 1 MB 以下)。01、04、05 のあとに、01 と同じ囲みで python3 08_figures.py
出力: trial/out/map.png、shapes.png、section.png、yui_photos.png、atami_photos.png、round_vs_thin.png
"""
import importlib.util, math, pickle, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); O = H/'out'; C = H.parents[3]/'tmp/.cache/narrowest-towns'
from gsitiles import mosaic
FP = fm.findfont('Noto Sans CJK JP'); plt.rcParams['font.family'] = 'Noto Sans CJK JP'
L = lambda n: pickle.load(open(C/f'local_{n}.pkl', 'rb'))
CR = '計算: 国勢調査 2020 (250 m マス、e-Stat)、地理院タイル (標高、建物の外形) を加工'
def shrink(p):
    im = Image.open(p).convert('RGB')
    if p.stat().st_size > 950_000: im = im.quantize(200, dither=Image.Dither.NONE)
    im.save(p, optimize=True); print(p.name, im.size, p.stat().st_size)

def built(name):
    o = L(name); b = np.unpackbits(o['built'])[:o['shape'][0]*o['shape'][1]].reshape(o['shape']); i, j = np.nonzero(b)
    x, y = j*5., i*5.; t = o['t']
    px = (t['path_lon']-o['bbox'][0])*o['mx']; py = (t['path_lat']-o['bbox'][1])*o['my']
    a = math.atan2(py[-1]-py[0], px[-1]-px[0]); c, s = math.cos(-a), math.sin(-a)
    X, Y = (x-px.mean())*c-(y-py.mean())*s, (x-px.mean())*s+(y-py.mean())*c
    return X/1000, Y/1000, o

def shapes():
    A = [('由比蒲原', '由比・蒲原 (静岡県)'), ('岬阪南', '岬町・阪南市の海ぞい (大阪府)'), ('松山北条', '松山市北条 (愛媛県)'), ('稚内', '稚内 (北海道)'), ('大竹和木', '大竹・和木 (広島県・山口県)'), ('室蘭登別', '室蘭・登別 (北海道)'), ('島原', '島原 (長崎県)'), ('日出', '日出 (大分県)'), ('熱海', '熱海 (静岡県)'), ('日立', '日立 (茨城県)'), ('別府', '別府 (大分県)')]
    D = [(built(n), t) for n, t in A]; K = 60; w = int(26*K); hs = [int((np.ptp(d[1])+.45)*K) for d, _ in D]   # 1 km = 60 画素
    im = Image.new('RGB', (w, sum(hs)+150), 'white'); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(FP, z); y = 110
    d.text((20, 10), '細長い街の形を、同じ縮尺と向きで並べる (塗った所が、建物の続く範囲)', 'black', F(32))
    d.line((20, 80, 20+5*K, 80), 'black', 5); d.text((30+5*K, 66), '5 km (端から端を横向きに回した)', 'black', F(22))
    for ((X, Y, o), t), h in zip(D, hs):
        g = np.zeros((h, w), np.float32); np.add.at(g, (np.clip(((Y.max()-Y+.2)*K).astype(int), 0, h-1), np.clip(((X-X.min())*K+20).astype(int), 0, w-1)), 1)
        k = np.clip(g/(1000/K/5)**2, 0, 1)[..., None]*(g[..., None] > 0); col = np.array([217, 72, 15] if t.startswith('由比') else [52, 73, 94])
        im.paste(Image.fromarray((255*(1-k)+col*k).astype('uint8')), (0, y))
        d.text((w-20, y+h//2), f"{t}\n{o['t']['pop']:,} 人、長さ {o['t']['L']:.1f} km\n建物で測った幅 {o['WB']:.0f} m", 'black', F(22), anchor='rm', align='right'); y += h
    d.text((10, y+10), CR, 'black', F(16)); im.save(O/'shapes.png'); shrink(O/'shapes.png')

def natmap():
    s = importlib.util.spec_from_file_location('t', H/'03_robust.py'); M = importlib.util.module_from_spec(s); s.loader.exec_module(M)
    ts = pickle.load(open(C/'towns_d1000.pkl', 'rb')); dem = M.T.Dem(); d = M.T.load_cells(); k = d['pop'] >= 5
    fig, ax = plt.subplots(figsize=(12, 12.5)); ax.set_facecolor('#eef3f6')
    ax.scatter(d['c'][k]/320+122, d['r'][k]/480+20, s=.03, c='#b8bcc0', linewidths=0)
    S = [t for t in ts if t['pop'] >= 1e4 and t['L'] >= 2]
    for t in S: t['s2'] = M.sides(t, dem, 2000)[0]
    S = sorted((t for t in S if t['s2'] >= .5), key=lambda t: -t['ratio'])
    for i, t in enumerate(S, 1): ax.scatter(t['lon'], t['lat'], s=t['ratio']*14, c='#d9480f' if i == 1 else '#1c7ed6', alpha=.75, zorder=3)
    lab = {1: '由比・蒲原', 2: '岬・阪南', 3: '松山市北条', 4: '稚内', 5: '大竹・和木', 6: '室蘭・登別', 7: '日立', 8: '島原', 9: '糸魚川', 10: '玉野'}
    for i, t in enumerate(S[:10], 1):
        nm = {('茨城県日立市'): '日立'}.get(t['muni'][0][0], lab[i]); dx, dy = {1: (.5, -1.1), 2: (.2, -1.3), 3: (-1.2, -1.6), 5: (-1.5, 1.2), 10: (.2, 1.6), 8: (-2.2, .4), 4: (-6, -.6)}.get(i, (.6, .5))
        ax.annotate(f"{i} {nm}\n長さ÷幅 {t['ratio']:.1f}", (t['lon'], t['lat']), (t['lon']+dx, t['lat']+dy), fontsize=13, arrowprops=dict(arrowstyle='-', color='#444'))
        print(i, t['muni'][:3], round(t['ratio'], 1), t['pop'])
    ax.set_xlim(128, 146.5); ax.set_ylim(30, 46); ax.set_aspect(1/math.cos(math.radians(37))); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f'海と山にはさまれた、1 万人以上の街 {len(S)} か所 (円の大きさは 長さ÷幅)', fontsize=17); ax.text(.01, .008, CR+'。左右 2 km に海と山がある所が半分以上の街', fontsize=9, transform=ax.transAxes)
    fig.savefig(O/'map.png', dpi=95, bbox_inches='tight'); plt.close(fig); shrink(O/'map.png')

def section():
    s = pickle.load(open(C/'sections.pkl', 'rb')); W = [('由比', '人が住む範囲', '静岡市 由比 (人が住む範囲)'), ('須磨', '全体', '神戸市 須磨と塩屋の間'), ('別府大分', '全体', '別府市と大分市の間')]
    fig, axs = plt.subplots(3, 1, figsize=(13, 13), sharex=True)
    for ax, (n, z, t) in zip(axs, W):
        p = min((q for q in s[n]['spots'] if q['zone'] == z), key=lambda q: q['w']); x = np.arange(-150, 700, 5); h = p['prof']
        ax.fill_between(x, 0, np.where(np.isnan(h), 0, np.maximum(h, 0)), color='#b9a37e'); ax.fill_between(x, -6, 0, where=x <= 0, color='#74a9cf'); ax.fill_between(x, -6, 0, where=x >= 0, color='#b9a37e')
        ax.axvspan(0, p['w'], color='#d9480f', alpha=.18); ax.text(p['w']/2, 118, f"{p['w']:.0f} m", ha='center', fontsize=20, color='#b03a06')
        g = {}
        for c in p['cross']:
            k = '東名高速道路' if c['hw'] == 'motorway' else '国道'+(c['ref'] or '').split(';')[0]+'号' if c['hw'] == 'trunk' else {'山陽本線': 'JR 山陽本線', 'JR日豊本線': 'JR 日豊本線', '東海道本線': 'JR 東海道本線'}.get(c['name'], c['name']) if c['rw'] else None
            if k: g.setdefault(k, []).append(c['d'])
        for i, (k, v) in enumerate(sorted(g.items(), key=lambda kv: np.mean(kv[1]))):
            m = np.mean(v); ax.annotate(k, (m, 6), (m+15*i-20, 45+24*i), fontsize=13, arrowprops=dict(arrowstyle='->'))
        ax.set_ylim(-6, 135); ax.set_xlim(-100, 400); ax.set_title(t, fontsize=16, loc='left'); ax.set_ylabel('標高 (m)', fontsize=12); ax.grid(alpha=.3); print(n, z, p['w'], g)
    axs[-1].set_xlabel('海岸線からの距離 (m)。帯の色の所が、海から山の裾まで', fontsize=13)
    fig.text(.01, .005, '標高: 地理院タイル (DEM5A) を加工。道と線路: © OpenStreetMap contributors。縦と横はほぼ同じ縮尺', fontsize=10)
    fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(O/'section.png', dpi=95); plt.close(fig); shrink(O/'section.png')

def photos(name, bb, z, layers, title, bar):
    ims = []
    for l, cap in layers:
        im, f = mosaic(l, bb, z)
        if l == 'ort_old10': im = ImageOps.autocontrast(im.convert('L'), 1).convert('RGB')
        ims.append((im, cap))
    w, h = ims[0][0].size; o = Image.new('RGB', (w*2+10, h+90), 'white'); d = ImageDraw.Draw(o); F = lambda s: ImageFont.truetype(FP, s, index=0)
    for i, (im, cap) in enumerate(ims):
        o.paste(im, (i*(w+10), 50)); d.text((i*(w+10)+10, 10), f'{title} {cap}', 'black', F(24))
    mpp = 156543.03*math.cos(math.radians(bb[1]))/2**z; d.line((20, h+30, 20+bar/mpp, h+30), 'white', 6); d.text((22, h-6), f'{bar} m', 'white', F(22))
    d.text((10, h+56), '出典: 国土地理院 地理院タイル (空中写真 1961〜1969 年、全国最新写真) を並べて加工', 'black', F(18))
    if o.size[0] > 1500: o = o.resize((1500, int(o.size[1]*1500/o.size[0])), Image.LANCZOS)
    o.save(O/f'{name}.png'); shrink(O/f'{name}.png')

if __name__ == '__main__':
    ly = [('ort_old10', '1961〜1969 年'), ('seamlessphoto', 'いま')]
    natmap(); shapes(); section()
    photos('yui_photos', (138.545, 35.083, 138.567, 35.107), 15, ly, '由比', 500)
    photos('atami_photos', (139.0705, 35.0855, 139.0860, 35.1035), 16, ly, '熱海', 200)
    photos('hitachi_photos', (140.610, 36.535, 140.665, 36.575), 14, ly, '日立', 1000)
