"""Chapter 1 (script v0.7): Nippori, which building hid Fuji. One shot file and its voice track.

    python cowrite/section_ch01.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch01)

Made the way the Hakone video's latest chapters are (projects/2026/11/24/tokaido-hakone-video/cowrite/section_*.py):
each cut names the narration fragments it plays (work/narration-v0.7), lasts as long as they do plus the mp3's gaps,
and mixes the eye-level 3D view, photos, quote photos, illustrations and number cards. The timing helpers are the
Hakone project's section_builder, pointed at this project.

The 3D view is the opening's telephoto from the top of the slope (shots/eye-tele-focus.json, work/opening/manifest.json).
The 82 buildings that hide Fuji (work/sightline/summary.json, greedy_removal: the order that brings Fuji back fastest)
are taken away in that order: 1 (Fuji at 6 %), then 2-5 (50 %), then the rest (100 %). Later they grow back in waves.
"""
import hashlib
import importlib.util
import json
import struct
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
HAKONE = P.parents[2] / '11/24/tokaido-hakone-video/cowrite/section_builder.py'
spec_ = importlib.util.spec_from_file_location('section_builder', HAKONE)
sb = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(sb)
sb.ROOT = P
sb.NARR = P / 'work' / 'narration-v0.7'

base = json.loads((P / 'shots/eye-tele-focus.json').read_text())
EYE = base['shots'][0]['eye']
greedy = json.loads((P / 'work/sightline/summary.json').read_text())['greedy_removal']
ORDER = [g['id'] for g in greedy]
SHARE = [g['fuji_visible_share'] for g in greedy]          # share of Fuji visible after removing 1..k

CARD = 0.72           # tint behind illustration cards: the 3D view stays as a faint backdrop
RED = '#ff3020'
IRA = 'イラスト：いらすとや'
COMMONS = {c['file']: c['credit_text'] for c in json.loads((P / 'cowrite/credits-commons.json').read_text())}
SLOPE = 'assets/commons/Nippori-Fujimi-zaka_(Nishi-Nippori,_Arakawa)_01.jpg'
COMMONS[SLOPE] = '写真：Higa4 / Wikimedia Commons (CC0)'
YANESEN = '日暮里富士見坂を守る会「富士見坂通信」(fujimizaka.yanesen.org) より引用'


def tag(xy, text, show=None, color=None):
    o = {'type': 'label', 'screen': list(xy), 'text': text, 'style': 'tag', 'fade': 0.4}
    if show:
        o['show'] = show
    if color:
        o['color'] = color
    return o


def counter(xy, value, unit='', caption=None, show=None, count=None, scale=1.0, **kw):
    o = {'type': 'counter', 'screen': list(xy), 'value': value, 'unit': unit, 'scale': scale}
    if caption:
        o['caption'] = caption
    if show:
        o['show'] = show
    if count:
        o['countUp'] = count
    o.update(kw)
    return o


def sticker(name, center, width, show=None):
    with open(P / 'assets' / 'irasutoya' / f'{name}.png', 'rb') as f:
        w, h = struct.unpack('>II', f.read(24)[16:24])
    xy = (round(center[0] - width / 2), round(center[1] - width * h / w / 2))
    o = {'type': 'sticker', 'src': f'assets/irasutoya/{name}.png', 'screen': list(xy), 'width': width, 'credit': IRA, 'fade': 0.4}
    if show:
        o['show'] = show
    return o


def panel(src, caption, credit, show=None, full=True, xy=None, width=None, motion='in'):
    o = {'type': 'panel', 'src': src, 'caption': caption, 'credit': credit, 'motion': motion}
    if full:
        o['fullscreen'] = True
    else:
        o['screen'] = list(xy)
        o['width'] = width
    if show:
        o['show'] = show
    return o


def commons(name, caption, **kw):
    src = f'assets/commons/{name}'
    return panel(src, caption, COMMONS[src], **kw)


def quote_photo(name, caption, by, **kw):
    return panel(f'assets/quote/fujimizaka-yanesen/{name}', caption, f'写真：{by}撮影、{YANESEN}', **kw)


