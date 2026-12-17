"""大都市の 12 月の全日について、積雪 (最深積雪 1 cm 以上) と雪 (概況) の日を年ごとに数え、25 日の積雪の最後の年を出す。

データ: REPO/tmp/.cache/white-christmas-odds/raw/daily/<block>_<YYYY>12.html (fetch_jma.py、東京・札幌・大阪・福岡は 1876 年ごろから)
使い方: python3 -I city_december.py 47662 47412 47772 47807
"""
import glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '../../../../tmp/.cache/white-christmas-odds')
def cells(tr): return [re.sub(r'<[^>]+>', '', c).replace('&nbsp;', '').strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
def num(v):
    m = re.match(r'^(-?[\d.]+)', v.strip()); return 0.0 if v.strip() == '--' else (float(m.group(1)) if m else None)
for b in sys.argv[1:]:
    yrs = {}
    for f in sorted(glob.glob(os.path.join(CACHE, f'raw/daily/{b}_*12.html'))):
        y = int(os.path.basename(f)[len(b)+1:len(b)+5]); t = open(f, encoding='utf-8', errors='replace').read()
        i = t.find('tablefix1')
        if i < 0: continue
        days = {}
        for tr in re.findall(r'<tr class="mtx"[^>]*>(.*?)</tr>', t[i:], re.S):
            c = cells(tr)
            if c and c[0].isdigit(): days[int(c[0])] = (num(c[-3]), c[-2] + c[-1])
        if days: yrs[y] = days
    have = sorted(y for y in yrs if any(d[0] is not None for d in yrs[y].values()))
    cover_any = [y for y in have if any((d[0] or 0) >= 1 for d in yrs[y].values())]
    cover25 = [y for y in have if (yrs[y].get(25, (None,))[0] or 0) >= 1]
    cover24_25 = [y for y in have if any((yrs[y].get(d, (None,))[0] or 0) >= 1 for d in (24, 25))]
    print(b, 'years with depth data', have[0] if have else None, '-', have[-1] if have else None, len(have))
    print('  12月中に積雪1cm以上の年', len(cover_any), cover_any[-15:])
    print('  25日に積雪1cm以上の年', cover25)
    print('  24か25日に積雪の年', cover24_25)
