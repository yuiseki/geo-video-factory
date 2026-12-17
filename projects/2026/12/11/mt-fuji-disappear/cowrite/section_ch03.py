"""Chapter 3 (script v0.7): a sky journey over Tokyo's Fujimi-zaka. One shot file and its voice track.

    python cowrite/section_ch03.py prep      # images under work/ch03/img (viewshed overlays, crops, eye views)
    python cowrite/section_ch03.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch03)
    python cowrite/section_ch03.py eyes      # shots/ch03-eye-{miyamasu,meguro}.json (render them with --layer map)

Made the way cowrite/section_ch01.py is: each cut names the narration fragments it plays (work/narration-v0.7) and
lasts as long as they do plus the mp3's gaps (the Hakone project's section_builder). One extra: a cut may ask for a
`pause` (n x the 1.5 s gap) after its voice, the same silence in the picture and the voice track; the script asks for
about 4 s of quiet over the map with the buildings taken away (fragment 044).

Tour order (script v0.7, owner 2026-12-12): Meguro first (3D eye view), then slopes with Edo prints (Hongo, Ogawamachi,
Mejirodai), a quick roll of the slopes without material (dot and circle only), and Miyamasu last (see-through 3D on
088-089). Photos and prints are shown full screen unless side by side means something; map, top-down and eye views
carry a virtual Fuji (small mark and name) at the screen edge in its direction (fuji()).

The chapter is a map flight (aerial photo, GSI terrain) from Nippori over the viewshed maps of the thumbnail work
(work/viewshed-a2 with buildings, work/viewshed-a2-nob without: ground from which Fuji's summit is in sight) to the
slopes (thumbnail/slopes.json, positions approximate) and their own 250 m viewsheds (work/slope-views/<i>-with|without).
Eye-level 3D views exist only where PLATEAU++ boxes were already built (Miyamasu, Meguro, and Nippori from chapter 1);
the renderer's fov is one per file, so those are rendered on their own at 6 degrees (shots/ch03-eye-*.json,
shots/eye-tele-focus.json, --layer map) and shown here as full-screen pictures. Other slopes get the map, Edo prints
and Commons photos.

Colours: pink = ground from which Fuji's summit is in sight (both with and without buildings, as the legend says),
yellow = a Fujimi-zaka (dots, slope line), white = the direction of Fuji. Red stays chapter 1's "the building that
hides Fuji" (the Nippori eye still keeps it).
"""
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location('section_ch01', P / 'cowrite/section_ch01.py')
c1 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(c1)
sb, tag, counter, sticker, panel, commons, COMMONS, CARD = c1.sb, c1.tag, c1.counter, c1.sticker, c1.panel, c1.commons, c1.COMMONS, c1.CARD

IMG = 'work/ch03/img'
PINK = '#ff40a0'
YELLOW = '#ffee54'
WHITE = '#ffffff'
SLOPES = json.loads((P / 'thumbnail/slopes.json').read_text())
AT = [s['at'] for s in SLOPES['slopes']]
FUJI = SLOPES['fuji']
NIPPORI, OKAMOTO, HIRAKAWA, KUDAN, OGAWA, OYOKO, SHINFUJI, AOKI, HONGO, GOKOKU, GOTEN, FUJIZAKA, MEJIRO, HACHIMAN, \
    MIYAMASU, NANKAKU, DENEN, SHINDEN, MEGURO = AT
A2 = [139.6585, 35.645, 139.8615, 35.785]          # the map area of work/viewshed-a2 (thumbs.md, mapA)
CALC = '計算図: 地形と 3D 都市モデル (PLATEAU)'
EYE_CREDIT = '計算図: 地形 地理院タイル、建物 国土交通省 PLATEAU、OpenStreetMap、地理院タイル'


# ---------------------------------------------------------------- geometry helpers
def bearing(a, b):
    """Rhumb-line bearing (what a straight line on the Mercator map points at)."""
    l1, p1, l2, p2 = map(math.radians, (*a, *b))
    dpsi = math.log(math.tan(math.pi / 4 + p2 / 2) / math.tan(math.pi / 4 + p1 / 2))
    return (math.degrees(math.atan2(l2 - l1, dpsi)) + 360) % 360


def ahead(a, az, m):
    """The point m metres from a along a rhumb bearing (short distances)."""
    dy = m * math.cos(math.radians(az)) / 111320
    dx = m * math.sin(math.radians(az)) / (111320 * math.cos(math.radians(a[1])))
    return [a[0] + dx, a[1] + dy]


def circle(c, r, n=40):
    return [ahead(c, 360 * k / n, r) for k in range(n)] + [ahead(c, 0, r)]


def view(at, zoom=15.3, pitch=48, brg=249):
    return {'center': list(at), 'zoom': zoom, 'pitch': pitch, 'bearing': brg}


# ---------------------------------------------------------------- overlay helpers
def image(src, bbox, show=None, fade=None):
    o = {'type': 'image', 'src': src, 'bbox': list(bbox)}
    if show:
        o['show'] = show
    if fade:
        o['fade'] = fade
    return o


def slope_bbox(i):
    lo, la = AT[i]
    return [round(lo - 0.006, 4), round(la - 0.005, 4), round(lo + 0.006, 4), round(la + 0.005, 4)]


def sv(i, mode, show=None, fade=None):
    """The 250 m study of slope i (work/slope-views), pink where the summit is in sight."""
    return image(f'{IMG}/slope-{i}-{mode}.png', slope_bbox(i), show, fade)


def big(mode, show=None, fade=None):
    return image(f'{IMG}/vs-{mode}.png', A2, show, fade)


def dot(at, text, show=None, offset=None):
    o = {'type': 'label', 'at': list(at), 'text': text, 'dot': True, 'color': YELLOW}
    if offset:
        o['offset'] = list(offset)
    if show:
        o['show'] = show
    return o


def place(at, text, show=None, offset=(0, -60)):
    o = {'type': 'label', 'at': list(at), 'text': text, 'style': 'tag', 'offset': list(offset), 'leader': True}
    if show:
        o['show'] = show
    return o


