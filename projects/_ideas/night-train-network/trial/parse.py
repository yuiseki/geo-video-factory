"""昔の時刻の転記を読み、夜行列車の表と「朝に着けた県庁所在地」の表を作る。

再現手順 (リポジトリの根で実行する)
  1. 「時刻表置き場」(tabletrain.blog.fc2.com) の索引 (blog-entry-934、935、2037、2038) を
     tmp/.cache/night-train-network/web/e番号.html に置く。
  2. 索引にある記事を 1 本ずつ間を空けて取り、tmp/.cache/night-train-network/tt/tt番号.html に置く。
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 projects/_ideas/night-train-network/trial/parse.py
  4. 続けて count.py、map.py を同じ囲み方で実行する。
出力は tmp/.cache/night-train-network/trains.json (転記元の時刻を含むので、公開リポジトリには置かない)。
"""
import json, os, re
from bs4 import BeautifulSoup

C = 'tmp/.cache/night-train-network'


def grids(path):
    soup = BeautifulSoup(open(path, 'rb').read(), 'lxml')
    for tb in soup.find_all('table'):
        if tb.find('table'):
            continue
        rows = tb.find_all('tr')
        if len(rows) < 5:
            continue
        g = {}
        for i, r in enumerate(rows):
            j = 0
            for c in r.find_all(['td', 'th']):
                while (i, j) in g:
                    j += 1
                s = re.sub(r'\s+', '', c.get_text())
                rs, cs = int(c.get('rowspan') or 1), int(c.get('colspan') or 1)
                for a in range(rs):
                    for b in range(cs):
                        g[(i + a, j + b)] = (s, a == 0 and b == 0)
                j += cs
        n = max(i for i, _ in g) + 1
        m = max(j for _, j in g) + 1
        yield [[g.get((i, j), ('', False)) for j in range(m)] for i in range(n)]


def hm(s):
    m = re.fullmatch(r'(\d{1,2})(\d\d)', s)
    if m and int(m[2]) < 60 and int(m[1]) < 25:
        return int(m[1]) * 60 + int(m[2])


def index():
    """記事の番号 -> (年月, [(線の区分, 列車名, 区間)])"""
    out = {}
    for n in (934, 935, 2037, 2038):
        s = BeautifulSoup(open(f'{C}/web/e{n}.html', 'rb').read(), 'lxml')
        sec = ''
        for tr in s.find_all('tr'):
            c = [x.get_text(' ', strip=True) for x in tr.find_all(['td', 'th'])]
            if len(c) > 1 and re.match(r'(19|20)\d\d/\d\d$', c[1]):
                sec = c[0]
                continue
            for a in tr.find_all('a', href=True):
                m = re.search(r'blog-entry-(\d+)', a['href'])
                y = re.search(r'(19|20)\d\d/\d\d', a.get_text())
                if m and y and len(c) > 2:
                    out.setdefault(int(m[1]), (y[0], []))[1].append((sec, c[0], c[1]))
    return out


def columns(G):
    """1 つの表 -> 列ごとの {name, no, day, ev:[駅, 着発, 分]}"""
    heads = [i for i, r in enumerate(G) if r[0][0] == '列車番号']
    if not heads:
        return []
    top = heads[0]
    end = heads[1] if len(heads) > 1 else len(G)
    body = top + 1
    while body < end and (G[body][0][0] in ('列車名', '運転日', '列車番号', '') or '発' not in G[body][1][0] and '着' not in G[body][1][0] and G[body][1][0] not in ('〃', '')):
        body += 1
    cols = []
    for j in range(2, len(G[0])):
        name = ''
        for i in range(top + 1, body):
            if G[i][0][0] == '列車名' and G[i][j][0] and G[i][j][0] not in name:
                name += G[i][j][0]
        day = ''.join(G[i][j][0] for i in range(top, body) if G[i][0][0] == '運転日')
        ev, st, mark = [], '', False
        for i in range(body, end):
            mark = mark or (not ev and G[i][j][0] in ('┓', '┏'))
            st = G[i][0][0] or st
            if '青函' in st or '航路' in st or '連絡船' in st:
                break
            t = hm(G[i][j][0]) if G[i][j][1] else None
            if t is None:
                continue
            k = '着' if '着' in G[i][1][0] else '発'
            if not ev:
                t += 1440 if t < 180 else 0
            else:
                base = ev[-1][2]
                t += (base // 1440) * 1440
                if t < base:
                    t += 1440
            ev.append([st, k, t])
        cols.append(dict(name=name, no=G[top][j][0], day=day, ev=ev, j=j, mark=mark))
    return cols


def link(cols):
    """名前の無い列 (切り離した車両) を、左にある列車へつなぐ。"""
    out = []
    order = [c['ev'] for c in cols]
    for i, c in enumerate(cols):
        if not c['ev']:
            continue
        c['branch'] = False
        t0 = c['ev'][0][2] % 1440
        if c['name']:
            # 名前のある列でも、途中の駅まで別の列車につながって来る物 (┓ の印) は、その駅の前を足す
            if c['mark']:
                s0 = c['ev'][0][0]
                for p in cols:
                    e = next((e for e in p['ev'] if e[0] == s0 and e[1] == '着' and p is not c and p['name'] and (t0 - e[2] % 1440) % 1440 <= 75), None)
                    if e and p['ev'][0] != e:
                        shift = e[2] + (t0 - e[2] % 1440) % 1440 - c['ev'][0][2]
                        c = dict(c, ev=[x for x in p['ev'] if x[2] <= e[2]] + [[a, b, t + shift] for a, b, t in c['ev']], branch=True)
                        break
            out.append(c)
            continue
        for p in reversed(cols[:i]):
            if not p['name'] or not p['ev']:
                continue
            cand = [e for e in p['ev'] if 0 <= (t0 - e[2] % 1440) % 1440 <= 75]
            if cand:
                e = cand[-1]
                shift = e[2] + (t0 - e[2] % 1440) % 1440 - c['ev'][0][2]
                ev = [x for x in p['ev'] if x[2] <= e[2]] + [[a, b, t + shift] for a, b, t in c['ev']]
                out.append(dict(name=p['name'], no=c['no'], day=c['day'] or p['day'], ev=ev, j=c['j'], branch=True))
                break
    return out


if __name__ == '__main__':
    ix = index()
    res, miss = [], []
    for n, (ym, trains) in sorted(ix.items()):
        f = f'{C}/tt/tt{n}.html'
        if not os.path.exists(f) or os.path.getsize(f) < 5000:
            miss.append((ym, n))
            continue
        for k, G in enumerate(grids(f)):
            for c in link(columns(G)):
                res.append(dict(ym=ym, entry=n, table=k, sec=sorted({t[0] for t in trains}), title=[t[1] for t in trains], **c))
    json.dump(res, open(f'{C}/trains.json', 'w'), ensure_ascii=False)
    print('列', len(res), '取れていない記事', len(miss))
    import collections
    print(collections.Counter(y for y, _ in miss))
