"""消えたスキー場と残ったスキー場の一覧を作り、記事のある所の座標と標高の記載を取る。

再現の手順:
  1. このフォルダのスクリプトを 01 から番号順に動かす。データは REPO/tmp/.cache/vanished-ski-resorts/ に置く。
  2. 02 は OSM の抽出 (osmium tags-filter、条件は 02 の冒頭) を先に作っておく。
  3. 実データを読む処理は systemd-run で メモリ 5 GB、CPU 250 % に抑えて動かす。
データ: ウィキペディア日本語版「日本のスキー場一覧」と各記事 (CC BY-SA 4.0)。二次資料。
出力: cache/wp_rows.json (一覧の行)、cache/wp_pages.json (記事の座標と基礎情報)
"""
import json, re, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/vanished-ski-resorts'
UA = {'User-Agent': 'geo-video-factory/1.0 (research script)'}
API = 'https://ja.wikipedia.org/w/api.php'


def api(**q):
    q.update(format='json', formatversion=2)
    r = urllib.request.Request(API, data=urllib.parse.urlencode(q).encode(), headers=UA)
    for a in range(8):
        try:
            with urllib.request.urlopen(r, timeout=60) as f:
                d = json.load(f)
            time.sleep(3)
            return d
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get('Retry-After') or 20 * (a + 1)))
    raise RuntimeError('429 が続く')


def main():
    src = C / 'docs/wp_list.json'
    if not src.exists():
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text(json.dumps(api(action='parse', page='日本のスキー場一覧', prop='wikitext'), ensure_ascii=False))
    t = json.loads(src.read_text())['parse']['wikitext']
    region = pref = sub = ''
    state = 'open'
    rows = []
    for l in t.split('\n'):
        m = re.match(r'^(=+)\s*(.*?)\s*=+\s*$', l)
        if m:
            n = len(m[1]); state = 'open'
            if n == 2: region = m[2]; pref = '北海道' if region == '北海道' else ''
            elif n == 3 and region != '北海道': pref = m[2]
            sub = m[2]
            continue
        if re.match(r'^\**;', l):
            state = 'closed' if re.search('廃|休|閉', l) else 'open'
            depth_closed = l.count('*', 0, 4)
            continue
        if l.startswith('*'):
            d = len(l) - len(l.lstrip('*'))
            if state == 'closed' and d <= depth_closed: state = 'open'
            body = l.lstrip('* ')
            plain = re.sub(r'<ref[^>]*/>|<ref.*?</ref>|\{\{Refnest.*?\}\}+', '', body)
            lm = re.search(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', plain)
            name = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', plain)
            key = re.split(r'[（(：:︰]', name)[0].strip()
            link = lm[1] if lm and plain.find('[[') < 3 else None
            yrs = [int(y) for y in re.findall(r'(?<!\d)(19\d\d|20\d\d)(?=[年/度])', name)]
            rows.append(dict(region=region, pref=pref, sub=sub, state=state, depth=d, name=key, text=name.strip(), link=link, years=yrs))
    (C / 'wp_rows.json').write_text(json.dumps(rows, ensure_ascii=False, indent=0))
    if (C / 'wp_pages.json').exists() and 'refetch' not in __import__('sys').argv: return print('rows', len(rows), sum(r['state'] == 'closed' for r in rows))
    out = {}
    titles = sorted({r['link'] for r in rows if r['link']})
    for i in range(0, len(titles), 20):
        d = api(action='query', titles='|'.join(titles[i:i + 20]), prop='coordinates|revisions', rvprop='content', rvslots='main', colimit='max', redirects=1)['query']
        back = {}
        for k in ('normalized', 'redirects'):
            for x in d.get(k, []): back.setdefault(x['to'], []).append(x['from'])
        for p in d['pages']:
            if p.get('missing'): continue
            c = (p.get('coordinates') or [{}])[0]
            w = p['revisions'][0]['slots']['main']['content'] if 'revisions' in p else ''
            rec = dict(title=p['title'], lat=c.get('lat'), lon=c.get('lon'), head=w[:6000], cats=re.findall(r'\[\[Category:([^\]|]+)', w))
            for k in [p['title']] + back.get(p['title'], []) + [z for b in back.get(p['title'], []) for z in back.get(b, [])]:
                out[k] = rec
    (C / 'wp_pages.json').write_text(json.dumps(out, ensure_ascii=False))
    for s in ('open', 'closed'):
        q = [r for r in rows if r['state'] == s]
        print(s, len(q), 'link', sum(bool(r['link']) for r in q), 'page', sum(r['link'] in out for r in q), 'coord', sum(bool(out.get(r['link'], {}).get('lat')) for r in q))


if __name__ == '__main__':
    main()
