"""What every chapter builder (chapters/chNN.py) shares: the data, the colours, the overlay helpers, the narration.

A chapter builder imports this, makes its shots, and calls write(N, shots). chapters/build.sh N runs it, renders the
chapter and copies the video to chapters/candidates/chNN.mp4. See chapters/README.md.

The narration of chapter N is the "> " lines under "## N." in scripts/script.md, with the reading fixes of
narration/fixes.json applied (the same plan() as narration/narrate.py), so the video says what the checked
transcription heard. Each line's length comes from VOICEVOX itself (cached in work/tts_lengths.json), so motions can be
timed from the words, as in trial/make_opening_shot.py.
"""
import csv, importlib.util, io, json, os, re, urllib.parse, urllib.request, wave
from pathlib import Path
import duckdb

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[3]
TOOLS = P.parents[2] / '11/24/tokaido-hakone-video/cowrite/narration'
VOICE = {'speaker': 52, 'speed': 1.0}  # the opening's voice and speed
URL = 'http://127.0.0.1:50021'

COL = {'familymart': '#139a48', 'seven': '#f0662a', 'lawson': '#2a6fd6', 'ministop': '#8b949e', 'daily': '#8b949e',
       'other': '#8b949e', 'tie': '#8b949e'}  # same as the opening and thumbnails; grey for the small chains and ties
NAME = {'seven': 'セブン-イレブン', 'familymart': 'ファミリーマート', 'lawson': 'ローソン', 'other': 'その他', 'tie': '同数'}
ACCENT = '#ffee54'  # yellow: the one thing to look at (the renderer's accent for bars and scatter)
ALL = [0, 1]

TOKYO = {'center': [139.735, 35.69], 'zoom': 10.35, 'pitch': 0, 'bearing': 0}
RAISED = {'center': [139.725, 35.70], 'zoom': 11.1, 'pitch': 58, 'bearing': -20}
CELLS = {'type': 'choropleth', 'src': 'work/opening/cells.geojson', 'property': 'n', 'breaks': [0, 1, 4, 8, 15, 25],
         'colors': ['#303039', '#3b5b92', '#4f8fc0', '#7cc4c9', '#f2eeba', '#ff7a45'], 'extrude': True, 'heightProperty': 'n',
         'heightScale': 70, 'opacity': 0.92, 'outlineWidth': 0,
         'legend': {'title': '歩いて5分で行けるコンビニ', 'unit': '店', 'labels': ['0', '1〜3', '4〜7', '8〜14', '15〜24', '25〜'], 'position': 'top-left'}}

CREDITS = ['店の位置：AllThePlaces (CC0)、歩いて5分の範囲：OpenStreetMap contributors (Valhalla)',
           '人口：国勢調査 2020 (250m メッシュ)、昼の人：国土交通省 人流オープンデータ、乗降客数：国土数値情報 (駅別乗降客数)',
           '区と町の境界：e-Stat 国勢調査 境界データ、用途地域：国土交通省 都市計画決定 GIS データ (CC BY 4.0)、声：VOICEVOX:雀松朱司']

_db = None
def db():
    """chocho.duckdb (work/, git keeps it out): atp, st5 (stores, EPSG:6677), iso (walking reaches), walk5, w5d, cho, ..."""
    global _db
    if _db is None:
        _db = duckdb.connect(str(P / 'work' / 'chocho.duckdb'), read_only=True)
        _db.sql("load spatial; set geometry_always_xy=true")
    return _db


def rows(name):
    return list(csv.DictReader(open(P / 'results' / name, encoding='utf-8')))


to4326 = lambda g: f"ST_Transform({g},'EPSG:6677','EPSG:4326')"
in6677 = lambda x, y: f"ST_Transform(ST_Point({x},{y}),'EPSG:4326','EPSG:6677')"
pt = lambda x, y: [round(x, 6), round(y, 6)]


def ring(geojson):
    g = json.loads(geojson) if isinstance(geojson, str) else geojson
    if g['type'] == 'MultiPolygon':
        g = {'type': 'Polygon', 'coordinates': max(g['coordinates'], key=lambda p: len(p[0]))}
    return [pt(x, y) for x, y in g['coordinates'][0]]


def dot(x, y, color, r=9, outline='#ffffff', show=ALL):
    """A round marker of radius r metres on the map (a store, a house)."""
    gj = db().sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(x, y)},{r},6)')})").fetchall()[0][0]
    return {'type': 'polygon', 'coords': ring(gj), 'fill': color, 'fillOpacity': 1, 'outline': outline, 'width': 3, 'show': show}


def circle(x, y, r):
    return ring(db().sql(f"select ST_AsGeoJSON({to4326(f'ST_Buffer({in6677(x, y)},{r},24)')})").fetchall()[0][0])


