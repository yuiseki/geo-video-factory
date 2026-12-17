"""Chapter 0, the 30-second opening (opening.md), made the way the other chapters are. One shot file and its voice.

    <pipeline venv python> cowrite/section_ch00.py prep    # pictures under work/ch00/img (photo crops, sign, maps)
    <pipeline venv python> cowrite/section_ch00.py maps    # only the map steps
    python cowrite/section_ch00.py [name]                  # shots/<name>.json and out/<name>/<name>_voice.wav (ch00)

The story and beats are those of the first opening (opening/compose.py, 1280x720, composed in OpenCV); here it is the
renderer at 1920x1080, 30 fps, with overlays and the credit bar, like cowrite/section_ch01.py:

1. Photo (fragments 001-002): Higa4's CC0 photo of the slope, then the sign in it, then the frontal photo of the same
   sign quoted from Monumento (ryota_n, photos.md). Blue sidelines mark the quoted words: first 「現在でも富士山を」
   and 「望むことができる坂」, then the note pasted beside the text, 「最近まで地上から富士山が見える坂でした」.
   The lines are measured on the original photo from the ink (pixels darker than 110), not by eye; see SIGN_* below.
   The pictures are full-screen panels stacked in time (each fades in over the one before), the lines baked into a
   copy of the same picture. The place name is a tag above the panels, so it does not blink when a picture changes.
2. Eye view from the top of the slope (003-005), live 3D: the buildings that hide Fuji (work/sightline greedy_removal,
   the same 82 as chapter 1) start sunk into the ground, so Fuji is in view; on 004 they grow back in 8 waves, the 5
   that matter most (the first of greedy_removal) last, and the wall closes; on 005 they turn see-through.
3. Maps (006-007): the viewshed maps of the thumbnail (thumbnail/simple_map.py, work/viewshed and
   work/viewshed-terrain) made at 1920x1080 with their labels, laid on the ground as image overlays and filmed from
   straight above. Pink, the ground from which Fuji's summit is in sight, spreads in a circle from the slope (the
   renderer's circle transition: the plain map, then the map without buildings), then a second circle replaces it with
   the map with buildings. Every pixel is one of the computed maps; only the circle moves. No building, shadow or far
   terrain is drawn on the maps (opacity 0, reveal radius 0).
4. Eye view again (008): the hiding buildings stand in red, and the question.

Colours: red = the buildings that hide Fuji (they turn red with the closing question, glow keys),
pink = ground with a view of the summit, yellow = the Fujimi slopes (the dot of Nippori Fujimizaka on the map),
blue = sidelines of quoted words.
"""
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_late import BLUE, COMMONS, P, RED, VOICE, panel, sb, shot, tag, timeline, write  # noqa: E402

IMG = 'work/ch00/img'
SLOPE = 'assets/commons/Nippori-Fujimi-zaka_(Nishi-Nippori,_Arakawa)_01.jpg'
MON = 'assets/quote/monumento-15878/original.jpeg'
HIGA4 = COMMONS[SLOPE]
MON_CREDIT = '標識の写真: ryota_n「富士見坂」Monumento、2023 年 3 月 (monumen.to/spots/15878) より引用'
MAP_CREDIT = '地図: 地理院タイル (水部)、OpenStreetMap (鉄道)、色の範囲は地形と PLATEAU からの計算図'
PLACE = '日暮里富士見坂 (荒川区西日暮里)'

# The panel picture box of a full-screen panel (renderer drawPanel at full expansion): 48 px left and right, 92 px
# top (the caption band), 68 px bottom (the credit). Pictures made at exactly this size fill it, 1:1.
BOX_W, BOX_H, BOX_X, BOX_Y = 1824, 920, 48, 92

