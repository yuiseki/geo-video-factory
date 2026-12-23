"""rules.py の決め方で数え、表 (out/passes.csv) を書く。県、地方の山地、決め方を変えたときの数、無作為の標本も出す。
手順は rules.py の冒頭。"""
import csv
import pickle
import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import shapely
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).parent))
import rules as U
from check import MISS_MAYBE, MISS_N, MISS_YES, judge

HERE = Path(__file__).resolve().parent
C = HERE.parents[3] / 'tmp/.cache/bypassed-passes'
P = pickle.load(open(C / 'passes.pkl', 'rb'))
PREF = pickle.load(open(C / 'pref.pkl', 'rb'))
# おおよその山地 (西、南、東、北)。境は自分で引いた目安で、上から順に当てる
RANGE = [('北海道', 139, 41.3, 146, 46), ('奥羽山脈と東北', 138.9, 37.75, 142.2, 41.6), ('越後と上越、奥会津', 138.4, 36.72, 140.4, 38.6),
         ('阿武隈と関東の北', 139.2, 36.3, 141.2, 37.9), ('関東山地と富士、伊豆', 138.45, 34.5, 140.0, 36.35), ('房総と三浦', 139.5, 34.8, 141, 36),
         ('北陸、能登', 135.9, 36.3, 137.4, 37.6), ('飛騨、木曽、赤石 (中部の山地)', 136.45, 34.55, 138.75, 37.2),
         ('紀伊山地', 135.0, 33.4, 136.95, 34.75), ('近畿の北と丹波、伊吹', 134.75, 34.6, 136.6, 36.3), ('四国山地と讃岐', 132.0, 32.65, 134.85, 34.45),
         ('中国山地', 130.8, 33.8, 134.9, 35.7), ('九州の山地', 128.5, 31, 132.1, 34.1), ('奄美と沖縄', 122, 23, 131, 30.9)]


def base(name):
    return '峠' if '峠' in name else ('坂など' if re.search('坂|越|乢|垰|たわ|タワ|峙', name) else None)


def pick(near=U.NEAR_M, drop=U.DROP_M, tun=U.TUN_M, alt=U.ALT, tkm=U.TKM, longer=U.LONGER, top=U.TOP_KM, kind='峠'):
    q = [r for r in P if base(r['name']) == kind and r['dist'] <= near and r['drop'] >= drop and r['tlen'] >= tun and r['L'] <= alt * r['alt'] + 50
         and r['tun_km'] <= tkm and r['Lnew'] <= longer * r['L'] and r['top_km'] <= top]
    best = {}
    for r in sorted(q, key=lambda r: r['tun_km']):
        k = max(r['tun'], key=lambda t: t[1])[0] if not r.get('tyear') else (r['tname'], r['tyear'])
        best.setdefault(k, r)
    out = []
    for r in best.values():     # 同じ名前で 1 km 以内を 1 つに
        if not any(r['name'] == o['name'] and abs(r['pts'][0][0] - o['pts'][0][0]) < .011 and abs(r['pts'][0][1] - o['pts'][0][1]) < .009 for o in out):
            out.append(r)
    return out


def grade(r):
    y = U.designated(r['no'])
    return 'A' if r.get('tyear') and r['tyear'] > y else ('B 年が不明' if not r.get('tyear') else 'B 指定が後')


S = pick()
for r in S:
    pt = shapely.Point(*r['pts'][0][:2])
    r['pref'] = min(PREF, key=lambda n: shapely.distance(PREF[n], pt))
    r['range'] = next((n for n, a, b, c, d in RANGE if a <= pt.x <= c and b <= pt.y <= d), '他')
    r['grade'], r['judge'] = grade(r), judge(r['name'])
