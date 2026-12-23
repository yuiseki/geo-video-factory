"""四国運輸局『四国地方における運輸の動き 30年』のルート別の数を CSV にし、2009 年の割引と橋の開通の前後を計算する。
再現手順:
  1. https://wwwtb.mlit.go.jp/shikoku/content/unyu_30year.pdf を取り、pdftotext -layout で文字にする
  2. python3 01_shikoku_routes.py 文字ファイル out/shikoku_routes.csv
  標準出力に、橋の前後と 2008→2009 年度の比べを出す。PDF の図の文字が混ざるので、年度と指数の形で行を選ぶ。"""
import re, sys, csv, collections
txt = open(sys.argv[1], encoding='utf-8').read().split('\n')
R = collections.OrderedDict(); cur = None; pend = None
num = r'(\d[\d,]{3,})\s+([\d.]+)'
for l in txt:
    m = re.match(r'\s*[①-⑫]\s*(\S+～\S+?)ルート', l)
    if m: cur = m[1]; R.setdefault(cur, {}); pend = None; continue
    if '空港' in l or '航空' in l: cur = None
    if not cur: continue
    y = re.match(r'\s*(\d+|元)\s*年度', l)
    if y: pend = 1989 if y[1] == '元' else (1925+int(y[1]) if int(y[1]) >= 62 else 1988+int(y[1]))
    v = re.search(num+r'\s+'+num+r'\s+'+num, l)
    if v and pend and pend not in R[cur]:
        R[cur][pend] = [int(v[i].replace(',', '')) for i in (1, 3, 5)]
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['route', 'fiscal_year', 'cars', 'trucks', 'passengers'])
    for r in R:
        for y in sorted(R[r]): w.writerow([r, y, *R[r][y]])
for r in R: print(r, len(R[r]), min(R[r]), max(R[r]))
def p(r, a, b, k):
    A, B = R[r].get(a), R[r].get(b)
    return f'{A[k]:,}→{B[k]:,} ({(B[k]/A[k]-1)*100:+.0f}%)' if A and B else 'なし'
for a, b, t in ((1987, 1988, '瀬戸大橋 1988-04'), (1997, 1998, '明石海峡大橋 1998-04'), (1998, 2000, 'しまなみ 1999-05'), (2008, 2009, '休日上限千円 2009-03'), (2009, 2010, '翌年')):
    print('##', t)
    for r in R: print(' ', r, '乗用車', p(r, a, b, 0), 'トラック', p(r, a, b, 1))
