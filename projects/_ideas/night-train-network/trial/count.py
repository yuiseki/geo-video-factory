"""parse.py の表から、朝に着けた県庁所在地と、夜行列車の本数を数える。

数え方は research/findings.md の「数え方」に、計算の前に書いた物。
出力: trial/out/capitals.csv (年、出る街、県庁所在地、着く時刻の早い物、列車)、
      trial/out/sensitivity.csv、trial/out/trains-per-year.csv
"""
import collections, csv, json, re

C = 'tmp/.cache/night-train-network'
O = 'projects/_ideas/night-train-network/trial/out'
CAP = dict(zip(
    '札幌 青森 盛岡 仙台 秋田 山形 福島 水戸 宇都宮 前橋 浦和 千葉 東京 横浜 新潟 富山 金沢 福井 甲府 長野 岐阜 静岡 名古屋 津 大津 京都 大阪 神戸 奈良 和歌山 鳥取 松江 岡山 広島 山口 徳島 高松 松山 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島'.split(),
    '札幌 青森 盛岡 仙台 秋田 山形 福島 水戸 宇都宮 前橋 浦和 千葉 東京 横浜 新潟 富山 金沢 福井 甲府 長野 岐阜 静岡 名古屋 津 大津 京都 大阪 神戸 奈良 和歌山 鳥取 松江 岡山 広島 山口 徳島 高松 松山 高知 博多 佐賀 長崎 熊本 大分 宮崎 西鹿児島'.split()))
ST = {v: k for k, v in CAP.items()}
ST.update({'三ノ宮': '神戸', '鹿児島中央': '鹿児島', '上野': '東京', '新宿': '東京', '新大阪': '大阪', '天王寺': '大阪', '湊町': '大阪', '品川': '東京'})
ORG = {'東京': {'東京', '上野', '新宿'}, '大阪': {'大阪', '新大阪', '天王寺', '湊町'}}
H = 60


# 1977 年以後の転記にもそろっている線の区分。年ごとの本数は、これにそろえて比べる
COMMON = {'東海道', '東海道・山陽', '山陽', '山陽・鹿児島', '山陽・長崎', '山陽・日豊', '北陸', '信越', '上越', '羽越', '上越・羽越', '東北', '奥羽', '津軽海峡'}


def night(t):
    """24 時から 4 時をまたいで走る列車。青函連絡船の便だけの列と、時刻の並びが乱れた列は除く。"""
    a, b = t['ev'][0], t['ev'][-1]
    return a[2] <= 25 * H and b[2] >= 28 * H and b[2] - a[2] <= 30 * H and {a[0], b[0]} != {'青森', '函館'}


def regular(t):
    """運転日の欄が空で、季節と臨時の番号 (51 号から後、列車番号の 6000、8000、9000 番台) でない物。"""
    n = re.sub(r'\D', '', t['no'])
    if t['title'] == ['臨時列車'] or len(n) == 4 and n[0] in '689':
        return False
    m = re.search(r'(\d+)号', t['name'].translate(str.maketrans('０１２３４５６７８９', '0123456789')))
    return t['day'] == '' and not (m and int(m[1]) >= 51)


def reach(trains, org, d0=18 * H, d1=25 * H, a0=28 * H, a1=33 * H):
    got = {}
    for t in trains:
        dep = [e[2] for e in t['ev'] if e[0] in ORG[org] and d0 <= e[2] <= d1]
        if not dep:
            continue
        for s, k, m in t['ev']:
            c = ST.get(s)
            if c and c != org and a0 <= m <= a1 and m > max(dep):
                if c not in got or m < got[c][0]:
                    got[c] = (m, t['name'], max(dep))
    return got


def dedupe(ts):
    """同じ列車が複数の記事に出るので、列車番号と名前でまとめ、駅の多い方を残す。"""
    d = {}
    for t in ts:
        k = (re.sub(r'\W', '', t['name']), re.sub(r'\D', '', t['no']))
        if k not in d or len(t['ev']) > len(d[k]['ev']):
            d[k] = t
    return list(d.values())


def load():
    by = collections.defaultdict(list)
    for t in json.load(open(f'{C}/trains.json')):
        by[t['ym']].append(t)
    return by


