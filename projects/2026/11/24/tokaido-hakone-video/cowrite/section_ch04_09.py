"""Chapters 4-9 (script v0.7): the 802 eruption detour, ancient post stations, Kamakura's two roads,
Muromachi and the south road, the Edo road and its checkpoint, and the fatigue/overnight check."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_builder import ROOT, build  # noqa: E402
from section_ch01_03 import (  # noqa: E402
    ASHIGARA, ASHINOKO, CARD, FEAT, FUJI, GOLD, GREY, GREEN, MISHIMA, MYSTERY, ODAWARA, ORANGE, BLUE, WIDE,
    chapter, counter, line, mid, photo, screen_tag, sticker, tag, base as BASE01)

# ---- route data
NORTH = FEAT['ashigara_walk_odawara_mishima']      # walking route over the Ashigara pass (computed, approximate)
EDO = FEAT['old_tokaido_odawara_mishima']          # Edo Tokaido (OSM)
FAST = FEAT['least_walk_odawara_mishima']          # computed fastest walk
C105 = next(f for f in json.loads((ROOT.parent / 'tokaido-hakone-least-cost' / 'tokaido_hakone_wgs84.geojson').read_text())['features']
            if f['properties']['id'] == 'corridor_105')['geometry']['coordinates']
ENERGY = json.loads((ROOT / 'out' / 'calc' / 'energy_days_40m.json').read_text())
E_TIME = next(r['line'] for r in ENERGY if r['ends'] == 'edo' and r['objective'] == 'time')
E_ENER = next(r['line'] for r in ENERGY if r['ends'] == 'edo' and r['objective'] == 'energy')

# Yusaka road (medieval ridge road), hand-traced through named points, approximate.
YUSAKA = [[139.1036, 35.2325], [139.092, 35.229], [139.077, 35.226], [139.063, 35.222], [139.049, 35.217],
          [139.040, 35.213], [139.032, 35.207], [139.025, 35.199]]
# South coastal road (Nebukawa-dori), approximate: Odawara - Nebukawa - Atami - over the hills - Mishima.
COAST = [[139.1605, 35.2486], [139.150, 35.235], [139.142, 35.215], [139.135, 35.196], [139.133, 35.178],
         [139.125, 35.158], [139.105, 35.145], [139.083, 35.110], [139.073, 35.097], [139.050, 35.115],
         [139.030, 35.125], [139.000, 35.108], [138.975, 35.090], [138.945, 35.090], [138.914, 35.119]]

# ---- places (representative points, approximate)
YOKOBASHIRI = [138.936, 35.298]
SAKAMOTO = [139.103, 35.322]
NAGAKURA = [138.889, 35.143]
OFUSA = [139.202, 35.282]
TAKENOSHITA = [138.997, 35.326]
YUMOTO = [139.1036, 35.2325]
ASHIKAWA = [139.031, 35.191]
HAKONE_JUKU = FEAT['station_hakone']
SEKISHO = [139.0275, 35.1925]
BYOBU = [139.040, 35.183]
TOMI = [139.034, 35.188]
TOYA = [139.012, 35.189]
HAKONE_GONGEN = [139.0255, 35.2047]
IZUSAN = [139.083, 35.108]
NIRAYAMA = [138.95, 35.05]
NEBUKAWA = [139.135, 35.198]
YAGURASAWA = [139.065, 35.333]
SENGOKUHARA = [139.025, 35.255]
KAWAMURA = [139.085, 35.360]
YAGA = [139.045, 35.372]
SUBASHIRI = [138.803, 35.367]
GOTEMBA = [138.935, 35.300]
SAKAWA = [139.125, 35.310]
SUGUMO = [139.065, 35.212]

# ---- cameras
NORTHV = {'center': [139.02, 35.265], 'zoom': 10.35, 'pitch': 55, 'bearing': -15}
HAKONEV = {'center': [139.04, 35.215], 'zoom': 11.2, 'pitch': 60, 'bearing': -30}
LAKEV = {'center': [139.028, 35.195], 'zoom': 13.0, 'pitch': 62, 'bearing': -25}
CARDV = dict(WIDE, zoom=10.3)


def year(xy, text, caption=None, scale=1.0, show=None, unit='年', prefix=None):
    # Years are passed as strings so they neither count up nor get a thousands separator.
    return counter(xy, text, unit, caption=caption, prefix=prefix, show=show, scale=scale)


def quote(text, source, xy=(70, 160), width=820, show=None, marks=True):
    o = {'type': 'quote', 'text': text, 'source': source, 'screen': list(xy), 'width': width, 'marks': marks}
    if show:
        o['show'] = show
    return o


def poly(coords, fill, opacity=0.3, outline=None, show=None):
    o = {'type': 'polygon', 'coords': coords, 'fill': fill, 'fillOpacity': opacity}
    if outline:
        o['outline'] = outline
        o['width'] = 3
    if show:
        o['show'] = show
    return o


def hav(a, b):
    r = 6371.0
    la1, la2 = math.radians(a[1]), math.radians(b[1])
    dla, dlo = la2 - la1, math.radians(b[0] - a[0])
    h = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def sub_km(coords, k0, k1):
    out, d = [], 0.0
    for i, p in enumerate(coords):
        if i:
            d += hav(coords[i - 1], p)
        if k0 <= d <= k1:
            out.append(p)
    return out


# The 5.27 km stretch (13.11-18.38 km from Odawara) where the Edo road leaves the 1.01x band [F04].
EDO_OFF = sub_km(EDO, 13.11, 18.38)

# ---- reason stack in the top-right corner, under the mystery tag
REASONS = ['理由1: 富士山の噴火', '理由2: 人と馬をまかなえる所', '理由3: 都と鎌倉の旅', '理由4: 宿場と関所']


def hud(n, new_at=None, mystery=True):
    """Mystery tag plus the first n reason tags. The n-th one pops in at new_at if given."""
    out = [MYSTERY] if mystery else []
    for i in range(n):
        # Right-align the stack with the mystery tag so long reasons never run off the screen edge.
        o = screen_tag((round(1830 - (26 * len(REASONS[i]) + 40) / 2), 205 + 62 * i), REASONS[i])
        if new_at is not None and i == n - 1:
            o['show'] = [new_at, 1]
        out.append(o)
    return out


def reason_card(n, text, stickers, xy_text=(960, 560)):
    big = {'type': 'counter', 'screen': [560, 300], 'value': f'理由その{"一二三四"[n - 1]}', 'scale': 1.3}
    return [big, screen_tag(xy_text, text, show=[0.15, 1])] + stickers + hud(n, new_at=0.6)


cuts = [
    # ================= Chapter 4: 富士山が道を塞いだ (card, map, map, card, card)
    {'frags': ['033'], 'chapter_start': True, 'from': dict(WIDE, center=[138.9, 35.3], zoom=10.0, bearing=-45),
     'to': dict(WIDE, center=[138.88, 35.31], zoom=10.1, bearing=-50), 'tint': CARD,
     'overlays': [chapter('第4章', '富士山が道を塞いだ', show=[0, 0.4]),
                  sticker('mt_fuji', (560, 680), 600, show=[0.42, 1]), sticker('volcano_eruption', (1450, 720), 300, show=[0.55, 1]),
                  year((1000, 300), '800', caption='富士山が噴火', scale=1.6, show=[0.45, 1])] + hud(0)},
    {'frags': ['034'], 'from': dict(NORTHV, zoom=10.6, center=[139.0, 35.3]), 'to': dict(NORTHV, zoom=10.8, center=[139.01, 35.31]),
     'overlays': [line(GREEN, NORTH),
                  tag(ASHIGARA, '× 足柄の道: 噴き出した石で塞がる', '#ff4d4d', (0, -100), show=[0.1, 1]),
                  year((70, 120), '802', caption='足柄の道が塞がれる', show=[0.05, 1]),
                  quote('廃相模国足柄路、開筥荷途', '『日本紀略』延暦 21 年 (802 年) 5 月 19 日', xy=(70, 640), width=760, show=[0.45, 1]),
                  screen_tag((450, 960), '「筥荷途 (はこねじ)」= 箱根を越える道', show=[0.7, 1])] + hud(0)},
    {'frags': ['035'], 'from': HAKONEV, 'to': dict(HAKONEV, zoom=10.9, center=[139.0, 35.22]),
     'overlays': [poly([[139.10, 35.25], [139.02, 35.30], [138.93, 35.24], [138.93, 35.14], [139.05, 35.13], [139.10, 35.25]],
                       '#ffffff', 0.18, outline='#ffffff'),
                  screen_tag((960, 200), '802 年の箱根の道: どこを通ったかは、分かっていない', show=[0.05, 1]),
                  tag([138.97, 35.27], '説: 北寄りの道', GREY, (-120, -90), show=[0.45, 1]),
                  tag([138.95, 35.15], '説: 三島の側から登る道', GREY, (-160, 90), show=[0.7, 1])] + hud(0)},
    {'frags': ['036', '037'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [year((70, 120), '803', caption='翌年の 5 月', scale=1.3),
                  quote('復足柄旧路', '『日本紀略』延暦 22 年 (803 年) 5 月 8 日', xy=(70, 420), width=700, show=[0.1, 1]),
                  screen_tag((470, 680), '東海道は、足柄の旧い道に戻る', show=[0.25, 1]),
                  sticker('edo_traveler_man', (1250, 620), 300, show=[0.15, 1]),
                  screen_tag((1000, 900), '足柄に戻した理由: 記録に書かれていない', show=[0.62, 1])] + hud(0)},
    {'frags': ['038'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': reason_card(1, '富士山の噴火が、一度だけ、東海道を箱根へ押しやった',
                             [sticker('volcano_eruption', (960, 820), 300, show=[0.2, 1])])},

    # ================= Chapter 5: 駅と、人と、馬 (card, map, card, map, card, card, map, card, card)
    {'frags': ['039'], 'chapter_start': True, 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [chapter('第5章', '駅と、人と、馬', show=[0, 0.4]),
                  sticker('horse_kiso', (960, 640), 420, show=[0.45, 1])] + hud(1)},
    {'frags': ['040'], 'from': NORTHV, 'to': dict(NORTHV, zoom=10.5, bearing=-20),
     'overlays': [line(GREEN, NORTH, draw=[0.0, 0.4]),
                  tag(NAGAKURA, '長倉駅 (概略)', None, (0, -70), show=[0.25, 1]),
                  tag(YOKOBASHIRI, '横走駅 (概略)', None, (-60, -80), show=[0.35, 1]),
                  tag(SAKAMOTO, '坂本駅 (概略)', None, (60, -80), show=[0.45, 1]),
                  screen_tag((960, 200), '道の途中に「駅家 (うまや)」', show=[0.1, 1]),
                  sticker('horse_kiso', (1650, 830), 240, show=[0.6, 1])] + hud(1)},
    {'frags': ['041'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [quote('駅ごとの馬の数を決める', '『延喜式』(10 世紀にまとめられた法の細則)', xy=(70, 300), width=820, marks=False),
                  sticker('horse_kiso', (1250, 620), 380, show=[0.2, 1])] + hud(1)},
    {'frags': ['042', '043'], 'from': dict(NORTHV, zoom=10.15), 'to': dict(NORTHV, zoom=10.0, center=[139.02, 35.28]),
     'overlays': [line(GREEN, NORTH),
                  tag(YOKOBASHIRI, '横走: 馬 20 頭', GREEN, (-120, -90), show=[0.05, 1]),
                  tag(SAKAMOTO, '坂本: 馬 22 頭', GREEN, (100, -90), show=[0.2, 1]),
                  tag(NAGAKURA, '長倉: 10 頭', None, (0, -70), show=[0.35, 1]),
                  tag(OFUSA, '小総: 12 頭', None, (0, -70), show=[0.35, 1]),
                  tag(ASHIGARA, '足柄峠', '#e9c46a', (0, -70), show=[0.05, 1]),
                  line(GREY, [YOKOBASHIRI, [138.90, 35.36], [138.86, 35.42]], draw=[0.72, 0.9]),
                  tag([138.86, 35.42], '甲斐の国へ', GREY, (0, -60), show=[0.75, 1]),
                  screen_tag((960, 1000), '『延喜式』の駅の馬の数 (駅の位置は概略)', show=[0.05, 1])] + hud(1)},
    {'frags': ['044', '045'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [sticker('horse_kiso', (520, 600), 380), sticker('edo_traveler_man', (900, 600), 260, show=[0.1, 1]),
                  screen_tag((700, 280), '馬と人を出していたのは、まわりの人々', show=[0.05, 1]),
                  year((1150, 380), '840', caption='地元の負担が重すぎる', show=[0.35, 1]),
                  screen_tag((1400, 700), '長倉の駅の受け持ち → 伊豆の国へ', show=[0.55, 1])] + hud(1)},
    {'frags': ['046'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': 0.68,
     'overlays': [year((260, 200), '864', caption='駿河郡の記録', scale=1.2),
                  counter((260, 440), 400, '人', caption='駅子 (駅で働く人)', scale=1.4, show=[0.2, 1]),
                  counter((260, 680), 60, '人', caption='伝子', scale=1.4, show=[0.35, 1]),
                  sticker('tired_walking_woman', (1250, 640), 300, show=[0.55, 1]),
                  screen_tag((1250, 300), '病や日照りで、人が足りなくなる', show=[0.6, 1])] + hud(1)},
    {'frags': ['047'], 'from': dict(WIDE, center=[139.012, 35.315], zoom=11.8, pitch=62, bearing=-30),
     'to': dict(WIDE, center=[139.012, 35.318], zoom=12.1, pitch=64, bearing=-40),
     'overlays': [line(GREEN, NORTH),
                  year((70, 120), '899', caption='関が置かれる'),
                  tag(ASHIGARA, '足柄の坂に関', '#e9c46a', (0, -110), show=[0.1, 1]),
                  screen_tag((520, 960), '信濃へ抜ける碓氷の坂にも、関', show=[0.3, 1]),
                  sticker('gatekeeper_monban', (1500, 700), 200, show=[0.55, 1]),
                  screen_tag((1100, 520), '馬や荷物を奪う盗賊の集団に備える', show=[0.6, 1])] + hud(1)},
    {'frags': ['048'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [year((70, 120), '1020', caption='『更級日記』の作者、菅原孝標女の一行'),
                  quote('まだ暁より足柄を越ゆ', '『更級日記』', xy=(70, 420), width=760, show=[0.3, 1]),
                  screen_tag((450, 700), '夜の明けきらないころ、足柄の山を越えて都へ', show=[0.6, 1]),
                  sticker('edo_traveler_man', (1300, 620), 300, show=[0.1, 1])] + hud(1)},
    {'frags': ['049'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': reason_card(2, '道は、人と馬をまかなえる所でなければ、続かなかった',
                             [sticker('horse_kiso', (760, 820), 260, show=[0.2, 1]), sticker('edo_traveler_man', (1160, 820), 180, show=[0.25, 1])])},

    # ================= Chapter 6: 鎌倉へ: 二本の東海道 (card, map, card, map, map, card, card, map, card, card)
    {'frags': ['050'], 'chapter_start': True, 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [chapter('第6章', '鎌倉へ: 二本の東海道', show=[0, 0.4]),
                  sticker('samurai', (960, 660), 300, show=[0.45, 1]),
                  screen_tag((960, 300), '12 世紀の終わり: 鎌倉に幕府', show=[0.5, 1])] + hud(2)},
    {'frags': ['051'], 'from': HAKONEV, 'to': dict(HAKONEV, zoom=11.4, center=[139.06, 35.22]),
     'overlays': [line(GREEN, NORTH, width=5),
                  line(ORANGE, YUSAKA, draw=[0.45, 0.8], width=9),
                  tag(YUMOTO, '湯本', None, (0, -70), show=[0.4, 1]),
                  tag(mid(YUSAKA, 0.45), '湯坂道 (位置は概略)', ORANGE, (0, -100), show=[0.7, 1]),
                  screen_tag((960, 200), '箱根の山を、直接越える道', show=[0.35, 1])] + hud(2)},
    {'frags': ['052'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [year((70, 120), '1180', caption='『吾妻鏡』に記された出来事'),
                  quote('箱根の湯坂を経て', '『吾妻鏡』北条時政らが甲斐へ向かおうとした', xy=(70, 420), width=800, show=[0.25, 1]),
                  sticker('samurai', (1350, 600), 300, show=[0.1, 1]),
                  screen_tag((960, 900), 'このころには、湯坂が山越えの道として知られていた', show=[0.65, 1])] + hud(2)},
    {'frags': ['053'], 'from': {'center': [139.05, 35.17], 'zoom': 10.7, 'pitch': 55, 'bearing': -20},
     'to': {'center': [139.05, 35.165], 'zoom': 10.9, 'pitch': 58, 'bearing': -25},
     'overlays': [line(ORANGE, YUSAKA),
                  tag(HAKONE_GONGEN, '箱根権現', '#e9c46a', (-80, -90), show=[0.15, 1]),
                  tag(IZUSAN, '伊豆山権現', '#e9c46a', (80, -90), show=[0.3, 1]),
                  screen_tag((960, 200), '鎌倉の将軍の「二所詣」', show=[0.05, 1])] + hud(2)},
    {'frags': ['054'], 'from': dict(NORTHV, center=[138.99, 35.31], zoom=11.3, pitch=60),
     'to': dict(NORTHV, center=[139.01, 35.315], zoom=11.6, pitch=62, bearing=-25),
     'overlays': [line(GREEN, NORTH),
                  screen_tag((960, 200), 'けれど、足柄の道も使われ続ける', show=[0.03, 1]),
                  year((70, 120), '1223', caption='『海道記』の作者、鎌倉へ', show=[0.15, 1]),
                  tag(TAKENOSHITA, '竹の下に泊まる', None, (-120, -80), show=[0.3, 1]),
                  tag(ASHIGARA, '翌日、足柄山へ', '#e9c46a', (80, -110), show=[0.45, 1]),
                  quote('足柄山に手をたてゝのぼれば', '『海道記』(1223 年)', xy=(70, 640), width=780, show=[0.5, 1])] + hud(2)},
    {'frags': ['055'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [year((70, 120), '1279', caption='阿仏尼、京から鎌倉へ'),
                  sticker('tired_walking_woman', (1400, 640), 260, show=[0.1, 1]),
                  screen_tag((1300, 900), '三島に泊まり、夜の深いうちに箱根の道へ', show=[0.2, 1]),
                  quote('あしがら山は道遠しとて、箱根路にかゝるなりけり', '『十六夜日記』', xy=(70, 420), width=900, show=[0.45, 1]),
                  screen_tag((520, 760), '足柄は遠いので、箱根の道を選んだ', show=[0.8, 1])] + hud(2)},
    {'frags': ['056'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [quote('人の足もとゞまりがたし', '『十六夜日記』湯坂の下り', xy=(70, 300), width=820),
                  sticker('person_climbing_slope', (1300, 620), 360, show=[0.15, 1]),
                  screen_tag((520, 640), '阿仏尼は、やっとの思いで箱根を越えた', show=[0.5, 1])] + hud(2)},
    {'frags': ['057'], 'from': dict(WIDE, center=[139.03, 35.27], zoom=10.4, bearing=-20),
     'to': dict(WIDE, center=[139.03, 35.27], zoom=10.55, bearing=-25),
     'overlays': [line(GREEN, NORTH), line(ORANGE, YUSAKA, width=10),
                  tag(ASHIGARA, '足柄の東海道', GREEN, (0, -100), show=[0.1, 1]),
                  tag(mid(YUSAKA, 0.5), '箱根の東海道 (湯坂道)', ORANGE, (120, 110), show=[0.25, 1]),
                  {'type': 'counter', 'screen': [120, 150], 'value': '同じ時代に、東海道が二本', 'scale': 0.75, 'show': [0.5, 1]}] + hud(2)},
    {'frags': ['058'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [screen_tag((960, 260), '箱根の道が、次第に主な道に', show=[0.05, 1]),
                  sticker('edo_traveler_man', (760, 620), 260), sticker('person_climbing_slope', (1160, 640), 300, show=[0.1, 1]),
                  screen_tag((960, 900), '足柄から箱根へ切り替わった年: 分かっていない', show=[0.45, 1])] + hud(2)},
    {'frags': ['059'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': reason_card(3, '都と鎌倉を行き来する旅が、大事になった',
                             [sticker('samurai', (760, 820), 180, show=[0.2, 1]), sticker('tired_walking_woman', (1160, 820), 170, show=[0.25, 1])])},

    # ================= Chapter 7: 室町と戦国: 関銭と火山 (map, card, map, card)
    {'frags': ['060'], 'chapter_start': True, 'from': HAKONEV, 'to': dict(HAKONEV, zoom=11.4),
     'overlays': [chapter('第7章', '室町と戦国: 関銭と火山', show=[0, 0.35]),
                  line(GREEN, NORTH, width=4), line(ORANGE, YUSAKA, width=14),
                  tag(YUMOTO, '湯本: 関銭を集める', '#e9c46a', (0, -90), show=[0.4, 1]),
                  tag(ASHIKAWA, '芦川: 関銭を集める', '#e9c46a', (-60, 90), show=[0.5, 1]),
                  screen_tag((960, 200), '宿も増え、箱根の道はますます賑わう', show=[0.7, 1])] + hud(3)},
    {'frags': ['061'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [sticker('mt_fuji', (660, 620), 600), sticker('volcano_eruption', (660, 520), 220, show=[0.15, 1]),
                  sticker('tired_walking_woman', (1350, 640), 240, show=[0.35, 1]),
                  screen_tag((860, 260), '足柄の道が寂れた理由の一つ (説): 富士山の火山の活動', show=[0.3, 1])] + hud(3)},
    {'frags': ['062'], 'from': {'center': [139.05, 35.17], 'zoom': 10.5, 'pitch': 52, 'bearing': -15},
     'to': {'center': [139.05, 35.16], 'zoom': 10.7, 'pitch': 55, 'bearing': -20},
     'overlays': [line(ORANGE, EDO, width=4),
                  line(BLUE, COAST, draw=[0.35, 0.85]),
                  tag(ODAWARA, '小田原', None, (0, -70)), tag(MISHIMA, '三島', None, (0, -70)),
                  tag([139.073, 35.097], '熱海', None, (40, 70), show=[0.55, 1]),
                  tag(mid(COAST, 0.3), '根府川通 (位置は概略)', BLUE, (150, -40), show=[0.8, 1]),
                  quote('小田原から熱海を経て、山を越え三島へ', '『根府川通見取絵図』(1807 年の写し)', xy=(70, 130), width=820, marks=False,
                        show=[0.25, 1])] + hud(3)},
    {'frags': ['063', '064'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [screen_tag((960, 230), '南の海沿いの道', show=[0.02, 1]),
                  sticker('edo_traveler_man', (560, 600), 260, show=[0.05, 1]),
                  screen_tag((960, 830), '鎌倉時代: 伊豆山への参詣の道 (と考えられている)', show=[0.1, 1]),
                  sticker('samurai', (1360, 600), 260, show=[0.45, 1]),
                  screen_tag((960, 930), '戦国時代: 北条氏が小田原と韮山の行き来に (地域の歴史資料)', show=[0.5, 1])] + hud(3)},

    # ================= Chapter 8: 中: 江戸の東海道と、道を引き寄せた関所
    {'frags': ['065'], 'chapter_start': True, 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [chapter('第8章', '中: 江戸の東海道と、道を引き寄せた関所', show=[0, 0.4]),
                  year((70, 120), '1601', caption='江戸幕府、東海道に宿場を置く', show=[0.42, 1]),
                  sticker('edo_hikyaku_courier', (700, 640), 340, show=[0.5, 1]), sticker('horse_kiso', (1150, 660), 320, show=[0.6, 1]),
                  screen_tag((920, 900), '人と馬を乗り継ぐ仕組み', show=[0.65, 1])] + hud(3)},
    {'frags': ['066'], 'from': dict(WIDE, center=[139.04, 35.19], zoom=10.6), 'to': dict(WIDE, center=[139.04, 35.19], zoom=10.75),
     'overlays': [line(ORANGE, EDO, draw=[0.0, 0.5]),
                  tag(ODAWARA, '東: 小田原宿', ORANGE, (0, -80), show=[0.3, 1]),
                  tag(MISHIMA, '西: 三島宿', ORANGE, (0, -80), show=[0.5, 1]),
                  screen_tag((960, 200), '江戸の東海道: 箱根の山の両側の宿場', show=[0.05, 1])] + hud(3)},
    {'frags': ['067'], 'from': dict(HAKONEV, center=[139.07, 35.215], zoom=11.8, bearing=-50),
     'to': dict(HAKONEV, center=[139.06, 35.21], zoom=12.0, bearing=-55),
     'overlays': [line(ORANGE, EDO),
                  tag(SUGUMO, '須雲川沿いの谷の道', ORANGE, (0, 110), show=[0.05, 1]),
                  tag(YUMOTO, '湯本', None, (0, -70), show=[0.2, 1]),
                  year((70, 120), '1431', caption='僧が箱根から谷を下り、湯本へ', show=[0.25, 1]),
                  year((70, 330), '1581', caption='北条氏が箱根峠の道の普請を命じる', show=[0.6, 1])] + hud(3)},
    {'frags': ['068'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [photo('Hakone_lake_Kusakabe_Kimbei_1890.jpg', '芦ノ湖のほとり (1890 年ごろの写真)', full=False, xy=(880, 380), width=600),
                  screen_tag((480, 160), '谷の道を、東海道の本道に', show=[0.03, 1]),
                  year((70, 260), '1618', caption='芦ノ湖のほとりに、箱根宿をつくる', prefix='', show=[0.25, 1]),
                  counter((70, 520), 50, '人', caption='小田原から移す (後の記録)', show=[0.6, 1]),
                  counter((70, 740), 50, '人', caption='三島から移す (後の記録)', show=[0.7, 1])] + hud(3)},
    {'frags': ['069'], 'from': LAKEV, 'to': dict(LAKEV, zoom=13.3, bearing=-35),
     'overlays': [line(ORANGE, EDO),
                  tag(ASHINOKO, '芦ノ湖', '#4aa3ff', (-120, -40), show=[0.05, 1]),
                  tag(BYOBU, '屏風山', '#e9c46a', (80, -80), show=[0.15, 1]),
                  tag(SEKISHO, '箱根の関所', '#ff4d4d', (-40, -120), show=[0.3, 1]),
                  year((70, 120), '1619', caption='箱根の関所が置かれる', show=[0.3, 1]),
                  screen_tag((960, 1000), '前の関を、ここへ移したという見方もある', show=[0.65, 1])] + hud(3)},
    {'frags': ['070'], 'from': LAKEV, 'to': dict(LAKEV, zoom=13.2),
     'overlays': [photo('Hakone_Sekisho_2018.jpg', '復元された箱根の関所 (2018 年)'),
                  quote('入り鉄砲に出女', '関所の決まり文句', xy=(70, 200), width=560, show=[0.1, 1]),
                  screen_tag((960, 1000), '箱根で厳しく調べたのは、江戸から出ていく女性', show=[0.45, 1])] + hud(3)},
    {'frags': ['071'], 'from': dict(LAKEV, zoom=13.4, bearing=-10), 'to': dict(LAKEV, zoom=13.0, bearing=-20),
     'overlays': [line(ORANGE, EDO),
                  tag(SEKISHO, '箱根の関所', '#ff4d4d', (-60, -110)),
                  tag(TOMI, '遠見番所 (屏風山、位置は概略)', '#e9c46a', (160, -90), show=[0.1, 1]),
                  tag(TOYA, '湖の南の岸の番所 (位置は概略)', '#e9c46a', (-200, 80), show=[0.4, 1]),
                  screen_tag((960, 200), '箱根の関所は、山ごと見張っていた', show=[0.7, 1])] + hud(3)},
    {'frags': ['072'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [sticker('calculator_businessman', (760, 600), 420), sticker('edo_traveler_man', (1250, 620), 280, show=[0.3, 1]),
                  screen_tag((960, 230), '江戸の東海道を、今の地形で歩くと？', show=[0.2, 1])] + hud(3)},
    {'frags': ['073'], 'from': dict(WIDE, zoom=10.4), 'to': dict(WIDE, zoom=10.5), 'tint': CARD,
     'overlays': [
                  counter((260, 260), 7.5, '時間', caption='江戸の東海道 (計算)', prefix='約', decimals=1, scale=1.4),
                  counter((260, 520), 6.3, '時間', caption='一番早い道 (計算)', prefix='約', decimals=1, scale=1.4, show=[0.4, 1]),
                  counter((1000, 390), 19, '% 長い', caption='江戸の東海道にかかる時間', scale=2.0, show=[0.65, 1])] + hud(3)},
    {'frags': ['074'], 'from': dict(WIDE, center=[139.04, 35.2], zoom=10.6), 'to': dict(WIDE, center=[139.04, 35.2], zoom=10.75),
     'overlays': [poly(C105[0][0], GOLD, 0.28, show=[0.35, 1])]
                 + [poly(p[0], GOLD, 0.28, show=[0.35, 1]) for p in C105[1:]]
                 + [line(GOLD, FAST, width=5), line(ORANGE, EDO, width=7),
                    tag(mid(EDO, 0.2), '江戸の東海道', ORANGE, (0, -110)),
                    screen_tag((960, 200), '一番早い道の 1.05 倍以内で歩ける帯', show=[0.4, 1]),
                    counter((70, 120), 100, '%', caption='帯に収まる江戸の東海道', show=[0.7, 1])] + hud(3)},
    {'frags': ['075'], 'from': dict(HAKONEV, center=[139.03, 35.2], zoom=11.8, bearing=-30),
     'to': dict(HAKONEV, center=[139.03, 35.195], zoom=12.1, bearing=-35),
     'overlays': [line(GOLD, FAST, width=6), line(ORANGE, EDO, width=5),
                  line('#ff4d4d', EDO_OFF, width=12, draw=[0.1, 0.45]),
                  counter((70, 120), 5.27, 'km', caption='江戸の東海道が、一番早い道から外れる長さ', decimals=2, show=[0.2, 1]),
                  tag(HAKONE_JUKU, '箱根宿', '#ff4d4d', (-140, -60), show=[0.65, 1]),
                  tag(SEKISHO, '箱根の関所', '#ff4d4d', (120, -110), show=[0.75, 1])] + hud(3)},
    {'frags': ['076'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [screen_tag((960, 200), '箱根の東の坂: 歩く体の負担を比べた研究', show=[0.02, 1]),
                  sticker('person_climbing_slope', (420, 620), 360, show=[0.1, 1]),
                  screen_tag((1150, 420), '中世の湯坂道', show=[0.25, 1]),
                  screen_tag((1150, 540), '江戸の旧街道', show=[0.3, 1]),
                  screen_tag((1150, 660), '温泉の道', show=[0.35, 1]),
                  screen_tag((1150, 820), '負担が一番少ない: 江戸の旧街道', show=[0.7, 1])] + hud(3)},
    {'frags': ['077'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': reason_card(4, '宿場と関所が、道を引き寄せた',
                             [sticker('gatekeeper_monban', (760, 800), 190, show=[0.2, 1]), sticker('edo_traveler_man', (1160, 820), 150, show=[0.25, 1])])},
    {'frags': ['078'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': 0.68,
     'overlays': [screen_tag((960, 180), '箱根の道: はじめは竹を敷いた。竹はすぐに腐る', show=[0.02, 1]),
                  year((200, 300), '1680', caption='幕府、石畳を敷く', show=[0.3, 1]),
                  counter((200, 520), 10, 'km', caption='西の坂', prefix='約', show=[0.45, 1]),
                  counter((700, 520), 2, '間', caption='石畳の幅', prefix='幅', show=[0.55, 1]),
                  counter((200, 740), 1406, '両', caption='費用 (とされる)', scale=1.3, show=[0.75, 1]),
                  sticker('edo_traveler_man', (1350, 650), 300, show=[0.1, 1])] + hud(4)},
    {'frags': ['079'], 'from': {'center': [138.95, 35.33], 'zoom': 10.0, 'pitch': 55, 'bearing': -60},
     'to': {'center': [138.93, 35.34], 'zoom': 10.15, 'pitch': 57, 'bearing': -65},
     'overlays': [poly([[138.76, 35.37], [138.82, 35.43], [139.0, 35.41], [139.15, 35.34], [139.14, 35.27], [138.95, 35.27],
                        [138.79, 35.33], [138.76, 35.37]], '#8a6a44', 0.6, show=[0.15, 1]),
                  tag(FUJI, '富士山', '#ffffff', (0, -90)),
                  year((70, 120), '1707', caption='宝永の噴火'),
                  tag(GOTEMBA, '御殿場', None, (0, -70), show=[0.4, 1]),
                  tag(ASHIGARA, '足柄', None, (0, -70), show=[0.45, 1]),
                  tag(SUBASHIRI, '小山町須走: 約 2 m 積もった場所も', '#e9c46a', (-60, -110), show=[0.65, 1]),
                  screen_tag((960, 1000), '火山灰・火山礫が厚く積もった側 (模式図)', show=[0.2, 1])] + hud(4)},
    {'frags': ['080'], 'from': dict(NORTHV, center=[139.08, 35.3], zoom=10.6, bearing=-5),
     'to': dict(NORTHV, center=[139.1, 35.29], zoom=10.8, bearing=-10),
     'overlays': [tag(SAKAWA, '酒匂川', '#4aa3ff', (0, -90), show=[0.05, 1]),
                  screen_tag((960, 200), '砂や灰が川へ流れ込み、川底を押し上げる', show=[0.1, 1]),
                  year((70, 300), '1708', caption='大雨で堤防が決壊', show=[0.4, 1]),
                  year((70, 520), '1711', caption='大きな洪水', show=[0.62, 1]),
                  year((70, 740), '1731', caption='大きな洪水', show=[0.72, 1])] + hud(4)},
    {'frags': ['081'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [sticker('mt_fuji', (760, 640), 640), sticker('edo_traveler_man', (1300, 660), 220, show=[0.2, 1]),
                  screen_tag((960, 280), '北の道は、富士山に近い道でもあった', show=[0.1, 1])] + hud(4)},
    {'frags': ['082'], 'from': dict(WIDE, center=[139.04, 35.24], zoom=10.35, bearing=-20),
     'to': dict(WIDE, center=[139.04, 35.24], zoom=10.5, bearing=-25),
     'overlays': [line(GREEN, NORTH), line(ORANGE, EDO), line(BLUE, COAST),
                  tag(NEBUKAWA, '根府川 (脇関所)', BLUE, (120, -60), show=[0.05, 1]),
                  tag(SEKISHO, '箱根 (関所)', ORANGE, (-120, 80), show=[0.05, 1]),
                  tag(YAGURASAWA, '矢倉沢', GREEN, (40, -130), show=[0.45, 1]),
                  tag(SENGOKUHARA, '仙石原', None, (-90, -60), show=[0.5, 1]),
                  tag(KAWAMURA, '川村', GREEN, (170, -30), show=[0.55, 1]),
                  tag(YAGA, '谷峨', GREEN, (-130, -90), show=[0.6, 1]),
                  screen_tag((960, 1000), '三本の道は、どれも見張られていた (位置は概略)', show=[0.75, 1])] + hud(4)},
    {'frags': ['083'], 'from': LAKEV, 'to': dict(LAKEV, zoom=13.2), 'tint': CARD,
     'overlays': [photo('Hakone_Sekisho_Lake_Ashi_2018.jpg', '箱根の関所と芦ノ湖 (2018 年)', full=False, xy=(800, 380), width=640),
                  counter((70, 300), 250, '年', caption='箱根の関所が続いた年数', prefix='約', scale=1.3),
                  year((70, 560), '1869', caption='廃止', show=[0.5, 1])] + hud(4)},

    # ================= Chapter 9: 疲れと泊まりでは、道は変わらない (card, map, card, card, card)
    {'frags': ['084'], 'chapter_start': True, 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [chapter('第9章', '疲れと泊まりでは、道は変わらない', show=[0, 0.38]),
                  sticker('edo_traveler_man', (700, 640), 300, show=[0.4, 1]), sticker('tired_walking_woman', (1200, 640), 300, show=[0.6, 1]),
                  screen_tag((960, 280), '歩く人の疲れを考えると、答えは変わる？', show=[0.62, 1])] + hud(4)},
    {'frags': ['085'], 'from': dict(WIDE, center=[139.04, 35.2], zoom=10.6), 'to': dict(WIDE, center=[139.04, 35.2], zoom=10.75),
     'overlays': [line(GOLD, E_TIME, width=12),
                  line(GREY, E_ENER, width=5, draw=[0.3, 0.75]),
                  tag(ODAWARA, '小田原', None, (0, -70)), tag(MISHIMA, '三島', None, (0, -70)),
                  tag(mid(E_TIME, 0.35), '一番早い道 (計算)', GOLD, (0, -110)),
                  tag(mid(E_ENER, 0.6), '一番疲れない道 (計算)', GREY, (60, 110), show=[0.6, 1]),
                  screen_tag((960, 200), '坂を登るほど疲れる、という式で探す', show=[0.1, 1])] + hud(4)},
    {'frags': ['086'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': 0.68,
     'overlays': [counter((260, 300), 32, 'km', caption='小田原から三島まで (平地に直すと)', prefix='約', scale=1.5),
                  counter((260, 620), 1, '日', caption='越えるのにかかる日数', scale=1.5, show=[0.45, 1]),
                  sticker('edo_traveler_man', (1300, 640), 300, show=[0.2, 1])] + hud(4)},
    {'frags': ['087'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [sticker('tired_walking_woman', (620, 640), 280), sticker('edo_traveler_man', (1000, 640), 280, show=[0.1, 1]),
                  screen_tag((800, 280), '疲れても、泊まっても、人の足なら箱根が一番', show=[0.15, 1])] + hud(4)},
    {'frags': ['088'], 'from': CARDV, 'to': dict(CARDV, zoom=10.4), 'tint': CARD,
     'overlays': [screen_tag((800, 420), '古代の東海道は、なぜ遠回りの足柄を通った？', show=[0.05, 1]),
                  sticker('smartphone_woman', (800, 720), 220, show=[0.3, 1]),
                  screen_tag((800, 980), '謎は、まだ残ったまま', show=[0.55, 1]),
                  # The corner mystery tag blinks once: hidden for a moment, then pops back in.
                  dict(MYSTERY, show=[0, 0.4], fade=0.03), dict(MYSTERY, show=[0.5, 1], fade=0.03)] + hud(4, mystery=False)},
]

base = dict(BASE01)
base['credits'] = ['地理院タイル（シームレス空中写真・標高タイル）', '路線：OpenStreetMap (ODbL)',
                   '計算: 国土地理院の標高 (20 m・40 m) と Tobler の歩行関数',
                   '駅・関所・古道の位置は概略。灰の範囲は模式図']

if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch04_09_v0.1'
    path, wav, total = build(name, cuts, base)
    print(path, wav, round(total, 1))
