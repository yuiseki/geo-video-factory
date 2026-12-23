"""消えた航路の一覧 (research/routes.csv) の終わった月を、橋、割引、燃料の時期と比べる。
使い方: python3 02_check_events.py ../research/routes.csv
窓の決め方は、調べる前に findings.md に書いた物を使う: 橋は開通の 1 か月前から 12 か月後、割引は 2009-03 から 36 か月、燃料は 1974、1980、2008 年の前後 1 年。
長距離は橋と比べない (海の上の別の道なので)。重なりは原因を示さない。"""
import csv, sys, collections
R = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
def mo(s): y, *m = s.split('-'); return int(y)*12+(int(m[0]) if m else 6)
B = {'大鳴門橋': '1985-06', '瀬戸大橋': '1988-04', '明石海峡大橋': '1998-04', 'しまなみ海道': '1999-05', 'アクアライン': '1997-12'}
C = collections.defaultdict(collections.Counter)
for r in R:
    e = mo(r['end']); t = []
    if r['group'] != '長距離': t += [b for b, d in B.items() if -1 <= e-mo(d) <= 12][:1]
    if 0 <= e-mo('2009-03') <= 36: t.append('割引')
    if any(abs(int(r['end'][:4])-y) <= 1 for y in (1974, 1980, 2008)): t.append('燃料の高い時期')
    print(r['group'], r['port_a']+'と'+r['port_b'], r['end'], '、'.join(t) or '重ならない')
    for x in t or ['重ならない']: C[r['group']][x] += 1
    C[r['group']]['全部'] += 1; C['合計']['全部'] += 1
    if any(x in B for x in t): C[r['group']]['橋のどれか'] += 1
for g in C: print(g, dict(C[g]))
L = [r for r in R if r['group'] == '長距離']; ys = [(mo(r['end'])-mo(r['start']))/12 for r in L]
print('長距離の寿命', len(L), '本、中央値', round(sorted(ys)[len(ys)//2], 1), '年、10年より短い', sum(y < 10 for y in ys), '、1984年までに終わった', sum(int(r['end'][:4]) <= 1984 for r in L))
print('出典', collections.Counter(r['source_class'] for r in R))
