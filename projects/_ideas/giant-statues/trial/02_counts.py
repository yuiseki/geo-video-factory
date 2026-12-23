"""statues.csv を、00_rules_before_results.txt の決まりで数える。使い方: python3 -I projects/_ideas/giant-statues/trial/02_counts.py"""
import csv
from collections import Counter
from pathlib import Path
R = list(csv.DictReader(open(Path(__file__).parent / 'statues.csv')))
H = lambda r: float(r['total_m'])
def show(name, S):
    c = Counter(int(r['year']) // 10 * 10 for r in S)
    # 1975年から1989年1月7日まで = 14.02年、1989年1月8日から1999年まで = 10.98年。1989年の像は平成に入れる
    a = sum(1975 <= int(r['year']) <= 1988 for r in S); b = sum(1989 <= int(r['year']) <= 1999 for r in S)
    p = sum(1945 <= int(r['year']) <= 1974 for r in S)
    print(f'{name}: {len(S)}体 {dict(sorted(c.items()))} 戦後1945-74:{p} ({p/30:.2f}/年) 昭和の終わり:{a} ({a/14.02:.2f}/年) 平成の初め:{b} ({b/10.98:.2f}/年)')
show('A 25m以上', R); show('C 40m以上', [r for r in R if H(r) >= 40])
show('B 像だけで25m以上 (内訳が分かる物)', [r for r in R if r['body_m'] and float(r['body_m']) >= 25])
weak = {'usami', 'kofu', 'taniyama'}
show('A から年や高さの弱い3体を除く', [r for r in R if r['key'] not in weak])
for k in ('builder_type', 'evidence'): print(k, Counter(r[k] for r in R))
for w in ('観光', '慰霊', '平和', '信仰'): print('目的に', w, sum(w in r['purpose'] for r in R), '/', len(R), [r['key'] for r in R if w in r['purpose']])
for a, b, n in ((1936, 1974, '1974年まで'), (1975, 1999, '1975〜99年'), (1975, 1988, '昭和の終わり'), (1989, 1999, '平成の初め')):
    S = [r for r in R if a <= int(r['year']) <= b]
    print(n, len(S), *(f"{w}{sum(w in r['purpose'] for r in S)}" for w in ('観光', '慰霊', '平和', '信仰')), Counter(r['builder_type'] for r in S))
m = [r for r in R if '不明' not in r['material']]
print('材質が分かる', len(m), 'コンクリート', sum('コンクリート' in r['material'] for r in m), '青銅', sum('青銅' in r['material'] for r in m))
print('1979〜82年', [(r['key'], r['year']) for r in R if 1979 <= int(r['year']) <= 1982], '1986〜91年', [(r['key'], r['year']) for r in R if 1986 <= int(r['year']) <= 1991])
print('2000年から', [(r['key'], r['year']) for r in R if int(r['year']) >= 2000])
print('無くなった', [r['key'] for r in R if '解体' in r['status'] or '撤去' in r['status']])