F = [r for r in S if r['grade'] == 'A' and r['judge'] != '外す']     # 地図で見て外した後の、答えに使う一覧
if __name__ == '__main__':
    A = [r for r in S if r['grade'] == 'A']
    print('峠 (名前に峠)', len(S), Counter(r['grade'] for r in S), '坂など', len(pick(kind='坂など')))
    print('地図で見た後', len(F), Counter(r['judge'] for r in A))
    n = 684         # 07_miss.py miss の母集団 (国道トンネルから 2.5 km 以内で、数えなかった峠の名前)
    for a in (len(MISS_YES), len(MISS_YES + MISS_MAYBE)):
        lo, hi = (beta.ppf(.025, a, MISS_N - a + 1), beta.ppf(.975, a + 1, MISS_N - a))
        print(f'数え落とし {a}/{MISS_N} → 全国で {a/MISS_N*n:.0f} (95% の幅 {lo*n:.0f}〜{hi*n:.0f})、合わせて {len(F)+a/MISS_N*n:.0f}')
    A = F
    print('旧道がいまも国道', sum(r['kind'] == 'national' or r['same_no'] for r in A))
    for k in (dict(drop=0), dict(drop=50), dict(drop=100), dict(near=150), dict(near=500), dict(alt=1.0), dict(alt=1.3), dict(tun=300), dict(tkm=1), dict(tkm=2.5), dict(longer=1.0), dict(longer=1.3)):
        q = pick(**k)
        print(k, len(q), 'A', sum(grade(r) == 'A' for r in q), '(地図で見る前)')
    print('県 A', Counter(r['pref'] for r in A).most_common())
    print('山地 A', Counter(r['range'] for r in A).most_common())
    print('年代 A', sorted(Counter(r['tyear'] // 10 * 10 for r in A).items()))
    with open(HERE / 'out/passes.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow('峠 県 山地 区分 地図で見た結果 国道 トンネル 完成年度 トンネルm 旧道km 新道km 旧道最高m 新道最高m 標高差m 旧道カーブ 旧道急カーブ 新道カーブ 旧道はいまも国道 経度 緯度'.split())
        for r in sorted(S, key=lambda r: -r['drop']):
            w.writerow([r['name'], r['pref'], r['range'], r['grade'], r['judge'], r['no'], r['tname'], r.get('tyear') or '', round(r['tlen']), round(r['L'] / 1000, 1), round(r['Lnew'] / 1000, 1),
                        round(r['top']), round(r['newtop']), round(r['drop']), r['curves'], r['hairpins'], r['ncurves'], int(r['same_no']), *[round(v, 5) for v in r['pts'][0][:2]]])
    med = lambda k: np.median([k(r) for r in F])
    print('中央値 旧道', med(lambda r: r['L']), '新道', med(lambda r: r['Lnew']), '標高差', med(lambda r: r['drop']), 'カーブ', med(lambda r: r['curves']), med(lambda r: r['ncurves']))
    print('合計 km', sum(r['L'] for r in F) / 1000, sum(r['Lnew'] for r in F) / 1000, 'カーブの合計', sum(r['curves'] for r in F), sum(r['ncurves'] for r in F), '新道のカーブ 0', sum(r['ncurves'] == 0 for r in F))
    show = lambda q: [print(' ', r['name'], r['pref'], r['no'], r['tname'], r['tyear'], f"{r['L']/1000:.1f}→{r['Lnew']/1000:.1f} km", f"{r['top']:.0f}→{r['newtop']:.0f} m 差 {r['drop']:.0f}", f"カーブ {r['curves']}({r['hairpins']})→{r['ncurves']}", '国道のまま' if r['same_no'] else '') for r in q]
    print('標高差の上位 A'); show(sorted(A, key=lambda r: -r['drop'])[:25])
    print('短くなった距離の上位 A'); show(sorted(A, key=lambda r: r['Lnew'] - r['L'])[:25])
    print('カーブの減り A'); show(sorted(A, key=lambda r: r['ncurves'] - r['curves'])[:15])
    random.seed(20261224)
    print('無作為の標本 30 (A)'); show(random.sample(sorted(A, key=lambda r: (r['name'], r['no'])), min(30, len(A))))