def stores_within(x, y, r):
    """[(chain, lon, lat, metres)] within r metres of a point, nearest first."""
    return db().sql(f"""select chain, ST_X({to4326('g')}), ST_Y({to4326('g')}), ST_Distance(g,{in6677(x, y)}) d
      from st5 where ST_DWithin(g,{in6677(x, y)},{r}) order by d""").fetchall()


def reach(key):
    """A cell's walking 5-minute reach: (ring, (lon, lat) of the cell, [(chain, lon, lat)] of the stores in it, north first)."""
    gj, x, y = db().sql(f"select ST_AsGeoJSON({to4326('g')}), lon, lat from iso where key='{key}'").fetchall()[0]
    st = db().sql(f"""select s.chain, ST_X({to4326('s.g')}), ST_Y({to4326('s.g')}) from st5 s, iso i
      where i.key='{key}' and ST_Contains(i.g, s.g) order by ST_Y(s.g) desc""").fetchall()
    return ring(gj), (x, y), st


def ward_parts():
    """[(ward, ring, (lon, lat) inside it)] for every part over 0.3 km², biggest part of each ward first."""
    parts = db().sql(f"""with u as (select ward, unnest(ST_Dump(ST_Union_Agg(ST_Transform(g,'EPSG:4326','EPSG:6677')))) d from cho group by ward)
      select ward, ST_AsGeoJSON({to4326('ST_ExteriorRing(ST_SimplifyPreserveTopology(d.geom, 60))')}),
        ST_X({to4326('ST_PointOnSurface(d.geom)')}), ST_Y({to4326('ST_PointOnSurface(d.geom)')}), ST_Area(d.geom) a
      from u where ST_Area(d.geom) > 3e5 order by ward, a desc""").fetchall()
    return [(w, [pt(a, b) for a, b in json.loads(gj)['coordinates']], pt(x, y)) for w, gj, x, y, _ in parts]


def ward_leader():
    """{ward: 'seven' | 'familymart' | 'lawson' | 'tie'} by the stores in the ward (results/walk5_wards.csv)."""
    out = {}
    for r in rows('walk5_wards.csv'):
        k = {ch: int(r[ch]) for ch in ('seven', 'familymart', 'lawson')}
        best = sorted(k.values())[-2:]
        out[r['ward']] = 'tie' if best[0] == best[1] else max(k, key=k.get)
    return out


# --- photos (work/photos/, credits in photos.md)
_meta = None
def photo(n, caption=None, screen=(1300, 120), width=560, height=420, show=ALL, **kw):
    """A photo card; the credit (author, licence) is read from work/photos/meta.json."""
    global _meta
    if _meta is None:
        _meta = json.load(open(P / 'work' / 'photos' / 'meta.json', encoding='utf-8'))
    m = _meta[str(int(n))]
    author = re.sub(r'<[^>]+>', '', m['artist']).strip()
    return {'type': 'panel', 'src': f'work/photos/{int(n):02d}.jpg', 'caption': caption, 'credit': f"{author}、{m['lic']}",
            'screen': list(screen), 'width': width, 'height': height, 'motion': kw.pop('motion', 'in'), 'show': show, **kw}


def legend(chains=('seven', 'familymart', 'lawson'), x=200, y=330, show=ALL):
    """Chain colour tags (a tag is centred on its screen point)."""
    return [{'type': 'label', 'screen': [x, y + 64 * i], 'text': NAME[ch], 'style': 'tag', 'color': COL[ch], 'show': show}
            for i, ch in enumerate(chains)]