# ---- the sign, in the pixels of the Monumento photo (1213x809), measured from the ink (darker than 110)
# 「現在でも富士山を」: column ink x 443-476, the 8 glyphs y 405-698 (after 「る地名のなかで、」); the next column starts
#   at x 501, so the line runs in the gap on its right, at x 484.
# 「望むことができる坂」: column ink x 384-416, 望 starts at y 101, 坂 ends at y 433 (である。 follow, not quoted);
#   gap to the next column x 417-441, line at x 425.
# 「最近まで地上から富士山が見える坂でした」: the note pasted on the sign, column ink x 362-377, 最 starts at y 380 (after
#   「都心にいくつかある富士見坂のうち、」), た ends at y 686 (。 at 689-693). On its right only 6 px are left before the
#   next column (x 384), so the line runs in the gap on its left (the strip's other column ends at x 349): x 356.
SIGN_TEXT = [(484, 405, 698), (425, 101, 433)]      # reading order: the right column first
SIGN_NOTE = [(356, 380, 686)]
# the views of the sign: (x0, y0, x1, y1) in the photo, fitted to the height of the panel, on the right of the screen
SIGN_AREA = (764, 1814)                             # x range in the panel picture (screen x 812-1862)
VIEW_TEXT = (90, 710)                               # y range; x centred on the two columns
VIEW_NOTE = (360, 710)
CX_TEXT, CX_NOTE = 430, 400
LINE_W = 9


