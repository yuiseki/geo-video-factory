"""analyze.py の station_year.csv から、確率、順位、最後の年、10 年ごとの推移、人口の重ね合わせを出す。

データ: REPO/tmp/.cache/white-christmas-odds/station_year.csv, mesh_station.csv, stations.json
方法: 定義ごとに、その定義の材料がそろった年だけを分母にする
      (A, C, UK は天気概況がある年、A_fall は降雪がある年、B は最深積雪がある年)。
      平年の期間は 1991〜2020 年、全期間は 1961〜2025 年 (B は 1961 年より前も別に出す)。
      人口は 1 km メッシュをいちばん近い地点に割り当てて (mesh_assign.py)、地点の 1991〜2020 年の確率で分ける。
出力: trial/out/summary.json と標準出力
使い方: python3 -I summarize.py
"""
import csv, json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '../../../../tmp/.cache/white-christmas-odds')
import sys; sys.path.insert(0, HERE)
from fetch_jma import CAPITALS
SY = list(csv.DictReader(open(os.path.join(CACHE, 'station_year.csv'))))
for r in SY:
    for k in ('year','has_wx','has_fall','has_depth','A','A_fall','A_wx','B','C','UK'): r[k] = int(r[k])
NEED = dict(A='has_wx', A_wx='has_wx', C='has_wx', UK='has_wx', A_fall='has_fall', B='has_depth')
by = collections.defaultdict(list)
for r in SY: by[r['name']].append(r)
def prob(rows, k, y0, y1):
    xs = [r[k] for r in rows if y0 <= r['year'] <= y1 and r[NEED[k]]]
    return (sum(xs) / len(xs), sum(xs), len(xs)) if xs else (None, 0, 0)
def last(rows, k):
    ys = [r['year'] for r in rows if r[k] and r[NEED[k]]]; return max(ys) if ys else None
out = {}
for n, rows in by.items():
    o = {}
    for k in NEED:
        o[k + '_9120'] = prob(rows, k, 1991, 2020); o[k + '_all'] = prob(rows, k, 1961, 2025); o[k + '_last'] = last(rows, k)
    o['B_pre1961'] = prob(rows, 'B', 1800, 1960); o['first_year'] = min(r['year'] for r in rows)
    out[n] = o
json.dump(out, open(os.path.join(HERE, 'out/summary_station.json'), 'w'), ensure_ascii=False, indent=0)

def pct(t): return '--' if t[0] is None else f"{t[0]*100:.0f}% ({t[1]}/{t[2]})"
caps = [c for c in CAPITALS if c in out]
print('== 県庁所在地 (', len(caps), ') 1991-2020 ==')
for k in ('A', 'B', 'C', 'UK', 'A_fall'):
    rk = sorted(caps, key=lambda c: -(out[c][k + '_9120'][0] or 0))
    zero = [c for c in caps if out[c][k + '_9120'][0] == 0]
    print(f'-- {k}: 0% の街 {len(zero)}: ' + ' '.join(zero))
    print('   ' + ' / '.join(f"{c} {out[c][k+'_9120'][0]*100:.0f}" for c in rk if out[c][k+'_9120'][0] is not None))
print('== 主要都市 ==')
for c in ['札幌','仙台','新潟','金沢','東京','名古屋','大阪','広島','福岡','鹿児島','那覇']:
    if c in out:
        o = out[c]; print(c, ' '.join(f"{k}:{pct(o[k+'_9120'])} 全期間{pct(o[k+'_all'])} 最後{o[k+'_last']}" for k in ('A','B','C')), 'B(1961前)', pct(o['B_pre1961']))
# 10 年ごと (県庁所在地の平均)
print('== 10 年ごと (県庁所在地の地点-年の割合) ==')
dec = {}
for d0 in range(1961, 2026, 10):
    row = {}
    for k in ('A', 'A_fall', 'B', 'C', 'A_wx'):
        xs = [r[k] for c in caps for r in by[c] if d0 <= r['year'] < d0 + 10 and r[NEED[k]]]
        row[k] = (round(sum(xs) / len(xs) * 100, 1), len(xs)) if xs else None
    dec[d0] = row; print(d0, row)
# 目視の自動化の前後 (2010-2018 と 2019-2025、東京と大阪は目視が続く)
# 人口
ms = list(csv.DictReader(open(os.path.join(CACHE, 'mesh_station.csv'))))
st = {s['block']: s['name'] for s in json.load(open(os.path.join(CACHE, 'stations.json')))}
popres = {}
for k in ('A', 'B', 'C', 'UK', 'A_fall'):
    tot = unk = hi = 0.0; hi_st = collections.Counter()
    for m in ms:
        p = float(m['pop']); tot += p; o = out.get(st[m['block']])
        v = o[k + '_9120'][0] if o and o[k + '_9120'][2] >= 10 else None
        if v is None: unk += p
        elif v >= 0.5: hi += p; hi_st[st[m['block']]] += p
    popres[k] = dict(total=tot, unknown=unk, ge50=hi, top=hi_st.most_common(12))
    print(f'人口 {k}: 50%以上 {hi/1e4:.0f} 万人 ({hi/tot*100:.1f}%), 不明 {unk/1e4:.0f} 万人')
json.dump(dict(decade=dec, pop=popres), open(os.path.join(HERE, 'out/summary.json'), 'w'), ensure_ascii=False, indent=0)

# 全地点の一覧 (1991-2020、北から)
stj = {s['name']: s for s in json.load(open(os.path.join(CACHE, 'stations.json')))}
print('== 全地点 1991-2020: A / B / C / UK / A_fall (n) ==')
lines = []
for n in sorted(out, key=lambda n: -stj[n]['lat']):
    o = out[n]
    if o['A_9120'][2] == 0 and o['B_9120'][2] == 0: continue
    f = lambda k: '--' if o[k+'_9120'][0] is None else f"{o[k+'_9120'][0]*100:.0f}"
    lines.append(f"{n} ({stj[n]['lat']:.1f}N) A {f('A')} B {f('B')} C {f('C')} UK {f('UK')} Af {f('A_fall')} n={o['A_9120'][2]}/{o['B_9120'][2]}")
print('\n'.join(lines))
# 目視の自動化の前後: 2010-2018 と 2019-2025 の A_wx (概況の雪) と A_fall (降雪量) の比
print('== 自動化の前後 (県庁所在地のうち東京・大阪以外) ==')
for y0, y1 in ((2001, 2009), (2010, 2018), (2019, 2025)):
    xs = [r for c in caps if c not in ('東京', '大阪') for r in by[c] if y0 <= r['year'] <= y1 and r['has_wx'] and r['has_fall']]
    print(y0, y1, 'n', len(xs), 'A_wx', round(sum(r['A_wx'] for r in xs) / max(len(xs),1) * 100, 1), 'A_fall', round(sum(r['A_fall'] for r in xs) / max(len(xs),1) * 100, 1), 'B', round(sum(r['B'] for r in xs) / max(len(xs),1) * 100, 1))
# 30 年で一度も無い所に住む人
print('== 1991-2020 に一度も無かった所の人口 ==')
for k in ('A', 'B', 'UK'):
    z = tot = 0.0
    for m in ms:
        p = float(m['pop']); o = out.get(st[m['block']]); tot += p
        if o and o[k + '_9120'][2] >= 10 and o[k + '_9120'][1] == 0: z += p
    print(k, f'{z/1e4:.0f} 万人 ({z/tot*100:.1f}%)')