SEEN = tag((520, 40), '日暮里富士見坂の上から (計算図: 地形と 3D 都市モデル)')

cuts = [
    {'frags': ['009'], 'chapter_start': True,
     'overlays': [{'type': 'chapter', 'text': 'どのビルが、富士山を隠したのか', 'show': [0, 0.35]},
                  counter((70, 140), '2013年6月', '', caption='日暮里富士見坂から富士山が見えなくなった', show=[0.45, 1], scale=1.3)]},
    {'frags': ['010', '011'], 'tint': CARD,
     'overlays': [commons('Fuji_Kawaguchi_452.JPG', '富士山', full=False, xy=(90, 330), width=820),
                  counter((150, 120), '2013年6月22日', '', caption='富士山が世界文化遺産に', show=[0.1, 1]),
                  panel(SLOPE, '同じころ、日暮里富士見坂からは見えなくなった', COMMONS[SLOPE], full=False, xy=(1010, 330), width=820, show=[0.5, 1])]},
    {'frags': ['012'], 'tint': CARD,
     'overlays': [{'type': 'quote', 'text': '都心にある富士見坂のうち、ただひとつ地上から富士山の綺麗な姿が望めるところでした',
                   'source': '国土交通省関東地方整備局「関東の富士見百景【53】東京富士見坂」', 'marks': True, 'width': 1400, 'screen': [260, 330]}]},
    {'frags': ['013'],
     'overlays': [quote_photo('x-slope-2013-01-29-diamond.jpg', '日暮里富士見坂から見たダイヤモンド富士 (2013 年 1 月 29 日)', '清野茂樹さん', full=False, xy=(260, 150), width=1400),
                  tag((960, 1000), '毎年 1 月の終わりごろと、11 月の半ばごろ', show=[0.15, 1])]},
    {'frags': ['014'], 'overlays': [SEEN, tag((760, 560), '富士山は、このビルの裏', show=[0.3, 1])]},
    {'frags': ['015'], 'tint': CARD,
     'overlays': [sticker('kangaeru', (960, 640), 420), tag((640, 230), 'どのビルが、富士山を隠した？', show=[0.1, 1])]},
    {'frags': ['016'], 'tint': CARD,
     'overlays': [sticker('mansion', (380, 620), 400),
                  tag((1200, 330), '保存運動の記録:', show=[0.1, 1]),
                  tag((1200, 430), '千駄木のマンションが 8 階を超えたとき、', show=[0.15, 1]),
                  tag((1200, 530), '富士山が見えなくなった', show=[0.2, 1]),
                  tag((1200, 680), '日暮里富士見坂を守る会のサイトより', show=[0.25, 1])]},
    {'frags': ['017'], 'overlays': [SEEN]},
    {'frags': ['018'], 'overlays': [SEEN, tag((960, 110), '1 棟目: 坂から 400 m', show=[0.3, 1], color=RED)]},
    {'frags': ['019'], 'overlays': [SEEN, counter((70, 140), round(SHARE[0] * 100), '%', caption='見えてきた富士山 (地形だけで見える分のうち)')]},
    {'frags': ['020'], 'overlays': [SEEN, counter((70, 140), round(SHARE[4] * 100), '%', caption='見えてきた富士山 (地形だけで見える分のうち)',
                                                   **{'from': round(SHARE[0] * 100)}, count=[0.1, 0.95]),
                                     counter((70, 420), 5, '棟', caption='消した建物', **{'from': 1}, count=[0.1, 0.95])]},
    {'frags': ['021'], 'overlays': [SEEN, counter((70, 140), 100, '%', caption='見えてきた富士山 (地形だけで見える分のうち)',
                                                   **{'from': round(SHARE[4] * 100)}, count=[0.05, 0.95]),
                                     counter((70, 420), 82, '棟', caption='消した建物', **{'from': 5}, count=[0.05, 0.95])]},
    {'frags': ['022'], 'tint': 0.35,
     'overlays': [counter((260, 300), 5, '棟', caption='富士山の半分が見えるまでに消す建物', scale=1.6),
                  counter((260, 620), 82, '棟', caption='富士山の全部が見えるまでに消す建物 (坂から約 2 km の範囲)', scale=1.6, show=[0.4, 1])]},
    {'frags': ['023', '024'],
     'overlays': [quote_photo('x-slope-1990-01-01.jpg', '日暮里富士見坂から見た富士山 (1990 年 1 月 1 日)', '石川正さん', full=False, xy=(160, 260), width=1600)]},
    {'frags': ['025'], 'tint': 0.85,
     'overlays': [quote_photo('s-slope-1990-01-01.jpg', '1990 年 1 月 1 日', '石川正さん', full=False, xy=(40, 330), width=900, motion='still'),
                  quote_photo('x-slope-2013-05-08.jpg', '2013 年 5 月 8 日', '石川正さん', full=False, xy=(980, 330), width=900, show=[0.08, 1])]},
    {'frags': ['026'], 'overlays': [SEEN]},
    {'frags': ['027'], 'tint': CARD,
     'overlays': [sticker('fujisan', (960, 640), 560), tag((560, 220), '100 km 先の富士山が、なぜ東京から見える？', show=[0.15, 1])]},
]