def spot(at, r=330, show=None):
    o = {'type': 'polygon', 'coords': circle(at, r), 'fill': YELLOW, 'fillOpacity': 0.95, 'outline': '#3a2a00', 'width': 2}
    if show:
        o['show'] = show
    return o


def ring(at, r=250, show=None):
    o = {'type': 'polygon', 'coords': circle(at, r), 'fill': YELLOW, 'fillOpacity': 0.0, 'outline': WHITE, 'width': 3}
    if show:
        o['show'] = show
    return o


def toward_fuji(at, m=1800, show=None, draw=None):
    o = {'type': 'line', 'coords': [list(at), ahead(at, bearing(at, FUJI), m)], 'color': WHITE, 'width': 5}
    if show:
        o['show'] = show
    if draw:
        o['draw'] = draw
    return o


def note(text, show=None):
    o = {'type': 'note', 'text': text}
    if show:
        o['show'] = show
    return o


def legend(text, show=None):
    return tag((1480, 140), text, show=show, color=PINK)


def pale(show=None):
    o = {'type': 'base', 'layer': 'pale'}
    if show:
        o['show'] = show
    return o


def pic(name, caption, credit, **kw):
    return panel(f'{IMG}/{name}', caption, credit, **kw)


def eye(name, caption, **kw):
    kw.setdefault('motion', 'still')
    return panel(f'{IMG}/{name}', caption, EYE_CREDIT, **kw)


def edo(name, caption, **kw):
    src = f'assets/commons/{name}'
    return panel(src, caption, COMMONS[src], **kw)


HIRO063 = '100_views_edo_063.jpg'
HIRO084 = '100_views_edo_084.jpg'
SUNDAI = '冨嶽三十六景_東都駿台-Surugadai_in_Edo_(Tōto_Sundai),_from_the_series_Thirty-six_Views_of_Mount_Fuji_(Fugaku_sanjūrokkei)_MET_DP141094.jpg'
KOISHIKAWA = '冨嶽三十六景_礫川雪の旦-Morning_after_the_Snow_at_Koishikawa_in_Edo_(Koishikawa_yuki_no_ashita),_from_the_series_Thirty-six_Views_of_Mount_Fuji_(Fugaku_sanjūrokkei)_MET_DP141032.jpg'
ZOSHI = 'NDL1303433_雑司かや不二見茶や.jpg'
ZUE = 'NDL994937_江戸名所図会_八_page35.jpg'
OGAWA_POST = '富士見坂_-_panoramio.jpg'
CAP063 = '歌川広重「名所江戸百景 水道橋駿河台」(1857 年)'
CAP_SUNDAI = '葛飾北斎「冨嶽三十六景 東都駿台」(1830 年ごろ)'
CAP_ZOSHI = '歌川広重「冨士三十六景 雑司かや不二見茶や」(1858 年)'
CAP_KOISHI = '葛飾北斎「冨嶽三十六景 礫川雪の旦」(1830 年ごろ、小石川の茶屋の二階から)'
CAP084 = '歌川広重「名所江戸百景 目黒爺々が茶屋」(1857 年)'
CAP_ZUE = '『江戸名所図会』「冨士見坂一本松」(1834〜36 年、今の宮益坂)'

OV = {'center': [139.762, 35.716], 'zoom': 11.85, 'pitch': 0, 'bearing': 0}         # the viewshed map, north up
WIDE = {'center': [139.69, 35.678], 'zoom': 10.95, 'pitch': 0, 'bearing': 0}         # all 19 slopes
SKY = {'center': [139.735, 35.70], 'zoom': 12.0, 'pitch': 55, 'bearing': 236}         # leaving Nippori toward Fuji
NOTE_VS = '計算図: 地面に立った目の高さから、富士山の頂上の 1 点が見えるか。木と電柱は入っていない。坂の位置は概略'
SURUGADAI = [139.7625, 35.6985]
SUIDOBASHI = [139.7553, 35.7021]
CHAYA = [139.7126, 35.7212]          # the Fujimi-chaya site plate, Gakushuin campus (research-edo-prints.md)
SHIBUYA_ST = [139.7016, 35.6580]
MIYA_LINE = [[139.7027, 35.6592], [139.7047, 35.6600], [139.7068, 35.6609]]    # approximate, OSM-like trace
AZABU = {'center': [139.723, 35.652], 'zoom': 14.1, 'pitch': 35, 'bearing': 249}
FUJI_AZ = 248.0      # the bearing of Fuji from central Tokyo (247.5 at Nippori, 251 at Meguro), for the edge mark
NOW_VIS = 'このあたり 250 m で、今も富士山の頂上が見える地面 (計算図)'

def MONTAGE(step):
    """Four Edo pictures of Fuji from near the slopes, side by side (appearing one by one if step)."""
    sh = (lambda n: [round(step * n, 2), 1] if step and n else None)
    return [edo(HIRO063, '本郷のあたり', full=False, xy=(70, 200), width=290, motion='still'),
            edo(SUNDAI, '駿河台', full=False, xy=(410, 200), width=620, motion='still', show=sh(1)),
            pic('zoshigaya.jpg', '雑司が谷', COMMONS[f'assets/commons/{ZOSHI}'], full=False, xy=(1080, 200), width=320,
                motion='still', show=sh(2)),
            edo(HIRO084, '目黒', full=False, xy=(1450, 200), width=290, motion='still', show=sh(3))]


def area_outline(show=None):
    """The edge of the computed area, so the pink stopping there is read as the end of the calculation."""
    w, s_, e, n = A2
    o = {'type': 'polygon', 'coords': [[w, s_], [e, s_], [e, n], [w, n], [w, s_]], 'fill': '#ffffff', 'fillOpacity': 0.0,
         'outline': '#5a3050', 'width': 2}
    if show:
        o['show'] = show
    return o



