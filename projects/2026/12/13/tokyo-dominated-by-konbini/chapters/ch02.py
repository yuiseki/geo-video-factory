"""Chapter 2, 立ち上げた東京: 山はどこにある (scripts/script.md).

Opens as the opening's second cut (the 23 wards rise cell by cell as the camera swings round), then names the ranges
as the narration says them, keeps a ？ on the highest peak (its name is chapter 8's answer, so it is never shown here),
sweeps over the low plains of the west and east, and ends on the wards ranked by the stores a resident can walk to.

Shots:
  A  lines 1-3  the rise, the named ranges, the ？ on the highest peak as the camera passes it
  B  line 4     the low plains: 練馬区、世田谷区 in the west, 足立区、葛飾区 in the east
  C  lines 5-6  bars: stores within a 5-minute walk, averaged over residents, by ward; 千代田区 12.2, 練馬区 2.5, about 5x
"""
import json, sys, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *

L = narration(2)
assert len(L) == 6, [l['text'] for l in L]

# --- data
TOP = db().sql("select key, n, lon, lat from walk5 order by n desc limit 1").fetchall()[0]
assert TOP[0] == '5339457731' and TOP[1] == 35  # the highest peak; its name waits for chapter 8


def peak_near(x, y, dx=0.008, dy=0.007):
    """The tallest cell near a point (not the highest peak itself): (lon, lat, n)."""
    k, n, lon, lat = db().sql(f"""select key, n, lon, lat from walk5 where abs(lon-{x})<{dx} and abs(lat-{y})<{dy}
      and key <> '{TOP[0]}' order by n desc limit 1""").fetchall()[0]
    return lon, lat, n


# the named ranges: (label, near point, label offset in px, the word in line 2 that names it or None)
RANGES = [('池袋', (139.7109, 35.7295), [-190, -60], '池袋'),
          ('新宿・歌舞伎町', (139.7030, 35.6950), [-230, -10], '新宿'),
          ('渋谷・道玄坂', (139.6975, 35.6575), [-220, 10], '渋谷'),
          ('上野', (139.7774, 35.7138), [170, -30], '上野'),
          ('新橋', (139.7583, 35.6663), [170, 30], '新橋'),
          ('日本橋・京橋', (139.7740, 35.6800), [230, -10], None)]
PEAKS = {nm: peak_near(*p) for nm, p, _, _ in RANGES}
assert all(n >= 25 for _, _, n in PEAKS.values()), PEAKS  # every named range reaches the top colour band (25〜)

wards = {r['ward']: r for r in rows('walk5_wards.csv')}
avg = {w: float(r['walk5_stores_per_resident_avg']) for w, r in wards.items()}
names = sorted(avg, key=lambda w: -avg[w])
assert names[0] == '千代田区' and round(avg['千代田区']) == 12  # 「千代田区の人は…平均で十二店」
assert names[-1] == '練馬区' and avg['練馬区'] == 2.5  # 「練馬区の人は、二店半ほど」
assert sorted(names[-3:]) == sorted(['練馬区', '足立区', '世田谷区'])  # 「西の練馬区や世田谷区、東の足立区は、低い平原」
assert round(avg['千代田区'] / avg['練馬区']) == 5  # 「五倍ちがう」
RATIO = round(avg['千代田区'] / avg['練馬区'])
label_at = {}
for w, _, at in ward_parts():
    label_at.setdefault(w, at)  # the biggest part
PLAINS = [('練馬区', [0, -40]), ('世田谷区', [0, -40]), ('足立区', [0, -40]), ('葛飾区', [0, -40])]


# --- when a word is said: VOICEVOX's own mora lengths for the line up to that word
def said_at(line, word, nth=0):
    """Seconds from the start of the line to where `word` (its nth appearance) begins."""
    s = line['speech']
    i = -1
    for _ in range(nth + 1):
        i = s.index(word, i + 1)
    if i == 0:
        return 0.0
    q = json.loads(urllib.request.urlopen(urllib.request.Request(
        f'{URL}/audio_query?' + urllib.parse.urlencode({'text': s[:i], 'speaker': VOICE['speaker']}), method='POST')).read())
    t = q['prePhonemeLength']
    for ph in q['accent_phrases']:
        for m in ph['moras']:
            t += (m.get('consonant_length') or 0) + m['vowel_length']
        if ph.get('pause_mora'):
            t += ph['pause_mora']['vowel_length']
    return round(t / VOICE['speed'], 2)