# 転記にそろっている年 (線が欠ける年は使わない)
YEARS = '1961/11 1964/11 1969/02 1971/10 1973/07 1975/04 1978/11 1981/08 1983/01 1985/07 1987/01 1990/06 1993/11 1996/12 1999/08 2002/07 2005/02'.split()

if __name__ == '__main__':
    by = load()
    f = lambda m: f'{m // 60 % 24}:{m % 60:02d}'
    w = csv.writer(open(f'{O}/capitals.csv', 'w'), lineterminator='\n')
    w.writerow('年月 出る街 県庁所在地 着 出 列車'.split())
    s = csv.writer(open(f'{O}/sensitivity.csv', 'w'), lineterminator='\n')
    s.writerow('年月 出る街 基本 出発24時まで 8時まで着 10時まで着 12時まで着 出発16時から'.split())
    n = csv.writer(open(f'{O}/trains-per-year.csv', 'w'), lineterminator='\n')
    n.writerow('年月 夜をまたぐ定期列車_片道_線をそろえた 特急 急行準急快速 全部の線 東京か大阪を夜に出る_線をそろえた'.split())
    for ym in YEARS:
        ts = [t for t in by[ym] if regular(t)]
        for o in ORG:
            r = reach(ts, o)
            for c, (m, nm, d) in sorted(r.items(), key=lambda x: x[1][0]):
                w.writerow([ym, o, c, f(m), f(d), nm])
            v = [len(r)] + [len(reach(ts, o, **k)) for k in (dict(d1=24 * H), dict(a1=32 * H), dict(a1=34 * H), dict(a1=36 * H), dict(d0=16 * H))]
            s.writerow([ym, o] + v)
            print(ym, o, v, ' '.join(f'{c}{f(x[0])}' for c, x in sorted(r.items(), key=lambda x: x[1][0])))
        allt = dedupe([t for t in ts if night(t) and not t['branch']])
        nt = [t for t in allt if set(t['sec']) & COMMON]
        ex = [t for t in nt if any(k in t['name'] for k in ('急行', '準急', '快速')) or any(k in ' '.join(t['title']) for k in ('急行', '準急', '快速')) and '特急' not in ' '.join(t['title'])]
        org = [t for t in nt if any(e[0] in ORG['東京'] | ORG['大阪'] and 18 * H <= e[2] <= 25 * H for e in t['ev'])]
        n.writerow([ym, len(nt), len(nt) - len(ex), len(ex), len(allt), len(org)])
        print(ym, '本数', len(nt), '全線', len(allt), '東京大阪発', len(org))

    # 比べる年の列車の一覧。東京か大阪を夜に出て、4 時から後も走る列車
    w = csv.writer(open(f'{O}/night-trains.csv', 'w'), lineterminator='\n')
    w.writerow('年月 列車 列車番号 出る街の駅 出 終わりの駅 着 種類 朝に着く県庁所在地'.split())
    for ym in ('1973/07', '1987/01', '2005/02'):
        seen = set()
        for t in by[ym]:
            if not regular(t) or t['ev'][-1][2] < 28 * H:
                continue
            for o in ORG:
                d = [e for e in t['ev'] if e[0] in ORG[o] and 18 * H <= e[2] <= 25 * H]
                k = (o, re.sub(r'\W', '', t['name']), re.sub(r'\D', '', t['no']), t['ev'][-1][0])
                if d and k not in seen:
                    seen.add(k)
                    c = reach([t], o)
                    kind = '急行・快速' if any(x in t['name'] for x in ('急行', '快速')) else '寝台特急' if t['title'][0].startswith('寝台') else '特急か急行'
                    w.writerow([ym, t['name'], t['no'], d[-1][0], f(d[-1][2]), t['ev'][-1][0], f(t['ev'][-1][2]), kind, '・'.join(sorted(c, key=lambda x: c[x][0]))])

    # 1973 年の「出る街と県庁所在地の組」が、いつまで残ったか
    cap = {(ym, o): set(reach([t for t in by[ym] if regular(t)], o)) for ym in YEARS for o in ORG}
    # 2005 年 2 月にも残った組の最後。列車の廃止の年月 (二次資料、findings.md)
    LAST = {('東京', c): v for v, cs in {'2008/03 銀河': '岐阜 大津 京都 大阪', '2009/03 はやぶさと富士': '広島', '2009/03 ムーンライトながら': '名古屋', '2009/03 ムーンライトえちご': '新潟',
            '2010/03 北陸と能登': '富山 金沢', '2014/03 あけぼの': '秋田', '2006/03 出雲': '鳥取', 'いま サンライズ': '岡山 高松'}.items() for c in cs.split()}
    LAST.update({('大阪', c): v for v, cs in {'2008/03 なはとあかつき': '福岡 熊本 佐賀 長崎', '2005/10 彗星': '大分', '2012/03 日本海ときたぐに': '富山 新潟 秋田', 'いま サンライズ': '静岡 横浜 東京'}.items() for c in cs.split()})
    # 新幹線だけで乗り換えずに行けるようになった年 (駅が県庁のある市に無い所と、在来線への乗り換えが要る所は空)
    SHIN = {'東京': dict(名古屋=1964, 京都=1964, 大阪=1964, 岡山=1972, 広島=1975, 福島=1982, 仙台=1982, 盛岡=1982, 新潟=1982, 山形=1992, 秋田=1997, 長野=1997, 青森=2010, 富山=2015, 金沢=2015, 福井=2024),
            '大阪': dict(東京=1964, 横浜=1964, 静岡=1964, 広島=1975, 福岡=1975, 熊本=2011)}
    # 通る JR の旅客会社の数 (1973 年に朝に着けた列車の道筋で数えた)
    JR = {'東京': dict(名古屋=2, 岐阜=2, 津=2, 大津=3, 京都=3, 大阪=3, 岡山=3, 広島=3, 鳥取=3, 松江=3, 福島=1, 仙台=1, 盛岡=1, 青森=1, 山形=1, 秋田=1, 新潟=1, 長野=1, 富山=2, 金沢=2, 福井=2),
          '大阪': dict(静岡=2, 横浜=3, 東京=3, 広島=1, 松江=1, 福岡=2, 佐賀=2, 長崎=2, 熊本=2, 大分=2, 富山=1, 金沢=1, 長野=3, 新潟=2, 秋田=2)}
    XY = {l['c']: (float(l['x']), float(l['y'])) for l in csv.DictReader(open('projects/_ideas/night-train-network/trial/capital-xy.csv'))}
    from math import radians, sin, cos, acos
    def km(a, b):
        (x1, y1), (x2, y2) = XY[a], XY[b]
        return 6371 * acos(sin(radians(y1)) * sin(radians(y2)) + cos(radians(y1)) * cos(radians(y2)) * cos(radians(x1 - x2)))
    w = csv.writer(open(f'{O}/pairs-1973.csv', 'w'), lineterminator='\n')
    w.writerow('出る街 県庁所在地 直線km 新幹線だけで行ける年 通るJRの数 最後に確かめた時点 消えた時期か列車'.split())
    rows = []
    after = [y for y in YEARS if y >= '1973/07']
    for (o, c) in sorted((o, c) for o in ORG for c in cap['1973/07', o]):
        yes = [y for y in after if c in cap[y, o]]
        last = LAST[o, c] if '2005/02' in yes else after[after.index(yes[-1]) + 1] + ' までに'
        rows.append((o, c, round(km(o, c)), SHIN[o].get(c, ''), JR[o][c], yes[-1], last))
        w.writerow(rows[-1])
    left = lambda r: r[5] == '2005/02'
    now = lambda r: r[6].startswith('いま')
    for nm, key in (('出る街', lambda r: r[0]), ('距離', lambda r: '1 400km未満' if r[2] < 400 else '2 400-800' if r[2] < 800 else '3 800以上'), ('JRの数', lambda r: r[4]),
                    ('2005年までに新幹線だけで行ける', lambda r: bool(r[3]) and r[3] <= 2005), ('方面 (後から足した)', lambda r: '東北' if r[0] == '東京' and r[1] in '福島 仙台 盛岡 青森 山形 秋田'.split() else 'ほか')):
        g = collections.defaultdict(list)
        for r in rows:
            g[key(r)].append(r)
        for k in sorted(g):
            v = g[k]
            print(nm, k, '組', len(v), '2005年2月にも', sum(map(left, v)), 'いま', sum(map(now, v)))
    for r in rows:
        print(*r)