# ---------------------------------------------------------------- prep: pictures (pipeline venv: PIL, numpy, scipy)
def prep():
    from PIL import Image, ImageDraw, ImageFilter
    d = P / IMG
    d.mkdir(parents=True, exist_ok=True)
    photo = Image.open(P / SLOPE).convert('RGB')

    def fill(box, name):
        photo.crop(box).resize((BOX_W, BOX_H), Image.LANCZOS).save(d / name, quality=93)

    # the whole slope (the boards with others' pictures stay small), and the sign in the same photo
    fill((0, 450, 4032, 450 + round(4032 * BOX_H / BOX_W)), 'slope.jpg')
    h = round(1732 * BOX_H / BOX_W)
    fill((2300, 1460 - h // 2, 4032, 1460 - h // 2 + h), 'sign01.jpg')

    mon = Image.open(P / MON).convert('RGB')
    back = mon.resize((BOX_W, round(BOX_W * mon.height / mon.width)), Image.LANCZOS)
    back = back.crop((0, (back.height - BOX_H) // 2, BOX_W, (back.height - BOX_H) // 2 + BOX_H))
    back = Image.eval(back.filter(ImageFilter.GaussianBlur(18)), lambda v: int(v * 0.28))
    a0, a1 = SIGN_AREA

    def view(yr, cx, lines, name):
        """The sign from y yr[0] to yr[1] filling the panel height on the right; lines [(x, y0, y1)] in photo pixels."""
        s = BOX_H / (yr[1] - yr[0])
        w = (a1 - a0) / s
        x0 = cx - w / 2
        crop = mon.crop((round(x0), yr[0], round(x0 + w), yr[1])).resize((a1 - a0, BOX_H), Image.LANCZOS)
        crop = crop.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
        img = back.copy()
        img.paste(crop, (a0, 0))
        dr = ImageDraw.Draw(img)
        for x, y0, y1 in lines:
            y0, y1 = max(y0, yr[0]), min(y1, yr[1])
            if y1 <= y0:
                continue
            sx = a0 + (x - x0) * s
            dr.line([(sx, (y0 - yr[0]) * s), (sx, (y1 - yr[0]) * s)], fill=BLUE, width=LINE_W)
        img.save(d / name, quality=93)

    view(VIEW_TEXT, CX_TEXT, [], 'text-0.jpg')
    view(VIEW_TEXT, CX_TEXT, SIGN_TEXT, 'text-1.jpg')
    view(VIEW_NOTE, CX_NOTE, SIGN_TEXT, 'note-0.jpg')
    view(VIEW_NOTE, CX_NOTE, SIGN_TEXT + SIGN_NOTE, 'note-1.jpg')
    maps()


MAP_W, MAP_H = 1920, 1080
MAP_AREA = (139.70, 35.685, 139.86, 35.785)    # the bbox of thumbnail mapB (28 PLATEAU++ boxes, all computed)


def map_frame():
    """Where simple_map.py puts the map (the bbox fitted into MAP_W x MAP_H, centred, fractional zoom): the image's
    [w, s, e, n] and the MapLibre camera (512 px tiles: one zoom less than simple_map's 256 px zoom)."""
    def wpx(lon, lat):
        la = math.radians(lat)
        return (lon + 180) / 360, (1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2

    def lonlat(x, y):
        return x * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y))))

    w, s, e, n = MAP_AREA
    x0, y0 = wpx(w, n)
    x1, y1 = wpx(e, s)
    z = math.log2(min(MAP_W / (x1 - x0), MAP_H / (y1 - y0)) / 256)
    k = 256 * 2 ** z
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lo0, la1 = lonlat(cx - MAP_W / 2 / k, cy - MAP_H / 2 / k)
    lo1, la0 = lonlat(cx + MAP_W / 2 / k, cy + MAP_H / 2 / k)
    bbox = [round(v, 6) for v in (lo0, la0, lo1, la1)]
    cam = {'center': [round(v, 6) for v in lonlat(cx, cy)], 'zoom': round(z - 1, 4), 'pitch': 0, 'bearing': 0}
    return bbox, cam


def maps():
    """The three viewshed maps with the labels baked in, at 1920x1080 (out/thumbnail/map-op-*.png from
    thumbnail/simple_map.py --bbox=MAP_AREA --size=1920x1080, run before this). The renderer lays them on the map at
    map_frame()'s bbox and opens one over the other with its circle transition."""
    import numpy as np
    from PIL import Image
    sys.path.insert(0, str(P / 'thumbnail'))
    sys.path.insert(0, str(P / "opening"))
    from map_style import CSS
    import make_maps as mm
    d = P / IMG
    d.mkdir(parents=True, exist_ok=True)
    j = json.loads((P / 'out/thumbnail/map-op-with.json').read_text())
    ex, ey = j['eye']['日暮里富士見坂']
    css = CSS.replace('width: 1280px; height: 720px;', f'width: {MAP_W}px; height: {MAP_H}px;').replace(
        'background: #fff;', 'background: transparent;')
    lab = mm.labels('op-with', 0, 0, ['足立区', '荒川区', '台東区', '墨田区', '北区', '文京区', '豊島区', '葛飾区'],
                    ['北千住', '池袋'], 44, 30)
    lab += (f'<div class="st nodot" style="left:{ex + 24}px;top:{ey + 32}px;font-size:32px;font-weight:900">'
            '日暮里富士見坂</div>')
    (d / 'map-labels.html').write_text(css + mm.NODOT + lab + '</body></html>')
    js = d / 'shoot.mjs'
    js.write_text(f"""import {{ createRequire }} from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('../../../../../packages/renderer/package.json'));
const {{ chromium }} = require('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({{ viewport: {{ width: {MAP_W}, height: {MAP_H} }} }});
await page.goto('file://' + path.resolve('{IMG}/map-labels.html'), {{ waitUntil: 'networkidle' }});
await page.evaluate(() => document.fonts.ready);
await page.screenshot({{ path: '{IMG}/map-labels.png', omitBackground: true }});
await browser.close();
""")
    subprocess.run(['node', str(js)], check=True, cwd=P)
    lab = np.asarray(Image.open(d / 'map-labels.png').convert('RGBA'), np.float32) / 255
    for k in ('base', 'without', 'with'):
        img = np.asarray(Image.open(P / f'out/thumbnail/map-op-{k}.png').convert('RGB'), np.float32)
        assert img.shape[:2] == (MAP_H, MAP_W), img.shape
        img = img * (1 - lab[..., 3:4]) + lab[..., :3] * 255 * lab[..., 3:4]
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(d / f'map-{k}.png')


# ---------------------------------------------------------------- cuts
base = json.loads((P / 'shots/eye-tele-focus.json').read_text())
EYE = base['shots'][0]['eye']
ORDER = [g['id'] for g in json.loads((P / 'work/sightline/summary.json').read_text())['greedy_removal']]

SEEN = '日暮里富士見坂の上から (計算図: 地形と 3D 都市モデル)'


def seen(enter=True):
    o = tag((520, 40), SEEN)
    if not enter:
        o['enter'] = 'none'
    return o


def red_legend(show=None, enter=True):
    o = tag((1560, 40), '赤: 富士山を隠す建物', show=show, color=RED)
    if not enter:
        o['enter'] = 'none'
    return o


def stack(items, dur, end=None):
    """Full-screen panels one over the other: items (seconds into the cut, picture, credit, motion). Each
    one fades in over the one before (0.2 s); the one below leaves 0.6 s later, unseen. The last one fades out over
    the last 0.3 s before `end` (seconds; the cut's end without it, no fade)."""
    out = []
    for i, (t0, src, credit, motion) in enumerate(items):
        t1 = items[i + 1][0] + 0.6 if i + 1 < len(items) else end
        o = panel(src, None, credit, show=[round(t0 / dur, 4), 1 if t1 is None else round(t1 / dur, 4)], motion=motion)
        o.pop('caption')
        out.append(o)
    return out


def quote(text, source, xy, t0, t1, dur, width):
    return {'type': 'quote', 'text': text, 'source': source, 'marks': True, 'width': width, 'screen': list(xy),
            'show': [round(t0 / dur, 4), round(t1 / dur, 4)]}


cuts = [
    {'frags': ['001', '002'], 'chapter_start': True},     # the photo and the sign
    {'frags': ['003']},                                   # buildings taken away: Fuji at the end of the slope
    {'frags': ['004'], 'pause': 0.5},                     # they grow back: the wall
    {'frags': ['005']},                                   # see-through: Fuji behind them
    {'frags': ['006']},                                   # the map without buildings
    {'frags': ['007']},                                   # the map with buildings
    {'frags': ['008'], 'pause': 1.0},                     # which building?
]
at, TOTAL = timeline(cuts)
start = {k: at[k][0] for k in at}
D = {k: at[k][1] for k in at}

# ---- 1. photo (001 from 1.5 s, 002 from 1.5 + 5.12 + 0.5 s). The place name is a tag above the panels, so that it
# stays put while the pictures change under it; each panel carries its photo's credit.
d = D['001']
v2 = 1.5 + sb.frag_seconds('001') + 0.5
items = [(-0.6, f'{IMG}/slope.jpg', HIGA4, 'in'),          # starts before the cut: no fade-in from the 3D view
         (2.9, f'{IMG}/sign01.jpg', HIGA4, 'in'),
         (3.9, f'{IMG}/text-0.jpg', MON_CREDIT, 'still'),
         (4.5, f'{IMG}/text-1.jpg', MON_CREDIT, 'still'),     # the sidelines, as 「現在でも」 is read
         (v2 + 0.2, f'{IMG}/note-0.jpg', MON_CREDIT, 'still'),
         (v2 + 1.5, f'{IMG}/note-1.jpg', MON_CREDIT, 'still')]    # the note's sideline, as 「最近まで」 is read
cuts[0]['overlays'] = stack(items, d, end=d - 0.05) + [
    tag((340, 40), PLACE, show=[0, round((d - 0.35) / d, 4)]),
    quote('現在でも富士山を望むことができる坂', '標識の本文 (荒川区教育委員会)', (90, 250), 4.3, d - 0.05, d, 560),
    quote('最近まで地上から富士山が見える坂でした', '本文の横に貼り足された紙', (90, 540), v2 + 1.3, d - 0.05, d, 500),
]

# ---- 2. eye view
FUJI_XY = (935, 455)      # Fuji's summit on screen (read on the stills)
cuts[1]['overlays'] = [seen(), tag((FUJI_XY[0], FUJI_XY[1] - 75), '富士山', show=[0.35, 1])]
cuts[2]['overlays'] = [seen(False)]
cuts[3]['overlays'] = [seen(False),
                       tag((FUJI_XY[0], FUJI_XY[1] - 75), '富士山は、このビルの裏', show=[0.55, 1])]

# ---- 3. maps (006, then 007): top-down, the maps laid on the ground; the pink spreads from the slope in the
# renderer's circle transition, first over the plain map, then the map with buildings over it
MAP_BBOX, MAP_CAM = map_frame()
PINK = '#e6007e'


def map_image(k):
    return {'type': 'image', 'src': f'{IMG}/map-{k}.png', 'bbox': MAP_BBOX, 'credit': MAP_CREDIT}


def legend(text):
    return tag((560, 46), text, show=[0.1, 1], color=PINK)


cuts[4].update(eye=None, **{'from': MAP_CAM}, vfxIn={'type': 'circle', 'duration': 2.2, 'params': {'at': EYE['at']}},
               overlays=[map_image('without'), legend('ピンク: 富士山の山頂が見える場所 (建物がないとして計算)')])
BASE_SEC = 0.9            # 006 opens on the plain map for this long (a shot of its own), then the pink spreads
cuts[5].update(eye=None, **{'from': MAP_CAM}, overlays=[map_image('with'), legend('ピンク: 富士山の山頂が見える場所 (今の建物で計算)')],
               vfxIn={'type': 'circle', 'duration': 1.8, 'params': {'at': EYE['at']}})

# ---- 4. the question
cuts[6]['overlays'] = [seen(False), red_legend(show=[0.3, 1]),
                       {'type': 'chapter', 'text': 'どのビルが、富士山を隠した？', 'show': [0.5, 1]}]
cuts[6]['vfxIn'] = {'type': 'crossfade', 'duration': 0.5}

for c in cuts:
    if c.get('eye', EYE) is None:
        del c['eye']
    else:
        c['eye'] = EYE

# ---- the buildings that hide Fuji: sunk at first, grow back in waves on 004, see-through on 005, back on the maps
RISE = 0.7
key, rest = ORDER[:5], ORDER[5:]
waves = [sorted(rest, key=lambda i: hashlib.md5(i.encode()).hexdigest())[k::7] for k in range(7)] + [key]
w0, w1 = start['004'] + 0.1, start['004'] + 2.4
s0, s1 = start['005'] + 0.2, start['005'] + 1.5
m0, m1 = round(start['006'], 3), round(start['008'], 3)     # on the maps no building is drawn
see = [[0, 1], [round(s0, 3), 1], [round(s1, 3), 0.12], [m0, 0.12], [m0 + 0.01, 0], [m1, 0], [m1 + 0.01, 1]]
# they grow back looking like the rest of the town (a tint over the texture read as orange windows), and turn one flat
# red only with the closing question
GLOW = [[0, 0], [round(m1 + 0.5, 3), 0], [round(m1 + 1.5, 3), 1]]
focus = []
for k, ids in enumerate(waves):
    g = round(w0 + k * (w1 - w0) / (len(waves) - 1), 3)
    for i in ids:
        focus.append({'ids': [i], 'color': RED, 'glow': GLOW, 'rise': [[0, 0], [g, 0], [round(g + RISE, 3), 1]], 'opacity': see})

spec = {k: v for k, v in base.items() if k not in ('shots', 'plateauBuildings', 'fps')}
spec['fps'] = 30
spec['width'], spec['height'] = 1920, 1080
spec['creditBar'] = True
spec['credits'] = base['credits'] + [VOICE]
spec['plateauBuildings'] = dict(base['plateauBuildings'], manifest='work/opening/manifest.json', focus=focus,
                                opacity=[[0, 1], [m0, 1], [m0 + 0.01, 0], [m1, 0], [m1 + 0.01, 1]],
                                # the ground shadows of the city (city-shadow tiles) ignore the opacity: a reveal
                                # radius of 0 takes them away on the maps
                                reveal={'center': EYE['at'], 'radius': [[0, 1e6], [m0, 1e6], [m0 + 0.01, 0], [m1, 0],
                                                                         [m1 + 0.01, 1e6]], 'width': 1})
spec['shots'] = [shot(c) for c in cuts]
# 006 in two shots: the plain map (from the eye view in a crossfade), then the circle of pink over it
i6 = 4
plain = dict(spec['shots'][i6], duration=BASE_SEC, overlays=[map_image('base')], vfxIn={'type': 'crossfade', 'duration': 0.4})
spec['shots'][i6] = dict(spec['shots'][i6], duration=round(spec['shots'][i6]['duration'] - BASE_SEC, 3))
spec['shots'].insert(i6, plain)

if __name__ == '__main__':
    if sys.argv[1:2] == ['prep']:
        prep()
    elif sys.argv[1:2] == ['maps']:
        maps()
    else:
        write(sys.argv[1] if len(sys.argv) > 1 else 'ch00', spec, cuts)