# ---- times of each cut on the chapter's clock
t, starts = 0.0, []
for c in cuts:
    starts.append(t)
    c['duration'] = sb.cut_seconds(c)
    t += c['duration']
TOTAL = t
at = {c['frags'][0]: (s, c['duration']) for c, s in zip(cuts, starts)}


def window(frag, a, b):
    s, d = at[frag]
    return round(s + a * d, 3), round(s + b * d, 3)


SINK = 0.6     # seconds for one building to sink into the ground
gone1 = window('018', 0.6, 0.6 + SINK / at['018'][1])
a20, b20 = window('020', 0.1, 0.95)
a21, b21 = window('021', 0.05, 0.95)
back_a, back_b = window('026', 0.35, 0.95)              # "町が少しずつ高くなって": they grow back in waves


def group(ids, sink_at):
    """Sinks at sink_at, grows back in its wave at the end."""
    k = int(hashlib.md5(ids[0].encode()).hexdigest(), 16) % 8
    grow = round(back_a + k * (back_b - back_a - 0.7) / 7, 3)
    rise = [[0, 1], [sink_at, 1], [round(sink_at + SINK, 3), 0], [grow, 0], [round(grow + 0.7, 3), 1]]
    return {'ids': ids, 'rise': rise}


focus = [group([ORDER[0]], gone1[0])]
for k in range(1, 5):
    focus.append(group([ORDER[k]], round(a20 + (k - 1) * (b20 - a20 - SINK) / 3, 3)))
rest = ORDER[5:]
for k, i in enumerate(rest):
    focus.append(group([i], round(a21 + k * (b21 - a21 - SINK) / (len(rest) - 1), 3)))
# the first building (the nearest of the big ones, 400 m) is the suspect: it looks like the rest of the town until
# "1 棟目" is named, then turns one flat red (a fixed tint over the texture read as orange windows)
r0, r1 = window('018', 0.3, 0.45)
focus[0]['color'] = RED
focus[0]['glow'] = [[0, 0], [r0, 0], [r1, 1]]

spec = {k: v for k, v in base.items() if k not in ('shots', 'plateauBuildings', 'fps')}
spec['fps'] = 30
spec['width'], spec['height'] = 1920, 1080
spec['creditBar'] = True
spec['credits'] = base['credits'] + ['声: VOICEVOX:雀松朱司']
spec['plateauBuildings'] = dict(base['plateauBuildings'], manifest='work/opening/manifest.json', focus=focus)
spec['shots'] = []
for c in cuts:
    s = {'duration': c['duration'], 'eye': EYE, 'overlays': c['overlays']}
    if 'tint' in c:
        s['tint'] = c['tint']
    spec['shots'].append(s)

if __name__ == '__main__':
    import subprocess
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch01'
    (P / 'shots' / f'{name}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    out = P / 'out' / name
    out.mkdir(parents=True, exist_ok=True)
    lst = out / 'voice_concat.txt'
    lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in sb.audio_parts(c)))
    wav = out / f'{name}_voice.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(wav)], check=True)
    print(P / 'shots' / f'{name}.json', wav, round(TOTAL, 2), 's')