def fuji(cam, show=None):
    """A virtual Fuji at the screen edge in Fuji's direction (cam = the camera bearing): a small Fuji mark and its name."""
    rel = math.radians(FUJI_AZ - cam['bearing'] if isinstance(cam, dict) else FUJI_AZ - cam)
    vx, vy = math.sin(rel), -math.cos(rel)
    t = min(840 / abs(vx) if abs(vx) > 1e-6 else 1e9, 400 / abs(vy) if abs(vy) > 1e-6 else 1e9)
    cx, cy = round(960 + t * vx), round(540 + t * vy)
    label_y = cy + 95 if cy < 540 else cy - 100
    return [sticker('fujisan', (cx, cy), 120, show=show), tag((cx, label_y), '富士山', show=show)]


def at_end(c):
    """The camera a cut ends on."""
    return c.get('to', c.get('from'))


V_MEG = view(MEGURO, 15.5, 52)
V_MEG_LOW = view(MEGURO, 16.6, 72, 251)
V_HONGO = view(HONGO, 15.0, 50)
V_SUIDO = view([139.757, 35.7035], 14.9, 50, 249)
V_OGAWA = view(OGAWA, 15.4, 52)
V_SUNDAI = view([139.7618, 35.6975], 15.0, 55, 249)
V_MEJIRO = view(MEJIRO, 15.4, 50)
V_CHAYA = view([139.715, 35.719], 15.2, 50, 249)
V_ROLL = WIDE
TOPDOWN = view(MIYAMASU, 15.8, 0, 0)

