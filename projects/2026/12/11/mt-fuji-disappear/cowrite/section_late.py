"""Shared parts of the late chapters (6-9): the helpers of section_ch01.py, a map base, dots, and the writer.

    from section_late import *      # in cowrite/section_chNN.py

The helpers (tag, counter, sticker, panel, commons, quote_photo) and the timing (sb.cut_seconds, sb.audio_parts) are
section_ch01.py's, loaded as a module, so every chapter looks and times the same. A cut may carry 'pause': extra
seconds of silence after its fragments (in 0.5 s steps, made of the same gap file), for a picture that needs a beat
without words; the picture and the voice both get it.
"""
import importlib.util
import json
import math
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('section_ch01', P / 'cowrite' / 'section_ch01.py')
ch01 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ch01)
sb = ch01.sb
tag, counter, sticker, panel, commons, quote_photo = (ch01.tag, ch01.counter, ch01.sticker, ch01.panel, ch01.commons,
                                                      ch01.quote_photo)
COMMONS, IRA, RED, CARD = ch01.COMMONS, ch01.IRA, ch01.RED, ch01.CARD
VOICE = '声: VOICEVOX:雀松朱司'
GSI_PHOTO = '地図: 地理院タイル (シームレス空中写真、標高)'
OSM = '© OpenStreetMap contributors'
FUJI = [138.727363, 35.360626]          # summit
YELLOW = '#ffd84a'                      # the line toward Fuji's summit (as in the thumbnail map)
BLUE = '#4696ff'                        # sideline under quoted words (as in the opening's sign)

_map = json.loads((P / 'shots/thumb-fujimizaka-map.json').read_text())
MAPBASE = {k: v for k, v in _map.items() if k not in ('shots', 'credits')}
MAPBASE.update(fps=30, width=1920, height=1080, creditBar=True)


def seconds(c):
    return round(sb.cut_seconds(c) + c.get('pause', 0), 3)


def audio(c):
    return sb.audio_parts(c) + [sb.NARR / 'gap_short.wav'] * round(c.get('pause', 0) / 0.5)


def timeline(cuts):
    """Sets each cut's duration; returns {first fragment: (start, duration)} and the total."""
    t, at = 0.0, {}
    for c in cuts:
        c['duration'] = seconds(c)
        at[c['frags'][0]] = (t, c['duration'])
        t += c['duration']
    return at, t


def shot(c):
    s = {'duration': c['duration'], 'overlays': c['overlays']}
    for k in ('eye', 'from', 'to', 'keys', 'tint', 'ease', 'vfxIn'):
        if k in c:
            s[k] = c[k]
    if 'from' in c and 'to' not in c and 'keys' not in c:
        s['to'] = c['from']
    return s


def write(name, spec, cuts):
    (P / 'shots' / f'{name}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    out = P / 'out' / name
    out.mkdir(parents=True, exist_ok=True)
    lst = out / 'voice_concat.txt'
    lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in audio(c)))
    wav = out / f'{name}_voice.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(wav)],
                   check=True)
    print(P / 'shots' / f'{name}.json', wav, round(sum(c['duration'] for c in cuts), 2), 's')


def drop_m(a, b, k=0.13):
    """How far the ground at b sits below a's horizontal plane: curvature with refraction k (as src/earth.ts)."""
    la1, la2 = math.radians(a[1]), math.radians(b[1])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2
    d = 2 * 6371000 * math.asin(math.sqrt(h))
    return d * d / (2 * 6371000) * (1 - k)


def circle(at, r_m, n=14):
    lo, la = at
    k = 111320 * math.cos(math.radians(la))
    return [[lo + r_m * math.cos(2 * math.pi * i / n) / k, la + r_m * math.sin(2 * math.pi * i / n) / 110540]
            for i in range(n + 1)]


def dots(points, color, r_m=350, show=None, opacity=0.95):
    """Many points as one layer of small discs (a choropleth with one class)."""
    fc = {'type': 'FeatureCollection', 'features': [
        {'type': 'Feature', 'properties': {'k': 1}, 'geometry': {'type': 'Polygon', 'coordinates': [circle(p, r_m)]}}
        for p in points]}
    o = {'type': 'choropleth', 'data': fc, 'property': 'k', 'breaks': [0, 100], 'colors': [color, color], 'opacity': opacity,
         'outline': color, 'outlineWidth': 1, 'legend': False}
    if show:
        o['show'] = show
    return o


def toward(at, bearing, km, n=20):
    """A straight line from `at` along a bearing (degrees from north), `km` long, as lng/lat points."""
    lo, la = at
    out = []
    for i in range(n + 1):
        d = km * 1000 * i / n
        out.append([lo + d * math.sin(math.radians(bearing)) / (111320 * math.cos(math.radians(la))),
                    la + d * math.cos(math.radians(bearing)) / 110540])
    return out


def upscale(src, min_w=1400):
    """A copy of a small image, enlarged (LANCZOS) so a panel can show it big; returns the new project path."""
    from PIL import Image
    s = P / src
    d = s.with_name(s.stem + f'-x{min_w}' + s.suffix)
    if not d.exists():
        im = Image.open(s)
        if im.width < min_w:
            im = im.resize((min_w, round(im.height * min_w / im.width)), Image.LANCZOS)
        im.save(d, quality=92)
    return str(d.relative_to(P))
