"""fetch_jma.py で保存した 12 月の日別値ページ (daily_s1.php) から、12 月 23〜26 日の行を取り出して CSV にする。

データ: REPO/tmp/.cache/white-christmas-odds/raw/daily/<block>_<YYYY>12.html
方法: 表 tablefix1 の各行の末尾 4 列 (降雪合計 cm、最深積雪 cm、天気概況 昼、天気概況 夜) と、
      気温の最高・最低 (見出しの並びから位置を決める) を読む。
      "--" は現象なし (0)、"///" や空は欠測、")" と "]" などの品質の記号は値の後ろから外して記号を別の列に残す。
出力: REPO/tmp/.cache/white-christmas-odds/xmas_days.csv
使い方: python3 -I parse_jma.py
"""
import csv, glob, json, os, re

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tmp/.cache/white-christmas-odds')
st = {s['block']: s for s in json.load(open(os.path.join(CACHE, 'stations.json')))}

def cells(tr):
    return [re.sub(r'<[^>]+>', '', c).replace('&nbsp;', '').strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]

def num(v):
    v = v.strip()
    if v in ('--',): return 0.0, ''
    m = re.match(r'^(-?[\d.]+)\s*(.*)$', v)
    if m: return float(m.group(1)), m.group(2).strip()
    return None, v

rows = []
for f in sorted(glob.glob(os.path.join(CACHE, 'raw/daily/*_*12.html'))):
    b, ym = os.path.basename(f)[:-5].split('_'); y = int(ym[:4])
    t = open(f, encoding='utf-8', errors='replace').read()
    i = t.find('tablefix1')
    if i < 0: continue
    tab = t[i:t.find('</table>', i)]
    head = re.sub(r'<[^>]+>', '|', tab[:tab.find("class='mtx' style='text-align:right")] if "text-align:right" in tab else tab)
    trs = re.findall(r"<tr class=\"mtx\"[^>]*>(.*?)</tr>", tab, re.S) or re.findall(r"<tr class='mtx'[^>]*>(.*?)</tr>", tab, re.S)
    for tr in trs:
        c = cells(tr)
        if not c or not c[0].isdigit(): continue
        d = int(c[0])
        if d < 23 or d > 26: continue
        n = len(c)
        snowfall, qf = num(c[n-4]); depth, qd = num(c[n-3])
        # 気温: 21 列の標準の並びなら 最高=7, 最低=8
        tmax = tmin = None
        if n == 21: tmax, _ = num(c[7]); tmin, _ = num(c[8])
        rows.append(dict(block=b, name=st[b]['name'], year=y, day=d, ncol=n, snowfall=snowfall, q_snowfall=qf,
                         depth=depth, q_depth=qd, wx_day=c[n-2], wx_night=c[n-1], tmax=tmax, tmin=tmin))
with open(os.path.join(CACHE, 'xmas_days.csv'), 'w', newline='') as fo:
    w = csv.DictWriter(fo, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), 'rows')