cuts = [
    # ---- from Nippori up into the sky, the viewshed map (unchanged)
    {'frags': ['039'], 'chapter_start': True, 'from': view(NIPPORI, 16.4, 60, 247), 'to': view(NIPPORI, 15.8, 58, 247),
     'overlays': [{'type': 'chapter', 'text': '空から、東京の富士見坂をめぐる', 'show': [0, 0.4]},
                  dot(NIPPORI, '日暮里富士見坂', show=[0.45, 1])] + fuji(247, show=[0.45, 1])},
    {'frags': ['040'], 'from': view(NIPPORI, 15.8, 58, 247), 'to': OV, 'path': 'fly',
     'overlays': [dot(NIPPORI, '日暮里富士見坂', show=[0, 0.5])]},
    {'frags': ['041'], 'from': OV, 'to': dict(OV, zoom=11.95),
     'overlays': [pale(), big('with', show=[0.1, 1], fade=0.12), area_outline(), dot(NIPPORI, '日暮里富士見坂'),
                  legend('■ 富士山の頂上が見える地面 (建物あり)', show=[0.1, 1]), note(NOTE_VS)] + fuji(0)},
    {'frags': ['042'], 'from': dict(OV, zoom=11.95), 'to': {'center': [139.79, 35.745], 'zoom': 12.6, 'pitch': 0, 'bearing': 0},
     'overlays': [pale(), big('with'), area_outline(), legend('■ 富士山の頂上が見える地面 (建物あり)'),
                  place([139.8105, 35.7560], '荒川', show=[0.15, 1]), place([139.7905, 35.7400], '隅田川', show=[0.3, 1])] + fuji(0)},
    {'frags': ['043'], 'from': {'center': [139.79, 35.745], 'zoom': 12.6, 'pitch': 0, 'bearing': 0}, 'to': dict(OV, zoom=11.9),
     'tint': 0.45,
     'overlays': [pale(), big('with'), sticker('demolition', (1460, 640), 440, show=[0.1, 1]),
                  tag((620, 520), '東京の建物を、全部消したら？', show=[0.1, 1])]},
    {'frags': ['044'], 'pause': 3, 'from': dict(OV, zoom=11.9), 'to': dict(OV, zoom=11.75),
     'overlays': [pale(), big('with', show=[0, 0.25]), big('without', show=[0.12, 1], fade=0.2), area_outline(),
                  place([139.6585, 35.785], '計算した範囲', offset=(140, 40), show=[0.4, 1]),
                  legend('■ 富士山の頂上が見える地面 (建物なし)', show=[0.12, 1]), dot(NIPPORI, '日暮里富士見坂'),
                  note(NOTE_VS, show=[0.3, 1])] + fuji(0)},
    {'frags': ['045'], 'from': dict(OV, zoom=11.75), 'to': dict(OV, zoom=11.6, pitch=30),
     'overlays': [pale(), big('without'), area_outline(), legend('■ 富士山の頂上が見える地面 (建物なし)')] + fuji(0)},
    {'frags': ['046'], 'from': dict(OV, zoom=11.6, pitch=30), 'to': dict(OV, zoom=11.5, pitch=20, center=[139.74, 35.70]),
     'overlays': [pale(), big('without'), area_outline(), legend('■ 富士山の頂上が見える地面 (建物なし)')] +
                 [spot(a, 230, show=[0.2 + 0.04 * k, 1]) for k, a in enumerate([NIPPORI, SHINDEN, HONGO, OGAWA, GOTEN, FUJIZAKA, GOKOKU, MEJIRO,
                                                                            KUDAN, HIRAKAWA, OYOKO, SHINFUJI, AOKI, NANKAKU, MIYAMASU])] + fuji(0)},
    {'frags': ['047'], 'from': dict(OV, zoom=11.5, pitch=20, center=[139.74, 35.70]), 'to': WIDE,
     'overlays': [pale(), big('without'), area_outline()] + [spot(a, 280) for a in AT] +
                 [counter((70, 150), '約20', 'の坂', caption='東京の富士見坂 (数え方で 16〜24)', show=[0.1, 1]),
                  legend('● 富士見坂 (位置は概略)', show=[0.05, 1])] + fuji(0)},
    # ---- "is there a slope from which Fuji is really seen today?"
    {'frags': ['048'], 'from': WIDE, 'to': SKY, 'path': 'fly',
     'overlays': [spot(a, 260) for a in AT] + [tag((960, 900), '今も富士山が見える坂は、ある？', show=[0.2, 1])] + fuji(SKY, show=[0.4, 1])},
    # ---- Meguro first: the simulated slope where Fuji still peeks out
    {'frags': ['049'], 'from': SKY, 'to': V_MEG, 'path': 'fly',
     'overlays': [dot(MEGURO, '富士見坂 (目黒駅のあたり)', show=[0.4, 1])] + fuji(V_MEG, show=[0.4, 1])},
    {'frags': ['050'], 'from': V_MEG, 'to': dict(V_MEG, zoom=15.6),
     'overlays': [edo(HIRO084, CAP084), tag((1300, 760), '茶屋', show=[0.35, 1])]},
    {'frags': ['051'], 'from': dict(V_MEG, zoom=15.6), 'to': dict(V_MEG, zoom=15.7),
     'overlays': [edo(HIRO084, CAP084, motion='still'), tag((1300, 760), '茶屋'), tag((1340, 470), '← 富士山', show=[0.2, 1])]},
    {'frags': ['052'], 'from': dict(V_MEG_LOW, zoom=15.4, pitch=60), 'to': V_MEG_LOW,
     'overlays': [dot(MEGURO, '富士見坂 (目黒駅のあたり)'), toward_fuji(MEGURO, 700)] + fuji(V_MEG_LOW)},
    {'frags': ['053'], 'from': V_MEG_LOW, 'to': V_MEG_LOW,
     'overlays': [eye('eye-meguro-with.jpg', f'目黒駅のあたりの富士見坂から ({CALC})'),
                  tag((330, 560), '左はビル', show=[0.15, 1]), tag((1500, 640), '右もビル', show=[0.2, 1]),
                  tag((960, 900), '下は道路', show=[0.3, 1]), tag((945, 470), '富士山 ↓', show=[0.55, 1])]},
    {'frags': ['054'], 'tint': 0.85, 'from': V_MEG_LOW, 'to': V_MEG_LOW,
     'overlays': [pic('eye-nippori.jpg', '日暮里: 建物が富士山を隠す', EYE_CREDIT, full=False, xy=(60, 260), width=880, motion='still'),
                  pic('eye-meguro-with.jpg', '目黒: 建物が富士山を額縁のように切り取る', EYE_CREDIT, full=False, xy=(980, 260), width=880,
                      motion='still', show=[0.45, 1])]},
    {'frags': ['055'], 'tint': 0.85, 'from': V_MEG_LOW, 'to': V_MEG_LOW,
     'overlays': [edo(HIRO084, '江戸: 目黒の茶屋から', full=False, xy=(60, 110), width=600, motion='still'),
                  pic('eye-meguro-with.jpg', '今: 目黒のビルの谷間から (計算図)', EYE_CREDIT, full=False, xy=(720, 260), width=1150,
                      motion='still', show=[0.1, 1])]},
    {'frags': ['056'], 'tint': 0.85, 'from': dict(V_MEG, zoom=13.5, pitch=40), 'to': dict(V_MEG, zoom=13.0, pitch=40),
     'overlays': MONTAGE(0.12) + [tag((960, 900), '建物に隠された坂から、昔はどんな富士山が？', show=[0.3, 1])]},
    # ---- Hongo: Hiroshige's carp
    {'frags': ['057'], 'from': dict(V_MEG, zoom=13.0, pitch=40), 'to': V_HONGO, 'path': 'fly',
     'overlays': [dot(HONGO, '富士見坂 (本郷)', show=[0.5, 1])] + fuji(V_HONGO, show=[0.5, 1])},
    {'frags': ['058'], 'from': V_HONGO, 'to': V_SUIDO,
     'overlays': [dot(HONGO, '富士見坂 (本郷)'), place(SUIDOBASHI, '水道橋のあたり', show=[0.2, 1])] + fuji(V_SUIDO)},
    {'frags': ['059'], 'from': V_SUIDO, 'to': dict(V_SUIDO, zoom=15.0),
     'overlays': [edo(HIRO063, CAP063, motion='still'), tag((1340, 420), '大きな鯉のぼり', show=[0.08, 1]),
                  tag((1340, 590), '← その向こうに、富士山', show=[0.45, 1])]},
    {'frags': ['060'], 'from': dict(V_SUIDO, zoom=15.0), 'to': dict(V_SUIDO, zoom=15.1),
     'overlays': [edo(HIRO063, CAP063, motion='out'), tag((1440, 900), '江戸の暮らしの背景に、富士山', show=[0.15, 1])]},
    # ---- Kanda Ogawamachi: Hokusai's Surugadai
    {'frags': ['061'], 'from': dict(V_SUIDO, zoom=15.1), 'to': V_OGAWA, 'path': 'fly',
     'overlays': [dot(OGAWA, '富士見坂 (神田小川町)', show=[0.3, 1]),
                  pic('ogawa-post.jpg', '神田小川町の富士見坂の標柱', COMMONS[f'assets/commons/{OGAWA_POST}'], show=[0.5, 1])] +
                 fuji(V_OGAWA, show=[0.3, 0.5])},
    {'frags': ['062'], 'from': V_OGAWA, 'to': V_SUNDAI,
     'overlays': [dot(OGAWA, '富士見坂 (神田小川町)'), place(SURUGADAI, '駿河台 (お茶の水)', show=[0.1, 1], offset=(160, 90)),
                  tag((960, 900), '大学や病院が集まる高台', show=[0.45, 1])] + fuji(V_SUNDAI)},
    {'frags': ['063'], 'from': V_SUNDAI, 'to': dict(V_SUNDAI, zoom=15.1),
     'overlays': [edo(SUNDAI, CAP_SUNDAI, motion='still'), tag((1270, 720), '↑ 富士山', show=[0.5, 1])]},
    {'frags': ['064'], 'tint': 0.85, 'from': dict(V_SUNDAI, zoom=15.1), 'to': dict(V_SUNDAI, zoom=14.6),
     'overlays': [edo(HIRO063, '歌川広重 (水道橋駿河台)', full=False, xy=(60, 110), width=600, motion='still'),
                  edo(SUNDAI, '葛飾北斎 (東都駿台)', full=False, xy=(720, 200), width=1150, show=[0.12, 1], motion='still'),
                  tag((960, 1000), '今の東京の真ん中で、富士山を描いた', show=[0.4, 1])]},
    # ---- Mejirodai: the Fuji-viewing teahouse
    {'frags': ['065'], 'from': dict(V_SUNDAI, zoom=14.6), 'to': V_MEJIRO, 'path': 'fly',
     'overlays': [dot(MEJIRO, '富士見坂 (目白台)', show=[0.35, 1]),
                  commons('Hinashi-zaka_and_Fujimi-zaka_2026-05-17.jpg', '目白台の富士見坂 (右) と日無坂 (左)', show=[0.55, 1])] +
                 fuji(V_MEJIRO, show=[0.35, 0.55])},
    {'frags': ['066'], 'from': V_MEJIRO, 'to': V_CHAYA,
     'overlays': [dot(MEJIRO, '富士見坂 (目白台)'), place(CHAYA, '雑司が谷の富士見茶屋のあと (今の学習院大学)', show=[0.2, 1], offset=(0, -90))] +
                 fuji(V_CHAYA)},
    {'frags': ['067'], 'from': V_CHAYA, 'to': dict(V_CHAYA, zoom=15.3),
     'overlays': [pic('zoshigaya.jpg', CAP_ZOSHI, COMMONS[f'assets/commons/{ZOSHI}']),
                  tag((1330, 560), '← 田んぼの向こうに、富士山', show=[0.45, 1])]},
    {'frags': ['068'], 'from': dict(V_CHAYA, zoom=15.3), 'to': dict(V_CHAYA, zoom=15.4),
     'overlays': [edo(KOISHIKAWA, '葛飾北斎も、小石川の茶屋の二階から富士山を眺める人々を描いた (冨嶽三十六景 礫川雪の旦)'),
                  tag((960, 960), '富士山を眺めること、そのものが楽しみ', show=[0.35, 1])]},
    {'frags': ['069'], 'from': view(MEJIRO, 15.6, 40, 249), 'to': view(MEJIRO, 15.9, 40, 249),
     'overlays': [sv(12, 'with'), ring(MEJIRO), dot(MEJIRO, '富士見坂 (目白台)'), toward_fuji(MEJIRO, 600, draw=[0.05, 0.4]),
                  legend('■ 富士山の頂上が見える地面 (建物あり)'),
                  tag((700, 900), '富士山の方には、建物が並ぶ', show=[0.4, 1])] + fuji(249)},
    {'frags': ['070'], 'from': view(MEJIRO, 15.9, 40, 249), 'to': view(MEJIRO, 15.4, 50, 249), 'tint': CARD,
     'overlays': [sticker('edo_man', (620, 640), 360, show=[0.05, 1]), sticker('fujisan', (1260, 620), 420, show=[0.15, 1]),
                  sticker('question_mark', (1560, 380), 160, show=[0.5, 1]),
                  tag((960, 200), '富士山を眺める江戸の人々の思いは、この後…', show=[0.2, 1])]},
    # ---- quick roll: one line each, the dot and its circle only
    {'frags': ['071'], 'from': view(MEJIRO, 14.0, 40, 249), 'to': dict(WIDE, pitch=30, bearing=249, zoom=11.3), 'path': 'fly',
     'overlays': [spot(a, 260, show=[0.3, 1]) for a in AT] + [tag((960, 900), 'このほかにも、富士見坂がたくさん', show=[0.3, 1])] +
                 fuji(249, show=[0.3, 1])},
    {'frags': ['072'], 'from': dict(WIDE, pitch=30, bearing=249, zoom=11.3), 'to': view(SHINDEN, 14.4, 40), 'path': 'fly',
     'overlays': [sv(17, 'with', show=[0.4, 0.65]), sv(17, 'without', show=[0.6, 1], fade=0.12), ring(SHINDEN, show=[0.4, 1]),
                  dot(SHINDEN, 'ふじみ坂 (足立区新田)', show=[0.4, 1])] + fuji(249)},
    {'frags': ['073'], 'from': view(SHINDEN, 14.4, 40), 'to': view([139.743, 35.716], 14.4, 40), 'path': 'fly',
     'overlays': [sv(10, 'with', show=[0.45, 0.7]), sv(11, 'with', show=[0.45, 0.7]),
                  sv(10, 'without', show=[0.65, 1], fade=0.12), sv(11, 'without', show=[0.65, 1], fade=0.12),
                  dot(GOTEN, '御殿坂 (白山)', show=[0.45, 1]), dot(FUJIZAKA, '藤坂', show=[0.5, 1])] + fuji(249)},
    {'frags': ['074'], 'from': view([139.743, 35.716], 14.4, 40), 'to': view(GOKOKU, 15.4, 35), 'path': 'fly',
     'overlays': [sv(9, 'with', show=[0.3, 1], fade=0.1), ring(GOKOKU, show=[0.3, 1]), dot(GOKOKU, '護国寺の富士見坂のあたり', show=[0.3, 1]),
                  legend('■ 今も富士山の頂上が見える地面 (建物あり)', show=[0.3, 1])] + fuji(249)},
    {'frags': ['075'], 'from': view(GOKOKU, 15.4, 35), 'to': view([139.742, 35.690], 14.1, 40), 'path': 'fly',
     'overlays': [sv(3, 'with', show=[0.4, 0.65]), sv(2, 'with', show=[0.4, 0.65]),
                  sv(3, 'without', show=[0.6, 1], fade=0.12), sv(2, 'without', show=[0.6, 1], fade=0.12),
                  dot(KUDAN, '富士見坂 (九段)', show=[0.4, 1]), dot(HIRAKAWA, '富士見坂 (平河町)', show=[0.45, 1])] + fuji(249)},
    {'frags': ['076'], 'from': view([139.742, 35.690], 14.1, 40), 'to': AZABU, 'path': 'fly',
     'overlays': [sv(i, 'with', show=[0.4, 0.68]) for i in (5, 6, 7, 15)] +
                 [sv(i, 'without', show=[0.63, 1], fade=0.1) for i in (5, 6, 7, 15)] +
                 [dot(SHINFUJI, '新富士見坂', show=[0.4, 1]), dot(OYOKO, '大横丁坂', show=[0.45, 1]),
                  dot(AOKI, '青木坂', show=[0.5, 1]), dot(NANKAKU, '南郭坂', show=[0.55, 1], offset=(-170, 40))] + fuji(AZABU)},
    {'frags': ['077'], 'from': AZABU, 'to': view(HACHIMAN, 14.6, 40), 'path': 'fly',
     'overlays': [sv(13, 'with', show=[0.5, 0.72]), sv(13, 'without', show=[0.68, 1], fade=0.1), ring(HACHIMAN, show=[0.5, 1]),
                  dot(HACHIMAN, '八幡坂 (目黒区)', show=[0.5, 1])] + fuji(249)},
    {'frags': ['078'], 'from': view(HACHIMAN, 14.0, 30), 'to': dict(WIDE, zoom=11.2), 'path': 'fly',
     'overlays': [pale(show=[0.3, 1]), big('without', show=[0.35, 1]), area_outline(show=[0.35, 1])] +
                 [sv(i, 'without', show=[0.35, 1]) for i in range(len(AT)) if i not in (1, 16)] +
                 [spot(a, 260, show=[0.35, 1]) for i, a in enumerate(AT) if i not in (1, 16)] +
                 [legend('■ 富士山の頂上が見える地面 (建物なし)', show=[0.35, 1])] + fuji(0, show=[0.35, 1])},
    # ---- Miyamasu-zaka last: the payoff
    {'frags': ['079'], 'from': dict(WIDE, zoom=11.2), 'to': view(SHIBUYA_ST, 15.6, 55, 300), 'path': 'fly',
     'overlays': [place(SHIBUYA_ST, '渋谷駅', show=[0.55, 1])] + fuji(300, show=[0.55, 1])},
    {'frags': ['080'], 'from': view(SHIBUYA_ST, 15.6, 55, 300), 'to': view([139.7045, 35.6600], 16.2, 55, 290),
     'overlays': [place(SHIBUYA_ST, '渋谷駅'), {'type': 'line', 'coords': MIYA_LINE, 'color': YELLOW, 'width': 9, 'draw': [0.1, 0.4]},
                  place(MIYA_LINE[2], '宮益坂 (青山の方へ上る)', show=[0.3, 1], offset=(0, -90)),
                  commons('Miyamasu-Zaka-Shibuya-01.jpg', '今の宮益坂 (2013 年)', show=[0.55, 1])] + fuji(290, show=[0, 0.55])},
    {'frags': ['081'], 'from': view([139.7045, 35.6600], 16.2, 55, 290), 'to': view([139.7045, 35.6600], 16.4, 55, 285), 'tint': 0.6,
     'overlays': [{'type': 'line', 'coords': MIYA_LINE, 'color': YELLOW, 'width': 9},
                  counter((560, 380), '富士見坂', '', caption='江戸時代の宮益坂の呼び名', scale=1.6, show=[0.3, 1])]},
    {'frags': ['082'], 'from': view([139.7045, 35.6600], 16.4, 55, 285), 'to': view([139.7045, 35.6600], 16.5, 55, 280),
     'overlays': [edo(ZUE, CAP_ZUE, motion='in'), tag((1500, 200), '題「冨士見坂一本松」', show=[0.55, 1])]},
    {'frags': ['083'], 'from': view([139.7045, 35.6600], 16.5, 55, 280), 'to': view([139.7045, 35.6600], 16.6, 55, 275),
     'overlays': [edo(ZUE, CAP_ZUE, motion='still'), tag((960, 960), 'この絵に、富士山は描かれていない', show=[0.05, 1])]},
    {'frags': ['084'], 'tint': 0.85, 'from': view([139.7045, 35.6600], 16.6, 55, 275), 'to': view([139.7045, 35.6600], 16.7, 55, 270),
     'overlays': [{'type': 'quote', 'text': '斜めに芙蓉の峰にむかふ故に名とす', 'source': '『江戸名所図会』「冨士見坂一本松」の文',
                   'marks': True, 'width': 1200, 'screen': [360, 330]},
                  tag((960, 760), '芙蓉の峰 = 富士山', show=[0.55, 1])]},
    {'frags': ['085'], 'from': dict(TOPDOWN, zoom=16.0), 'to': TOPDOWN,
     'overlays': [{'type': 'line', 'coords': MIYA_LINE, 'color': YELLOW, 'width': 9},
                  toward_fuji(MIYAMASU, 900, draw=[0.1, 0.5]),
                  place(MIYA_LINE[2], '宮益坂', offset=(60, -60)),
                  tag((960, 900), '坂が、斜めに富士山の方を向いている', show=[0.5, 1])] + fuji(TOPDOWN)},
    {'frags': ['086'], 'from': TOPDOWN, 'to': TOPDOWN,
     'overlays': [eye('eye-miyamasu-with.jpg', f'宮益坂から富士山の方角 ({CALC})'),
                  tag((960, 470), '富士山は、このビルの向こう', show=[0.5, 1])]},
    {'frags': ['087'], 'eye': {'at': ahead(MIYAMASU, 69, 3600), 'altitude': 2600, 'bearing': 249.4, 'pitch': 72},
     'overlays': [{'type': 'line', 'coords': MIYA_LINE, 'color': YELLOW, 'width': 9},
                  dict(toward_fuji(MIYAMASU, 30000, draw=[0.1, 0.6]), width=3),
                  place(MIYAMASU, '宮益坂', offset=(0, -60)),
                  place(FUJI, '富士山', show=[0.4, 1], offset=(0, -70))]},
    {'frags': ['088'], 'from': TOPDOWN, 'to': TOPDOWN,
     'overlays': [eye('eye-miyamasu-with.jpg', f'宮益坂から富士山の方角 ({CALC})'),
                  eye('eye-miyamasu-clear.jpg', f'建物を透かした宮益坂からの眺め ({CALC})', show=[0.62, 1])]},
    {'frags': ['089'], 'from': TOPDOWN, 'to': TOPDOWN,
     'overlays': [eye('eye-miyamasu-clear.jpg', f'建物を透かした宮益坂からの眺め ({CALC})'),
                  tag((960, 470), '富士山 ↓', show=[0.1, 1]),
                  counter((90, 170), 100, '%', caption='宮益坂のまわり 250 m で、建物がなければ山頂が見える地面', show=[0.3, 1], scale=0.9)]},
    {'frags': ['090'], 'from': view(MIYAMASU, 15.6, 50, 249), 'to': view(MIYAMASU, 15.0, 55, 249), 'tint': 0.85,
     'overlays': [edo(ZUE, '江戸の宮益坂 (冨士見坂一本松)', full=False, xy=(50, 200), width=1060, motion='still'),
                  commons('Miyamasu-Zaka-Shibuya-01.jpg', '今の宮益坂', full=False, xy=(1200, 110), width=540, show=[0.15, 1])]},
    # ---- summing up (unchanged)
    {'frags': ['091'], 'from': view(MIYAMASU, 14.0, 30, 249), 'to': dict(WIDE, zoom=11.2), 'path': 'fly',
     'overlays': [pale(show=[0.25, 1]), big('without', show=[0.3, 1]), area_outline(show=[0.3, 1])] +
                 [sv(i, 'without', show=[0.3, 1]) for i in range(len(AT)) if i not in (1, 16)] +
                 [spot(a, 260, show=[0.3, 1]) for i, a in enumerate(AT) if i not in (1, 16)] +
                 [legend('■ 富士山の頂上が見える地面 (建物なし)', show=[0.3, 1])] + fuji(0, show=[0.3, 1])},
    {'frags': ['092'], 'tint': 0.85, 'from': dict(WIDE, zoom=11.2), 'to': dict(WIDE, zoom=11.3), 'overlays': MONTAGE(0.1)},
    {'frags': ['093'], 'tint': 0.85, 'from': dict(WIDE, zoom=11.3), 'to': dict(WIDE, zoom=11.35),
     'overlays': MONTAGE(None) + [tag((960, 900), '江戸の人々は、富士山を眺めて暮らしていた', show=[0.15, 1])]},
    {'frags': ['094'], 'from': dict(WIDE, zoom=11.35), 'to': {'center': [139.648, 35.603], 'zoom': 12.2, 'pitch': 30, 'bearing': 0},
     'path': 'fly',
     'overlays': [spot(a, 200) for i, a in enumerate(AT) if i not in (1, 16)] +
                 [dot(DENEN, '田園調布の富士見坂', show=[0.35, 1]), dot(OKAMOTO, '岡本三丁目の坂', show=[0.45, 1]),
                  tag((1500, 150), 'この 2 つは、最後に', show=[0.6, 1])] + fuji(0, show=[0.35, 1])},
    {'frags': ['095'], 'from': {'center': [139.648, 35.603], 'zoom': 12.2, 'pitch': 30, 'bearing': 0},
     'to': {'center': [139.70, 35.68], 'zoom': 11.6, 'pitch': 40, 'bearing': 249}, 'tint': CARD,
     'overlays': [sticker('question_mark', (1380, 560), 300, show=[0.1, 1]), sticker('smartphone_map', (640, 600), 360, show=[0.05, 1]),
                  tag((960, 200), '坂のほかにも、「富士」の名前の場所は？', show=[0.15, 1])]},
]