# --- shot A: the rise (as in the opening), the ranges named as they are said, the ？ passed by
A = L[:3]
at, end = timeline(A)
DA = round(end + 0.8, 2)
fa = lambda s: round(min(1, max(0, s / DA)), 4)
smooth = lambda x: x * x * (3 - 2 * x)  # the shot's ease; key t values are eased progress
key = lambda sec, cam: {'t': round(smooth(min(1, sec / DA)), 4), **cam}
CAM_RISEN = {'center': [139.725, 35.70], 'zoom': 11.1, 'pitch': 58, 'bearing': -28}  # where the opening's cut ends
CAM_RANGES = {'center': [139.735, 35.70], 'zoom': 11.25, 'pitch': 60, 'bearing': -8}  # all six ranges in view
CAM_PASS = {'center': [139.722, 35.722], 'zoom': 11.9, 'pitch': 62, 'bearing': 18}  # swinging past the ？
t_rise = (0.8, at[0][1] + 0.2)  # the cells rise while line 1 is said
keysA = [key(0, TOKYO), key(at[0][1] * 0.35, {**TOKYO, 'zoom': 10.6, 'pitch': 35}), key(at[0][1] + 0.3, CAM_RISEN),
         key(at[1][1], CAM_RANGES), key(DA, CAM_PASS)]
ovA = [{**CELLS, 'rise': [fa(t_rise[0]), fa(t_rise[1])]}]
for nm, _, off, word in RANGES:
    lon, lat, _ = PEAKS[nm]
    t = at[1][0] + said_at(A[1], word) if word else at[1][1] - 0.3  # 日本橋・京橋 is not said: after 新橋
    ovA.append({'type': 'label', 'at': pt(lon, lat), 'text': nm, 'offset': off, 'leader': True, 'show': [fa(t), 1]})
T_Q = at[2][0] + said_at(A[2], '一番高い山')
ovA.append({'type': 'label', 'at': pt(TOP[2], TOP[3]), 'text': '？', 'style': 'tag', 'color': ACCENT, 'offset': [70, -170],
            'leader': True, 'show': [fa(T_Q), 1]})
shotA = {'duration': DA, 'keys': keysA, 'ease': 'smooth', 'lines': line_specs(A, at), 'overlays': ovA}

# --- shot B: the low plains, west then east, each ward named as it is said
B = L[3:4]
at, end = timeline(B)
DB = round(end + 0.9, 2)
fb = lambda s: round(min(1, max(0, s / DB)), 4)
CAM_WEST = {'center': [139.64, 35.68], 'zoom': 11.15, 'pitch': 55, 'bearing': -40}
CAM_EAST = {'center': [139.80, 35.73], 'zoom': 11.15, 'pitch': 55, 'bearing': 20}
ovB = [CELLS]
for w, off in PLAINS:
    t = at[0][0] + said_at(B[0], w) if w in B[0]['speech'] else at[0][0] + said_at(B[0], '足立区') + 0.6  # 葛飾区 is not said
    ovB.append({'type': 'label', 'at': label_at[w], 'text': w, 'style': 'tag', 'color': '#ffffff', 'offset': off, 'show': [fb(t), 1]})
shotB = {'duration': DB, 'from': CAM_WEST, 'to': CAM_EAST, 'ease': 'inOut', 'vfxIn': {'type': 'crossfade', 'duration': 0.6},
         'lines': line_specs(B, at), 'overlays': ovB}

# --- shot C: the wards ranked by the stores a resident can walk to; the two ends counted as they are said
C = L[4:]
at, end = timeline(C)
DC = round(end + 1.2, 2)
fc = lambda s: round(min(1, max(0, s / DC)), 4)
T_CHIYODA = at[0][0] + said_at(C[0], '千代田区')
T_NERIMA = at[0][0] + said_at(C[0], '練馬区')
T_RATIO = at[1][0] + said_at(C[1], '五倍')
shotC = {'duration': DC, 'from': {**TOKYO, 'zoom': 10.5}, 'to': {**TOKYO, 'zoom': 10.6}, 'tint': 0.75,
         'vfxIn': {'type': 'swipe', 'duration': 0.5}, 'lines': line_specs(C, at), 'overlays': [
    {'type': 'bars', 'labels': names, 'values': [[avg[w] for w in names]], 'highlight': [names.index('千代田区')],
     'showValues': True, 'decimals': 1, 'unit': '店', 'caption': '住む人から見た、歩いて5分で行けるコンビニの平均',
     'screen': [1000, 40], 'width': 860, 'height': 960, 'show': [0, 1]},
    {'type': 'counter', 'screen': [90, 140], 'caption': '千代田区に住む人', 'value': avg['千代田区'], 'decimals': 1, 'unit': '店',
     'countUp': [fc(T_CHIYODA), fc(T_CHIYODA + 1.2)], 'show': [fc(T_CHIYODA - 0.2), 1]},
    {'type': 'counter', 'screen': [90, 400], 'caption': '練馬区に住む人', 'value': avg['練馬区'], 'decimals': 1, 'unit': '店',
     'countUp': [fc(T_NERIMA), fc(T_NERIMA + 1.0)], 'show': [fc(T_NERIMA - 0.2), 1]},
    {'type': 'counter', 'screen': [90, 660], 'caption': '千代田区と練馬区の、コンビニの近さの差', 'prefix': '約', 'value': RATIO,
     'unit': '倍', 'scale': 1.25, 'show': [fc(T_RATIO - 0.2), 1]}]}

write(2, [shotA, shotB, shotC])
