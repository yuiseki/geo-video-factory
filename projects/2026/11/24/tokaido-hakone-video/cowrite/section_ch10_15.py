"""Chapters 10-15 (script v0.7): Meiji rail goes north, the two Tokaidos, Tanna, the Tomei, the answer, the ending."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_builder import ROOT, build, frag_seconds, GAP_LONG, GAP_SHORT  # noqa: E402
from section_ch01_03 import (progress, RED, REASON, TERRAIN, MAGENTA, LINES, GREEN, ORANGE, BLUE, GOLD, GREY, FEAT, ODAWARA, MISHIMA, ASHIGARA,  # noqa: E402
                             WIDE, FAR, CARD, MYSTERY, line, tag, screen_tag, counter, chapter, sticker, photo, mid,
                             base as base01)

rail = json.loads((ROOT.parent / 'tokaido-rail-hakone-bypass' / 'routes_wgs84.geojson').read_text())
RAIL = {f['properties']['id']: f['geometry']['coordinates'] for f in rail['features']}
ys = json.loads((ROOT / 'shots' / 'cowrite_yokobashiri_sakamoto_v0.1.json').read_text())
YS = {o['color']: o['coords'] for o in ys['shots'][0]['overlays'] if o['type'] == 'line'}
YOKOBASHIRI, SAKAMOTO = [138.936, 35.298], [139.103, 35.322]

# Tanna tunnel: the stretch of today's Tokaido line between the Atami and Kannami portals (approximate).
TANNA = [p for p in RAIL['tokaido_rail_kozu_numazu'] if 138.966 <= p[0] <= 139.066 and p[1] < 35.12]
ATAMI, KANNAMI = [139.0777, 35.1037], [138.9516, 35.0869]
TANNA_BASIN = [138.99, 35.113]   # approximate
KOZU, NUMAZU = [139.2195, 35.2795], [138.8635, 35.1016]
SHIMOTOGARI, MISHIMA_NEW = [138.9165, 35.1408], [138.9108, 35.1264]


def snap(pt, coords):
    return min(coords, key=lambda q: (q[0] - pt[0]) ** 2 + (q[1] - pt[1]) ** 2)


YAMAKITA = snap([139.0839, 35.3593], LINES[GREEN])
OYAMA = snap([138.9873, 35.3600], LINES[GREEN])
GOTEMBA = snap([138.9365, 35.3014], LINES[GREEN])


def tomei_lines():
    """Chain the OSM ways of the Tomei (E1) into polylines by shared end nodes."""
    ways = json.loads((ROOT / 'assets' / 'tomei_ways.json').read_text())
    segs = [(w['nodes'], [[p['lon'], p['lat']] for p in w['geometry']]) for w in ways]
    by_start = {}
    for i, (n, _) in enumerate(segs):
        by_start.setdefault(n[0], []).append(i)
    has_pred = {j for i, (n, _) in enumerate(segs) for j in by_start.get(n[-1], [])}
    used, out = set(), []
    for i in [i for i in range(len(segs)) if i not in has_pred] + list(range(len(segs))):
        if i in used:
            continue
        used.add(i)
        nodes, coords = segs[i]
        coords = list(coords)
        while True:
            nxt = [j for j in by_start.get(nodes[-1], []) if j not in used]
            if not nxt:
                break
            j = nxt[0]
            used.add(j)
            nodes = segs[j][0]
            coords += segs[j][1][1:]
        if len(coords) > 3:
            out.append(coords)
    return out


TOMEI = tomei_lines()
TOMEI_ALL = [p for c in TOMEI for p in c]
OIMATSUDA = snap([139.142, 35.336], TOMEI_ALL)
GOTEMBA_IC = snap([138.942, 35.300], TOMEI_ALL)


def tomei(draw=None, width=6):
    return [line(MAGENTA, c, draw=draw, width=width) for c in TOMEI]


def ctag(xy, text, color=None, show=None):
    o = screen_tag(xy, text, show=show)
    if color:
        o['color'] = color
    return o


def note(text, show=None):
    o = {'type': 'note', 'text': text}
    if show:
        o['show'] = show
    return o


def at(frags, i, chapter_start=False, k=0.0):
    """Fraction of the cut where fragment i starts (plus k of that fragment's own length)."""
    d = [frag_seconds(f) for f in frags]
    lead = GAP_LONG if chapter_start else 0.0
    total = lead + sum(x + GAP_SHORT for x in d)
    return round((lead + sum(x + GAP_SHORT for x in d[:i]) + k * d[i]) / total, 3)


def M(start=None):
    return dict(MYSTERY, show=[start, 1]) if start else MYSTERY


SOLVED = dict(screen_tag((1660, 140), '古代の謎: 足柄は近道だった'), color=REASON)
three = lambda: [line(GREEN, LINES[GREEN]), line(ORANGE, LINES[ORANGE]), line(BLUE, LINES[BLUE])]
TANNA_VIEW = {'center': [139.0, 35.1], 'zoom': 11.3, 'pitch': 58, 'bearing': -20}
NORTH_VIEW = {'center': [139.03, 35.33], 'zoom': 11.2, 'pitch': 60, 'bearing': -15}
ANC_VIEW = {'center': [139.03, 35.29], 'zoom': 11.4, 'pitch': 52, 'bearing': -10}

f = {}  # fragment lists per cut, so the show windows can be computed from them
cuts = [
    # ---- Chapter 10: Meiji, the railway cannot climb
    {'frags': ['089', '090'], 'chapter_start': True, 'from': FAR, 'to': WIDE, 'tint': CARD,
     'overlays': [chapter('第10章', '明治: 鉄道は坂を登れない', show=[0, 0.33]),
                  sticker('steam_locomotive', (560, 600), 560, show=[0.36, 1]),
                  ctag((1380, 330), '幹線の計画: はじめは「中山道」', show=[0.42, 1]),
                  ctag((1380, 430), '碓氷峠などの山が、険しすぎた', show=[0.62, 1]),
                  counter((1150, 560), 1886, '年 7 月', caption='幹線が「東海道」へ切り替えられた', grouping=False, scale=1.3, show=[0.8, 1]),
                  M(0.4)]},
    {'frags': ['091', '092'], 'from': dict(WIDE, zoom=10.3), 'to': dict(WIDE, zoom=10.45),
     'overlays': [screen_tag((960, 70), '明治の最初の「東海道線」は、箱根の山をどう越えた？'),
                  line(ORANGE, LINES[ORANGE], draw=[0.42, 0.55]), tag(mid(LINES[ORANGE], 0.55), 'A: 箱根越え (江戸の東海道と同じ)', ORANGE, (120, -120), show=[0.45, 1]),
                  line(BLUE, LINES[BLUE], draw=[0.6, 0.73]), tag(mid(LINES[BLUE], 0.4), 'B: 南の海沿い、熱海まわり', BLUE, (160, 120), show=[0.63, 1]),
                  line(GREEN, LINES[GREEN], draw=[0.78, 0.92]), tag(mid(LINES[GREEN], 0.5), 'C: 北に大きく回る、御殿場まわり', GREEN, (0, -100), show=[0.8, 1]),
                  M()]},
    {'frags': ['093'], 'from': dict(WIDE, zoom=10.45), 'to': dict(WIDE, center=[139.03, 35.26], zoom=10.4, bearing=-20),
     'overlays': [line(GREY, LINES[ORANGE], width=5), line(GREY, LINES[BLUE], width=5), line(GREEN, LINES[GREEN], width=10),
                  tag(mid(LINES[GREEN], 0.5), '答え: C 北の御殿場まわり', GREEN, (0, -100)),
                  tag(KOZU, '国府津', None, (0, -70), show=[0.3, 1]), tag(NUMAZU, '沼津', None, (0, -70), show=[0.3, 1]),
                  counter((70, 120), 1889, '年 2 月', caption='国府津〜御殿場〜沼津が開業', grouping=False, show=[0.3, 1]),
                  counter((70, 300), 1889, '年 7 月', caption='新橋〜神戸がつながる', grouping=False, show=[0.65, 1]),
                  M()]},
    {'frags': ['094'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [sticker('steam_locomotive', (620, 560), 620),
                  ctag((620, 260), '鉄の車輪と、鉄のレールは、すべりやすい', show=[0.05, 1]),
                  sticker('person_climbing_slope', (1420, 600), 400, show=[0.5, 1]),
                  ctag((1420, 340), '鉄道は、急な坂を登れない', show=[0.55, 1]), M()]},
    {'frags': ['095'], 'from': dict(WIDE, center=[139.05, 35.24], zoom=10.6, bearing=-20),
     'to': dict(WIDE, center=[139.05, 35.27], zoom=10.5, bearing=-15),
     'overlays': [dict(line(GOLD, RAIL['grade_free_40m'], draw=[0.02, 0.25]), show=[0, 0.62]),
                  dict(tag(mid(RAIL['grade_free_40m'], 0.45), '坂の上限なし: 箱根を越える', GOLD, (60, 110), show=[0.15, 0.62])),
                  line(GOLD, RAIL['grade_cap_35permille_smooth100m'], draw=[0.6, 0.88]),
                  tag(mid(RAIL['grade_cap_35permille_smooth100m'], 0.35), '坂の上限を下げると: 北へ飛び移る', GOLD, (0, -110), show=[0.68, 1]),
                  screen_tag((960, 70), '計算: 鉄道が登れる坂の上限を、少しずつ下げる'),
                  note('坂の上限は計算のモデルの値 (曲がり方やスイッチバックは入れていない)', show=[0.1, 1]), M()]},
    {'frags': ['096'], 'from': dict(WIDE, zoom=10.5), 'to': dict(WIDE, zoom=10.4), 'tint': 0.68,
     'overlays': [counter((260, 300), 455, 'm', caption='御殿場まわりの東海道線で一番高い所', prefix='約', scale=1.5),
                  counter((260, 600), 854, 'm', caption='箱根越えの道 (江戸の東海道) で一番高い所', prefix='約', scale=1.5, show=[0.45, 1]),
                  counter((1000, 450), 400, 'm 低い', caption='御殿場まわりの東海道線は', prefix='約', scale=1.8, show=[0.65, 1]), M()]},
    {'frags': ['097'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, center=[139.04, 35.34], zoom=11.4, bearing=-25),
     'overlays': [line(GREEN, LINES[GREEN], width=9),
                  tag(YAMAKITA, '山北', None, (0, -80)), tag(OYAMA, '駿河小山', None, (0, -80)),
                  counter((70, 120), 25, '‰', caption='千メートル進むと 25 m 上る坂', show=[0.1, 1]),
                  counter((70, 300), 7, 'か所', caption='山北〜駿河小山で掘られたトンネル (開業に向けて)', show=[0.6, 1]),
                  M()]},
    {'frags': ['098'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.3), 'tint': CARD,
     'overlays': [sticker('steam_locomotive', (640, 600), 520), sticker('steam_locomotive', (1300, 600), 520, show=[0.45, 1]),
                  ctag((640, 300), '前の機関車が引く'), ctag((1300, 300), '後ろの機関車が押す', show=[0.5, 1]),
                  ctag((960, 900), '山北に機関区: 重い列車には、機関車をもう一両', show=[0.2, 1]), M()]},
    {'frags': ['099'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.3), 'tint': 0.68,
     'overlays': [counter((140, 200), 1930, '年', caption='超特急「燕」が走りはじめた', grouping=False, scale=1.3),
                  counter((140, 440), 30, '秒', caption='「燕」が後ろの機関車をつなぐ時間', scale=1.5, show=[0.3, 1]),
                  sticker('steam_locomotive', (1340, 520), 560, show=[0.05, 1]),
                  ctag((1340, 820), '御殿場のあたりで、走りながら切り離す', show=[0.65, 1]), M()]},
    {'frags': ['100'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.3), 'tint': 0.68,
     'overlays': [counter((140, 220), 650, '人ほど', caption='山北駅で働いた人 (最も盛んなころ)', scale=1.6),
                  ctag((1350, 300), '山北駅: 急行も必ず停まる', show=[0.3, 1]),
                  ctag((1350, 420), '山北駅の駅弁: 鮎寿司', show=[0.45, 1]),
                  ctag((1350, 540), '「山北の雀は色が黒い」 (機関区の煙)', show=[0.62, 1]),
                  sticker('steam_locomotive', (1350, 800), 360, show=[0.62, 1]), M()]},
    {'frags': ['101'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [counter((680, 380), '理由その五', scale=1.4),
                  ctag((960, 650), '乗り物が変わり、登れる坂が変わった', REASON, show=[0.25, 1]),
                  sticker('steam_locomotive', (960, 850), 300, show=[0.25, 1]), M()]},
    # ---- Chapter 11: two Tokaidos again
    {'frags': ['102', '103'], 'chapter_start': True, 'from': FAR, 'to': WIDE,
     'overlays': [chapter('第11章', '道の東海道と、鉄道の東海道', show=[0, 0.36]),
                  line(ORANGE, LINES[ORANGE], draw=[0.4, 0.6], width=9), line(GREEN, LINES[GREEN], draw=[0.4, 0.6], width=9),
                  screen_tag((960, 70), '「東海道」が、また二本に', show=[0.4, 1]),
                  tag(mid(LINES[ORANGE], 0.55), '人が歩く東海道: 真ん中の箱根', ORANGE, (120, 120), show=[at(['102', '103'], 1, True, 0.1), 1]),
                  tag(mid(LINES[GREEN], 0.5), '鉄道の東海道: 北の御殿場', GREEN, (0, -100), show=[at(['102', '103'], 1, True, 0.5), 1]),
                  M(0.4)]},
    {'frags': ['104'], 'from': WIDE, 'to': dict(WIDE, center=[139.05, 35.15], zoom=10.6),
     'overlays': [line(ORANGE, LINES[ORANGE]), line(GREEN, LINES[GREEN]),
                  tag(ATAMI, '熱海: 取り残された南', BLUE, (0, -90), show=[0.2, 1]), M()]},
    {'frags': ['105'], 'from': dict(WIDE, center=[139.05, 35.15], zoom=10.6), 'to': dict(WIDE, center=[139.05, 35.15], zoom=10.7), 'tint': 0.68,
     'overlays': [screen_tag((960, 70), '熱海と小田原の人々の「人車鉄道」: 人が客車を押す'),
                  sticker('person_climbing_slope', (1480, 560), 420, show=[0.1, 1]),
                  counter((140, 200), 6, '人ほど', caption='客車に乗る人', show=[0.2, 1]),
                  counter((140, 400), '2〜3', '人', caption='客車を押す車夫', show=[0.32, 1]),
                  counter((140, 600), 1896, '年 3 月', caption='小田原と熱海が結ばれる', grouping=False, show=[0.5, 1]),
                  counter((140, 800), '3 時間〜3 時間 40', '分', caption='小田原〜熱海にかかった時間', show=[0.75, 1]), M()]},
    # ---- Chapter 12: south, dig under the mountain
    {'frags': ['106'], 'chapter_start': True, 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.0),
     'overlays': [chapter('第12章', '南: 山の下を掘る', show=[0, 0.38]),
                  line(GREEN, LINES[GREEN], width=10),
                  tag(mid(LINES[GREEN], 0.5), '御殿場まわりの急な坂: 大動脈の一番細いところ', GREEN, (0, -100), show=[0.45, 1]), M(0.4)]},
    {'frags': ['107'], 'from': dict(TANNA_VIEW, zoom=10.9), 'to': TANNA_VIEW,
     'overlays': [line(BLUE, LINES[BLUE], width=5), line(BLUE, TANNA, draw=[0.15, 0.6], width=12),
                  tag(ATAMI, '熱海', None, (0, -70)), tag(KANNAMI, '函南', None, (0, -70)),
                  tag(mid(TANNA, 0.5), '丹那トンネル', BLUE, (0, -110), show=[0.4, 1]),
                  counter((70, 120), 1918, '年', caption='丹那トンネルの工事が始まる', grouping=False),
                  counter((70, 300), 7.8, 'km', caption='丹那トンネルの長さ', decimals=1, show=[0.6, 1]), M()]},
    {'frags': ['108'], 'from': TANNA_VIEW, 'to': dict(TANNA_VIEW, zoom=11.4), 'tint': 0.68,
     'overlays': [counter((200, 280), 7, '年', caption='丹那トンネルの工事の予定', scale=1.6),
                  counter((200, 600), 770, '万円', caption='丹那トンネルの予定の費用', scale=1.6, show=[0.45, 1]),
                  sticker('tunnel_construction', (1350, 560), 520), M()]},
    {'frags': ['109'], 'from': TANNA_VIEW, 'to': dict(TANNA_VIEW, zoom=11.4),
     'overlays': [photo('Tanna_Tunnel_under_construction.jpg', '工事中の丹那トンネル'),
                  screen_tag((960, 1000), '丹那の山の中: 断層と大量の地下水。噴き出した水は約 6 億 m³ (芦ノ湖 3 杯分) とも', show=[0.3, 1]), M()]},
    {'frags': ['110'], 'from': TANNA_VIEW, 'to': dict(TANNA_VIEW, zoom=11.4), 'tint': 0.68,
     'overlays': [counter((200, 300), 14, 'km 以上', caption='水を抜くために掘った坑道', scale=1.6),
                  ctag((560, 620), '丹那トンネルの本坑 (約 7.8 km) の 2 倍', show=[0.35, 1]),
                  sticker('digging_miner', (1380, 560), 460), M()]},
    {'frags': ['111'], 'from': dict(TANNA_VIEW, center=[138.99, 35.1], zoom=11.8, pitch=62),
     'to': dict(TANNA_VIEW, center=[138.99, 35.105], zoom=12.1, pitch=64, bearing=-30),
     'overlays': [line(BLUE, LINES[BLUE], width=5), line(BLUE, TANNA, width=12),
                  tag(TANNA_BASIN, '丹那断層 (位置は概略)', TERRAIN, (0, -100), show=[0.3, 1]),
                  counter((70, 120), 1930, '年 11 月', caption='北伊豆地震', grouping=False),
                  counter((70, 300), 2.4, 'm', caption='トンネルの中の横ずれ', prefix='約', decimals=1, show=[0.6, 1]), M()]},
    {'frags': ['112'], 'from': TANNA_VIEW, 'to': dict(TANNA_VIEW, zoom=11.4), 'tint': 0.68,
     'overlays': [screen_tag((960, 90), '丹那トンネルの開通: 1934 年 12 月 1 日'),
                  counter((200, 300), 16, '年', caption='丹那トンネルにかかった年月 (予定は 7 年)', scale=1.5, show=[0.3, 1]),
                  counter((200, 600), '2,500', '万円', caption='丹那トンネルの費用 (予定は 770 万円)', prefix='およそ', scale=1.5, show=[0.5, 1]),
                  counter((1150, 450), 67, '人', caption='丹那トンネルの工事で亡くなった人', scale=1.8, show=[0.75, 1]), M()]},
    {'frags': ['113'], 'from': dict(TANNA_VIEW, center=[138.99, 35.11], zoom=12.0, pitch=60),
     'to': dict(TANNA_VIEW, center=[138.99, 35.113], zoom=12.3, pitch=62, bearing=-30),
     'overlays': [tag(TANNA_BASIN, '丹那盆地 (トンネルの上)', TERRAIN, (0, -100)),
                  screen_tag((960, 70), '丹那盆地: 水が抜けて、田んぼやワサビが干上がった', show=[0.15, 1]),
                  screen_tag((960, 160), '丹那の農家は牛を飼いはじめる: いまの丹那牛乳', show=[0.6, 1]), M()]},
    {'frags': ['114'], 'from': WIDE, 'to': dict(WIDE, center=[138.98, 35.2], zoom=10.4),
     'overlays': [line(GREEN, LINES[GREEN]), line(BLUE, LINES[BLUE], draw=[0.02, 0.3], width=10),
                  tag(mid(LINES[BLUE], 0.4), '東海道線: 南の熱海まわりへ', BLUE, (160, 120), show=[0.1, 1]),
                  tag(mid(LINES[GREEN], 0.5), '北の線: 御殿場線に', GREEN, (0, -100), show=[0.22, 1]),
                  screen_tag((960, 70), '御殿場線の名前の候補: 「箱根線」「富士山線」も', show=[0.33, 0.62]),
                  tag(SHIMOTOGARI, '下土狩駅 (それまでの「三島駅」)', None, (-260, -90), show=[0.62, 1]),
                  tag(MISHIMA_NEW, '今の三島駅 (新しい線の上)', None, (-200, 90), show=[0.8, 1]), M()]},
    {'frags': ['115'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': 0.68,
     'overlays': [{'type': 'chart', 'caption': '箱根の山を越える道の、一番高い所', 'credit': '国土地理院の標高と OpenStreetMap の線から計測',
                   'points': [['2000-01', 854], ['2001-01', 455], ['2002-01', 87]], 'ymin': 0, 'ymax': 950, 'yticks': [0, 400, 800],
                   'unit': ' m', 'labels': [0, 1, 2],
                   'xlabels': [['江戸の道', 0], ['明治 (御殿場)', 1], ['昭和 (熱海)', 2]],
                   'screen': [80, 200], 'width': 900, 'height': 520, 'drawSec': 3},
                  counter((1150, 300), 60.5, 'km', caption='国府津〜沼津 (御殿場まわり)', decimals=1, show=[0.5, 1]),
                  counter((1150, 560), 48.7, 'km', caption='国府津〜沼津 (熱海まわり)', decimals=1, scale=1.4, show=[0.7, 1]), M()]},
    {'frags': ['116'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [counter((680, 380), '理由その六', scale=1.4),
                  ctag((960, 650), '山を越えずに、下を掘る技術が生まれた', REASON, show=[0.25, 1]),
                  sticker('tunnel_construction', (960, 850), 260, show=[0.25, 1]), M()]},
    {'frags': ['117'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.0, bearing=-25),
     'overlays': [line(GREEN, LINES[GREEN], width=9),
                  tag(mid(LINES[GREEN], 0.5), '御殿場線: 戦時中、不要不急の線とされ単線に', GREEN, (0, -100), show=[0.15, 1]), M()]},
    {'frags': ['118'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [sticker('steam_locomotive', (960, 600), 520),
                  ctag((960, 250), '鉄道唱歌: 丹那トンネルより前に作られた歌'),
                  ctag((960, 900), '鉄道唱歌は、いまも御殿場を回る順に駅を歌う', show=[0.4, 1]), M()]},
    {'frags': ['119'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.3),
     'overlays': [photo('D52_403_Hiratsuka.jpg', 'D52 形の蒸気機関車 (写真は平塚の D52 403。山北の D52 70 ではない)'),
                  screen_tag((960, 1000), 'D52 形: 1968 年の電化で引退。山北の鉄道公園に、圧縮空気で動く D52 70', show=[0.35, 1]), M()]},
    # ---- Chapter 13: post-war, the north is chosen a third time
    {'frags': ['120'], 'chapter_start': True, 'from': FAR, 'to': dict(WIDE, center=[139.03, 35.28]),
     'overlays': [chapter('第13章', '戦後: 北は三たび選ばれる', show=[0, 0.38])] + tomei(draw=[0.42, 0.8]) +
                 [tag(GOTEMBA_IC, '東名高速道路: 北の御殿場', MAGENTA, (0, -100), show=[0.7, 1]), M(0.4)]},
    {'frags': ['121'], 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': 0.68,
     'overlays': [counter((260, 300), 454, 'm', caption='東名高速で一番高い所', prefix='約', scale=1.6),
                  counter((260, 620), 455, 'm', caption='明治の東海道線 (御殿場まわり) で一番高い所', prefix='約', scale=1.6, show=[0.4, 1]),
                  ctag((1400, 480), '東名高速と明治の東海道線: ほとんど同じ高さ', show=[0.6, 1]), M()]},
    {'frags': ['122'], 'from': dict(NORTH_VIEW, center=[139.05, 35.33]), 'to': dict(NORTH_VIEW, center=[139.02, 35.32], zoom=11.4, bearing=-25),
     'overlays': tomei(width=7) + [line(GREEN, LINES[GREEN], width=5),
                                   tag(OIMATSUDA, '大井松田', None, (0, -80)), tag(GOTEMBA_IC, '御殿場', None, (0, -80)),
                                   ctag((960, 70), '東名高速の一番の難所: 大井松田〜御殿場の急な坂と急なカーブ', show=[0.3, 1]),
                                   counter((70, 180), 1969, '年 5 月', caption='東名高速の全線がつながる', grouping=False, show=[0.72, 1]), M()]},
    {'frags': ['123'], 'from': NORTH_VIEW, 'to': dict(NORTH_VIEW, zoom=11.3), 'tint': 0.68,
     'overlays': [counter((200, 300), 1991, '年', caption='山側に、東名高速の新しい上り線', grouping=False, scale=1.5),
                  ctag((1300, 400), '東名高速の下り: 「左ルート」', show=[0.5, 1]),
                  ctag((1300, 520), '東名高速の下り: 「右ルート」', show=[0.6, 1]), M()]},
    {'frags': ['124'], 'from': dict(WIDE, center=[138.98, 35.16], zoom=10.9, pitch=55, bearing=-20),
     'to': dict(WIDE, center=[138.95, 35.15], zoom=11.0, pitch=55, bearing=-25),
     'overlays': [line(BLUE, LINES[BLUE], draw=[0.05, 0.6]),
                  tag(mid(LINES[BLUE], 0.55), '東海道新幹線: 南の山の下 (新丹那トンネル)', BLUE, (0, 110)),
                  sticker('shinkansen_n700', (1500, 260), 520, show=[0.3, 1]), M()]},
    {'frags': ['125'], 'from': dict(WIDE, center=[139.06, 35.21], zoom=11.0, pitch=62, bearing=-40),
     'to': dict(WIDE, center=[139.03, 35.2], zoom=11.2, pitch=64, bearing=-50),
     'overlays': [line(ORANGE, LINES[ORANGE], draw=[0.05, 0.6]),
                  tag(mid(LINES[ORANGE], 0.55), '真ん中の箱根の道: お正月の箱根駅伝', ORANGE, (0, -100), show=[0.3, 1]),
                  sticker('ekiden_runner_man', (1640, 820), 300, show=[0.3, 1]), M()]},
]

# ---- Chapter 14: the answer
F14 = ['136', '137', '138']
F14b = ['139', '140']
F14c = ['141', '142']
REASON_XY_L = [(480, 400), (480, 510), (480, 620)]
REASON_XY_R = [(1440, 400), (1440, 510)]


def reasons_left(show_from=(None, None, None), header=None):
    texts = ['古代: 駅と駅を結ぶ → 足柄', '理由その三: 都と鎌倉の行き来 → 箱根', '理由その四: 江戸の宿場と関所 → 箱根']
    # Each row takes the colour of the road it chose.
    o = [ctag(xy, t, c, show=[s, 1] if s else None) for xy, t, c, s in zip(REASON_XY_L, texts, [GREEN, ORANGE, ORANGE], show_from)]
    if header is not None:
        o.append(ctag((480, 280), '「どこからどこへ行くのか」が変わった', REASON, show=[header, 1] if header else None))
    return o


def reasons_right(show_from=(None, None), header=None):
    texts = ['理由その五: 坂を登れない鉄道 → 北', '理由その六: 山の下を掘る技術 → 南']
    o = [ctag(xy, t, c, show=[s, 1] if s else None) for xy, t, c, s in zip(REASON_XY_R, texts, [GREEN, BLUE], show_from)]
    if header is not None:
        o.append(ctag((1440, 280), '「何に乗って行くのか」が変わった', REASON, show=[header, 1] if header else None))
    return o


cuts += [
    {'frags': ['126'], 'chapter_start': True, 'from': FAR, 'to': dict(FAR, zoom=10.15), 'tint': 0.68,
     'overlays': [chapter('第14章', '古代の謎を解く', show=[0, 0.38]),
                  counter((620, 360), 1.6, '倍', caption='足柄を回る道にかかる時間 (計算)', decimals=1, scale=2.0, show=[0.45, 1]),
                  ctag((960, 760), '古代の人は、なぜ遠回りをした？', show=[0.6, 1]),
                  sticker('tired_walking_woman', (1600, 760), 260, show=[0.45, 1]), M(0.4)]},
    {'frags': ['127', '128'], 'from': FAR, 'to': dict(FAR, zoom=10.15),
     'overlays': [tag(ODAWARA, '小田原: 江戸の宿場', None, (0, -70)), tag(MISHIMA, '三島: 江戸の宿場', None, (0, -70)),
                  line(GOLD, FEAT['least_walk_odawara_mishima']), line(GREY, FEAT['ashigara_walk_odawara_mishima']),
                  screen_tag((960, 70), '最初の計算の前提: 江戸の宿場どうし (小田原〜三島)', show=[at(['127', '128'], 1), 1]),
                  M()]},
    {'frags': ['129', '130'], 'from': dict(FAR, zoom=10.15), 'to': ANC_VIEW,
     'overlays': [tag(ASHIGARA, '足柄峠', TERRAIN, (60, -110)),
                  tag(YOKOBASHIRI, '横走駅 (足柄の西、概略)', GREEN, (-200, -40), show=[0.3, 1]),
                  tag(SAKAMOTO, '坂本駅 (足柄の東、概略)', GREEN, (60, -90), show=[0.45, 1]),
                  screen_tag((960, 70), '古代の東海道が結んでいたのは: 駅と駅', show=[0.1, 1]),
                  M()]},
    {'frags': ['131', '132'], 'from': ANC_VIEW, 'to': dict(ANC_VIEW, zoom=11.5), 'tint': 0.68,
     'overlays': [screen_tag((960, 90), '横走駅から坂本駅まで (今の地形で計算)'),
                  ctag((480, 220), '北の足柄峠を越える', GOLD),
                  counter((200, 330), 17, 'km', caption='足柄峠を越える道の長さ', prefix='約', scale=1.4),
                  counter((200, 600), 420, 'm', caption='足柄峠を越える道で登る高さ', prefix='約', scale=1.4, show=[0.25, 1]),
                  ctag((1290, 220), '箱根の山の中を抜ける', GREY, show=[at(['131', '132'], 1), 1]),
                  counter((1160, 330), 24, 'km', caption='箱根の山の中を抜ける道の長さ', prefix='約', scale=1.4, show=[at(['131', '132'], 1, k=0.2), 1]),
                  counter((1160, 600), '1,100', 'm', caption='箱根の山の中を抜ける道で登る高さ', scale=1.4, show=[at(['131', '132'], 1, k=0.6), 1]),
                  M()]},
    {'frags': ['133'], 'from': ANC_VIEW, 'to': dict(ANC_VIEW, zoom=11.6, bearing=-20),
     'overlays': [line(GREY, YS[GREY], width=6), line(GOLD, YS[GOLD], draw=[0.2, 0.7], width=9),
                  tag(YOKOBASHIRI, '横走駅 (概略)', None, (0, -80)), tag(SAKAMOTO, '坂本駅 (概略)', None, (0, -80)),
                  tag(ASHIGARA, '条件なしで一番早い道: 足柄峠そのものを越える', GOLD, (0, -130), show=[0.6, 1]),
                  note('今の地形の上での計算。古代の道の復元ではない。駅の位置は概略'), M()]},
    {'frags': ['134'], 'from': ANC_VIEW, 'to': dict(ANC_VIEW, zoom=11.5), 'tint': CARD,
     'overlays': [counter((770, 300), '近道', scale=2.0, caption='古代の人にとっての足柄'),
                  ctag((960, 680), '古代の人にとって、足柄は遠回りではなかった'),
                  sticker('edo_traveler_man', (1580, 560), 260, show=[0.3, 1]),
                  dict(MYSTERY, show=[0, 0.3]), dict(SOLVED, show=[0.35, 1])]},
    {'frags': ['135'], 'from': ANC_VIEW, 'to': dict(ANC_VIEW, zoom=11.5), 'tint': CARD,
     'overlays': [ctag((960, 300), '最初に足柄を選んだ理由を、直接書いた記録はない'),
                  ctag((960, 420), '地形と駅の仕組みから考えると、こう説明できる', show=[0.45, 1]),
                  sticker('calculator_businessman', (960, 720), 360), SOLVED]},
    {'frags': F14, 'from': WIDE, 'to': dict(WIDE, zoom=10.35), 'tint': CARD,
     'overlays': [screen_tag((960, 70), 'ここまでの理由を、並べ直す')]
     + reasons_left(show_from=(at(F14, 1, k=0.05), at(F14, 1, k=0.35), at(F14, 1, k=0.65)), header=at(F14, 2))
     + [SOLVED]},
    {'frags': F14b, 'from': dict(WIDE, zoom=10.35), 'to': dict(WIDE, zoom=10.45), 'tint': CARD,
     'overlays': [screen_tag((960, 70), 'ここまでの理由を、並べ直す')] + reasons_left(header=0)
     + reasons_right(show_from=(0.05, 0.3), header=at(F14b, 1)) + [SOLVED]},
    {'frags': F14c, 'from': dict(WIDE, zoom=10.45), 'to': dict(WIDE, zoom=10.55), 'tint': CARD,
     'overlays': [screen_tag((960, 70), 'ここまでの理由を、並べ直す')] + reasons_left(header=0) + reasons_right(header=0)
     + [ctag((960, 770), 'ときどき割り込む: 理由その一 富士山の噴火 / 理由その二 人と馬の負担', REASON, show=[0.05, 1]),
        ctag((960, 900), '箱根の山の「東海道」が三つ: 2 つの変化が、時代ごとに重なった', REASON, show=[at(F14c, 1, k=0.1), 1]),
        SOLVED]},
    # ---- Chapter 15: ending
    {'frags': ['143'], 'chapter_start': True, 'from': FAR, 'to': {'center': [139.03, 35.2], 'zoom': 10.45, 'pitch': 52, 'bearing': -25},
     'overlays': [chapter('第15章', '山の向こうに並ぶ、三本の道', show=[0, 0.3])] + [dict(l, draw=[0.32, 0.6]) for l in three()] +
                 [tag([138.93, 35.3], '北: 足柄・御殿場', GREEN, (-300, -110), show=[0.55, 1]),
                  tag([139.03, 35.196], '中: 箱根', ORANGE, (380, -160), show=[0.62, 1]),
                  tag([139.075, 35.1], '南: 熱海・丹那', BLUE, (300, 150), show=[0.69, 1]),
                  sticker('shinkansen_n700', (330, 900), 380, show=[0.3, 1]),
                  sticker('ekiden_runner_man', (1700, 880), 240, show=[0.5, 1])]},
    {'frags': ['144', '145', '146'], 'from': {'center': [139.03, 35.2], 'zoom': 10.45, 'pitch': 52, 'bearing': -25},
     'to': {'center': [139.03, 35.2], 'zoom': 10.6, 'pitch': 52, 'bearing': -30}, 'tint': CARD,
     'overlays': [ctag((960, 220), '最後まで見ていただき、ありがとうございました'),
                  sticker('smartphone_woman', (960, 500), 300, show=[0.1, 1]),
                  ctag((960, 780), 'チャンネル登録と高評価を、よろしくお願いします', show=[at(['144', '145', '146'], 1), 1]),
                  ctag((960, 870), '「こんな地理の調査もしてほしい」というアイデアは、コメント欄へ', show=[at(['144', '145', '146'], 2), 1])]},
]

# Reason progress (理由 n/6) on every cut: 4 done when chapter 10 starts, the 5th fills in on its card (101),
# the 6th on its card (116).
_n = 4
for _c in cuts:
    if '101' in _c['frags'] or '116' in _c['frags']:
        _n += 1
        _c['overlays'] = _c['overlays'] + progress(_n, new_at=0.6)
    else:
        _c['overlays'] = _c['overlays'] + progress(_n)
assert _n == 6

base = dict(base01)
base['credits'] = [c.replace('路線：OpenStreetMap (ODbL)', '路線と東名高速の線：OpenStreetMap (ODbL)') for c in base['credits']]

if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch10_15_v0.5'
    ids = [x for c in cuts for x in c['frags']]
    assert ids == [f'{i:03d}' for i in range(89, 147)], ids
    path, wav, total = build(name, cuts, base)
    print(path, wav, round(total, 1), len(cuts), 'cuts')