# ---------------------------------------------------------------- timing (sb.cut_seconds, plus asked-for pauses)
def seconds(c):
    return round(sb.cut_seconds(c) + 1.5 * c.get('pause', 0), 3)


def parts(c):
    return sb.audio_parts(c) + [sb.NARR / 'gap_long.wav'] * c.get('pause', 0)


for c in cuts:
    c['duration'] = seconds(c)
TOTAL = sum(c['duration'] for c in cuts)

base = json.loads((P / 'shots/thumb-fujimizaka-map.json').read_text())
spec = {k: v for k, v in base.items() if k not in ('shots', 'credits', 'fps')}
spec['fps'] = 30
spec['width'], spec['height'] = 1920, 1080
spec['creditBar'] = True
spec['credits'] = ['富士山の頂上が見える地面: 地形 (地理院タイル) と 3D 都市モデル (国土交通省 PLATEAU、OpenStreetMap、地理院タイル) からの計算図',
                   '坂の位置は概略 (OpenStreetMap、地理院の住所検索)', '地図: 地理院タイル (淡色地図、色別標高図)', 'イラスト：いらすとや',
                   '声: VOICEVOX:雀松朱司']
spec['shots'] = []
for c in cuts:
    s = {'duration': c['duration'], 'overlays': c['overlays']}
    for k in ('from', 'to', 'eye', 'tint', 'path'):
        if k in c:
            s[k] = c[k]
    if 'from' in s and 'to' not in s:
        s['to'] = s['from']
    spec['shots'].append(s)