# --- narration
def _load(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f'{name}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def narration(ch):
    """The lines of chapter ch: [{'text', 'speech', 'sec', 'pause'}]; pause is True for a "> (間)" before the line."""
    md = (P / 'scripts' / 'script.md').read_text(encoding='utf-8')
    m = re.search(rf'^## {ch}\. .*?$(.*?)(?=^## )', md, re.M | re.S)
    assert m, f'no chapter {ch} in scripts/script.md'
    mf = _load('make_fragments')
    all_frags = [f for f in mf.fragments(md) if f['text'] != '(間)']
    plans = mf.plan(all_frags, json.load(open(P / 'narration' / 'fixes.json', encoding='utf-8')))
    by_text = {f['text']: plans[f['id']]['synth'] for f in all_frags}
    out, pause = [], False
    for line in m.group(1).splitlines():
        if not line.startswith('> '):
            continue
        text = re.sub(r'\[[^\]]*\]', '', line[2:]).strip()
        if text == '(間)':
            pause = True
            continue
        speech = by_text[text]
        out.append({'text': text, 'speech': speech, 'sec': seconds(speech), 'pause': pause})
        pause = False
    return out


_lengths = None
def seconds(speech):
    """How long VOICEVOX takes to say it (cached by text, voice and speed)."""
    global _lengths
    path = P / 'work' / 'tts_lengths.json'
    if _lengths is None:
        _lengths = json.load(open(path, encoding='utf-8')) if path.exists() else {}
    key = f"{VOICE['speaker']}|{VOICE['speed']}|{speech}"
    if key not in _lengths:
        q = json.loads(urllib.request.urlopen(urllib.request.Request(
            f'{URL}/audio_query?' + urllib.parse.urlencode({'text': speech, 'speaker': VOICE['speaker']}), method='POST')).read())
        q['speedScale'] = VOICE['speed']
        wav = urllib.request.urlopen(urllib.request.Request(f"{URL}/synthesis?speaker={VOICE['speaker']}",
            data=json.dumps(q).encode(), headers={'Content-Type': 'application/json'})).read()
        with wave.open(io.BytesIO(wav)) as f:
            _lengths[key] = round(f.getnframes() / f.getframerate(), 3)
        # several chapters are built at once: merge with what others wrote, then swap the file in whole
        if path.exists():
            _lengths = {**json.load(open(path, encoding='utf-8')), **_lengths}
        tmp = path.with_suffix(f'.{os.getpid()}.tmp')
        json.dump(_lengths, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        os.replace(tmp, path)
    return _lengths[key]


def timeline(lines, start=0.4, gap=0.45, pause=1.2):
    """Lays lines end to end: [(at, end)] in seconds, and the time the last line ends. A (間) adds `pause`."""
    t, out = start, []
    for i, ln in enumerate(lines):
        if i:
            t += gap
        if ln['pause']:
            t += pause
        out.append((round(t, 2), round(t + ln['sec'], 2)))
        t += ln['sec']
    return out, round(t, 2)


def line_specs(lines, at):
    """The shot's `lines`: each at its own start (seconds into the shot), spoken with the fixed reading."""
    return [{'at': a, 'text': ln['text'], 'speech': ln['speech']} for ln, (a, _) in zip(lines, at)]


# --- transitions
def _kind(shot):
    types = {o['type'] for o in shot.get('overlays', [])}
    if types & {'bars', 'scatter', 'chart'}:
        return 'chart'
    if any(o['type'] == 'panel' and (o.get('fullscreen') or o.get('expand')) for o in shot.get('overlays', [])):
        return 'photo'
    return 'map'


def _cam(shot):
    c = shot.get('from') or shot.get('to') or {}
    return c.get('center'), c.get('zoom', 0)


def _km(a, b):
    import math
    dx = (a[0] - b[0]) * 111.32 * math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot(dx, (a[1] - b[1]) * 110.57)


def transition(prev, shot):
    """The shot's vfxIn from what changes since the previous shot (None: a plain cut, the camera carries on)."""
    pk, k = _kind(prev), _kind(shot)
    (pc, pz), (c, z) = _cam(prev), _cam(shot)
    if k == 'photo':
        return {'type': 'swipe', 'duration': 0.7}
    if k == 'chart':
        return {'type': 'tile', 'duration': 0.9, 'params': {'shape': 'hex', 'count': 12}} if pk != 'chart' else {'type': 'crossfade', 'duration': 0.5}
    if pk != 'map':
        return {'type': 'slit-scan', 'duration': 0.8}
    if pc and c and _km(pc, c) > 1.5:
        return {'type': 'circle', 'duration': 0.9, 'params': {'at': list(c)}}
    if z - pz > 2:
        return {'type': 'crosszoom', 'duration': 0.7}
    return None


def assign_transitions(shots):
    """Replaces every shot's vfxIn by transition(); the first shot of a chapter has none. One kind never twice in a row."""
    last = None
    for i, s in enumerate(shots):
        v = transition(shots[i - 1], s) if i else None
        if v and last and v['type'] == last and v['type'] != 'crossfade':
            v = {'type': 'crossfade', 'duration': 0.5}
        if v:
            s['vfxIn'] = v
        else:
            s.pop('vfxIn', None)
        last = v['type'] if v else None
    return shots


# --- output
def write(ch, shots, credits=()):
    assign_transitions(shots)
    doc = {
        'width': 1920, 'height': 1080, 'fps': 30, 'base': 'seamlessphoto', 'world': False, 'dem': 'gsi',
        'exaggeration': 1, 'hillshade': False, 'saturation': -0.35, 'contrast': 0.05, 'creditBar': True, 'subtitles': False,
        'credits': CREDITS + list(credits),
        'voices': {'n': {'speaker': VOICE['speaker'], 'name': '雀松朱司', 'speed': VOICE['speed'], 'color': '#ffffff'}},
        'tts': {'url': URL, 'padStart': 0.0, 'pause': 0.0, 'padEnd': 0.6, 'wrap': 24},
        'shots': shots,
    }
    out = P / 'chapters' / f'ch{ch:02d}.json'
    json.dump(doc, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    total = sum(s['duration'] for s in shots)
    print(f'ch{ch:02d}: {len(shots)} shots, {total:.1f} s -> {out.relative_to(P)}')
