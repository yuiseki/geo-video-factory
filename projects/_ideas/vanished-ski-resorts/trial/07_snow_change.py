"""雪の昔と今。寒候年の最深積雪を、(1) 1984〜1993 年と 2017〜2026 年、(2) 官署の 1961〜1990 年と 1997〜2026 年 で比べる。
(1) は両方の 10 年に 7 年以上の値があり、前の平均が 50 cm 以上の観測所。アメダスの積雪は 1980 年代前半に始まった所が多い。
(3) スキー場の数が減った 1999〜2014 年と、その前の 1984〜1999 年の雪の差も出す。出力: research/snow_change.csv"""
import json, csv, statistics as st
from pathlib import Path
R = Path(__file__).resolve().parents[1] / 'research'
W = json.loads((Path(__file__).resolve().parents[4] / 'tmp/.cache/vanished-ski-resorts/snow.json').read_text())
v = lambda w, a, b: [w['years'][str(y)] for y in range(a, b + 1) if str(y) in w['years']]
def cmpr(a, b, c, d, need, kind=None):
    o = []
    for w in W:
        if kind and w['kind'] != kind: continue
        p, q = v(w, a, b), v(w, c, d)
        if len(p) >= need and len(q) >= need and st.mean(p) >= 50: o.append((w['name'], round(w['lat'], 3), round(w['lon'], 3), w['z'], round(st.mean(p), 1), round(st.mean(q), 1), round(st.mean(q) / st.mean(p), 3)))
    x = [t[-1] for t in o]; print(f'{a}-{b} -> {c}-{d}', kind or '全部', 'n', len(o), '比の中央', round(st.median(x), 2), '増えた所', sum(t > 1 for t in x)); return o
o = cmpr(1984, 1993, 2017, 2026, 7); w = csv.writer(open(R / 'snow_change.csv', 'w')); w.writerow(['station', 'lat', 'lon', 'height_m', 'mean_1984_1993_cm', 'mean_2017_2026_cm', 'ratio']); w.writerows(o)
for lab, f in (('標高 500 m 以上', lambda t: t[3] >= 500), ('500 m 未満', lambda t: t[3] < 500), ('北緯 41.4 以北', lambda t: t[1] >= 41.4), ('北緯 36 未満', lambda t: t[1] < 36)):
    x = [t for t in o if f(t)]
    if x: print(lab, len(x), round(st.median(t[-1] for t in x), 2), x if len(x) < 14 else '')
s = cmpr(1961, 1990, 1997, 2026, 20, 's'); print(s)
cmpr(1984, 1998, 1999, 2013, 10); cmpr(1999, 2013, 2014, 2026, 9)
for n in ('湯沢', '十日町', '高田', '白馬', '倶知安', '草津', '野沢温泉', '長滝', '関山', '大山', '香住', '兎和野高原', '肘折', '菅平', '藤原', '八幡', '奥日光'):
    for w in W:
        if w['name'] == n: print(n, w['prec'], *[(a, round(st.mean(v(w, a, a + 9)))) for a in (1984, 1994, 2004, 2017) if len(v(w, a, a + 9)) >= 6], 'n', len(w['years']))
a = [w for w in W if len(v(w, 1987, 2000)) >= 11]
for y in list(range(1984, 2027)): print(y, round(st.mean(w['years'][str(y)] / max(20, st.mean(v(w, 1987, 2020))) for w in a if str(y) in w['years'] and st.mean(v(w, 1987, 2020)) >= 50), 2), end=' ')