# ---------------------------------------------------------------- prep: images under work/ch03/img
def mercator_overlay(npz, bbox, out, width, disc=None):
    """Pink where the summit is in sight, transparent elsewhere, on a north-up Web Mercator image of bbox.
    disc=(lon, lat, metres): keep only that disc (the 250 m the slope summary looks at)."""
    import numpy as np
    from PIL import Image
    from pyproj import Transformer
    v = np.load(npz)
    vis = v['visible']
    ox, oy = v['origin']
    res = float(v['res'])
    w, s, e, n = bbox
    my = lambda la: math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
    height = round(width * (my(n) - my(s)) / math.radians(e - w))
    sub = 3
    xs = w + (e - w) * (np.arange(width * sub) + 0.5) / (width * sub)
    yv = my(n) - (my(n) - my(s)) * (np.arange(height * sub) + 0.5) / (height * sub)
    ys = np.degrees(2 * np.arctan(np.exp(yv)) - math.pi / 2)
    lon, lat = np.meshgrid(xs, ys)
    gx, gy = Transformer.from_crs('EPSG:4326', 'EPSG:6677', always_xy=True).transform(lon, lat)
    ci = ((gx - ox) / res).astype(np.int64)
    cj = ((oy - gy) / res).astype(np.int64)
    inside = (ci >= 0) & (cj >= 0) & (ci < vis.shape[1]) & (cj < vis.shape[0])
    hit = inside & vis[np.clip(cj, 0, vis.shape[0] - 1), np.clip(ci, 0, vis.shape[1] - 1)]
    frac = hit.reshape(height, sub, width, sub).mean(axis=(1, 3))
    rgba = np.zeros((height, width, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 255, 64, 160
    keep = frac >= 0.5
    if disc:
        cl = np.meshgrid(xs[1::sub], ys[1::sub])
        dx = (cl[0] - disc[0]) * 111320 * math.cos(math.radians(disc[1]))
        dy = (cl[1] - disc[1]) * 111320
        keep &= np.hypot(dx, dy) <= disc[2]
    rgba[..., 3] = np.where(keep, 165, 0)
    Image.fromarray(rgba).save(out, optimize=True)
    print(out, width, height)


def prep():
    from PIL import Image, ImageOps
    out = P / IMG
    out.mkdir(parents=True, exist_ok=True)
    mercator_overlay(P / 'work/viewshed-a2/viewshed.npz', A2, out / 'vs-with.png', 2400)
    mercator_overlay(P / 'work/viewshed-a2-nob/viewshed.npz', A2, out / 'vs-without.png', 2400)
    for i in range(len(AT)):
        for m in ('with', 'without'):
            mercator_overlay(P / f'work/slope-views/{i}-{m}/viewshed.npz', slope_bbox(i), out / f'slope-{i}-{m}.png', 600,
                             disc=(*AT[i], 250))
    # Hiroshige's Zoshigaya: cut away the NDL colour chart and ruler (print area by eye on the 4096x6144 scan)
    im = Image.open(P / f'assets/commons/{ZOSHI}').convert('RGB')
    W, H = im.size
    im.crop((round(W * 0.155), round(H * 0.075), round(W * 0.89), round(H * 0.85))).save(out / 'zoshigaya.jpg', quality=92)
    # the Ogawamachi post photo carries EXIF orientation 6
    ImageOps.exif_transpose(Image.open(P / f'assets/commons/{OGAWA_POST}')).convert('RGB').save(out / 'ogawa-post.jpg', quality=92)
    # eye-level stills (rendered with --layer map, 1920x1080): frame 0 = buildings, frame 3 = buildings at 15 %.
    # The renderer's credit block in the bottom right is cut off (the bottom 110 rows); the credit goes on the panel.
    def eye_still(src, dst):
        im = Image.open(src)
        im.crop((0, 0, im.width, im.height - 110)).save(dst, quality=93)
    for k in ('miyamasu', 'meguro'):
        eye_still(P / f'out/ch03-eye-{k}/frames/00000.jpg', out / f'eye-{k}-with.jpg')
        eye_still(P / f'out/ch03-eye-{k}/frames/00003.jpg', out / f'eye-{k}-clear.jpg')
    # Nippori: chapter 1's own view at 62.8 s (cut 018, the first building just turned red), rendered with
    #   render.js shots/ch01.json --layer map --size 1920x1080 --from 62.8 --to 62.9 --out out/ch03-eye-nippori
    eye_still(P / 'out/ch03-eye-nippori/frames/00000.jpg', out / 'eye-nippori.jpg')


# ---------------------------------------------------------------- eyes: the eye-level shot files
EYES = {'miyamasu': (MIYAMASU, 24.26, ['bd0155f3908583ce', '84d0c06c826a51ae']),
        'meguro': (MEGURO, 25.25, ['89f89f1e437c2a9c', 'f5e4190cf68ba7b4'])}


def eyes():
    """Telephoto at eye height (ground from GSI DEM z14 + 1.5 m) toward Fuji, as chapter 1's Nippori view. Bearing is
    the rhumb bearing plus 0.53 degrees, the offset chapter 1 uses at Nippori (246.95 against 246.42). PLATEAU++ boxes
    already built for the slope views (work/slope-manifests.txt) are linked under work/ch03-eye/."""
    eb = json.loads((P / 'shots/eye-tele-focus.json').read_text())
    for k, (at, ground, boxes) in EYES.items():
        s = {kk: v for kk, v in eb.items() if kk not in ('shots', 'plateauBuildings')}
        s['width'], s['height'], s['fps'] = 1920, 1080, 2
        s['earthCurvature'] = {'origin': list(at), 'k': 0.13}
        s['plateauBuildings'] = [{'manifest': f'work/ch03-eye/{b}/manifest.json', 'heightOffset': -36.0, 'workers': 3,
                                  'opacity': [[0, 1], [0.99, 1], [1.0, 0.15]]} for b in boxes]
        s['shots'] = [{'duration': 2, 'eye': {'at': list(at), 'altitude': round(ground + 1.5, 2),
                                              'bearing': round(bearing(at, FUJI) + 0.53, 2), 'pitch': 91.2}, 'overlays': []}]
        (P / f'shots/ch03-eye-{k}.json').write_text(json.dumps(s, ensure_ascii=False, indent=1))
        print(P / f'shots/ch03-eye-{k}.json')


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'ch03'
    if arg == 'prep':
        prep()
    elif arg == 'eyes':
        eyes()
    else:
        name = arg
        (P / 'shots' / f'{name}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
        out = P / 'out' / name
        out.mkdir(parents=True, exist_ok=True)
        lst = out / 'voice_concat.txt'
        lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in parts(c)))
        wav = out / f'{name}_voice.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(wav)], check=True)
        print(P / 'shots' / f'{name}.json', wav, round(TOTAL, 2), 's')
