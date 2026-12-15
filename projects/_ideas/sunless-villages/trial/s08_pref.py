"""都道府県ごとにいちばん冬至の日照が短い有人の場所と、日照が長い有人マスの上位、確認用の部分集合を作る。

- 建物の確かめ (s05) がある都道府県は、その中で冬至の日照が最短の建物 (同じなら 0 分の続く日数が長いほう)。
  建物の確かめに入らなかった都道府県は、250 m マス中心 (s03) の最短。どちらも人口 1 人以上のマス。
- 日照が長い上位: 250 m マス中心の上位 8。
- 出力: trial/out/pref_shortest.json, REPO/tmp/.cache/sunless-villages/top_cells.npz (s05 を --dem5a で回し直す 15 マス)
使い方: ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I s08_pref.py <s03.npz> <s05.npz>
"""
import sys, json
import numpy as np, duckdb
J = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/projects/_ideas/sunless-villages/trial/out/'
C = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/sunless-villages/'
d = np.load(sys.argv[1]); r = np.load(sys.argv[2])
con = duckdb.connect(); con.execute('install spatial; load spatial')
def where(lat, lon):
    x = con.execute(f"select pref, coalesce(city,'') || coalesce(' ' || ward,'') from '{J}' where st_contains(geometry, st_point({lon},{lat})) limit 1").fetchall()
    return x[0] if x else ('?', '?')
dates = list(r['dates']); sol = dates.index('2026-12-22'); S = r['sun']
def run(k):
    if S[k, sol] > 0: return 0
    a = b = sol
    while a > 0 and S[k, a - 1] == 0: a -= 1
    while b < S.shape[1] - 1 and S[k, b + 1] == 0: b += 1
    return b - a + 1
pmap = dict(con.execute(f"select code, pref from '{C}mesh250.parquet'").fetchall())
PN = ['北海道','青森県','岩手県','宮城県','秋田県','山形県','福島県','茨城県','栃木県','群馬県','埼玉県','千葉県','東京都','神奈川県','新潟県','富山県','石川県','福井県','山梨県','長野県','岐阜県','静岡県','愛知県','三重県','滋賀県','京都府','大阪府','兵庫県','奈良県','和歌山県','鳥取県','島根県','岡山県','広島県','山口県','徳島県','香川県','愛媛県','高知県','福岡県','佐賀県','長崎県','熊本県','大分県','宮崎県','鹿児島県','沖縄県']
res = {}
order = sorted(range(len(S)), key=lambda k: (int(S[k, sol]), -run(k)))
for k in order:
    p = PN[int(pmap[int(r['cell'][k])]) - 1]
    if p in res: continue
    res[p] = dict(source='building', city=where(r['lat'][k], r['lon'][k])[1], sun_min=int(S[k, sol]), zero_days=run(k), lat=round(float(r['lat'][k]), 5), lon=round(float(r['lon'][k]), 5), cell_pop=int(r['pop'][k]))
o = np.argsort(d['sun_min'])
for k in o:
    if d['sun_min'][k] <= 60: continue
    p = PN[int(pmap[int(d['code'][k])]) - 1]
    if p in res: continue
    res[p] = dict(source='250m-centre', city=where(d['lat'][k], d['lon'][k])[1], sun_min=int(d['sun_min'][k]), lat=round(float(d['lat'][k]), 5), lon=round(float(d['lon'][k]), 5), cell_pop=int(d['pop'][k]))
    if len(res) == 47: break
json.dump(res, open(OUT + 'pref_shortest.json', 'w'), ensure_ascii=False, indent=1)
for p, v in sorted(res.items(), key=lambda x: (x[1]['sun_min'], -x[1].get('zero_days', 0))): print(p, v)
top = np.argsort(-d['sun_min'])[:8]
print('longest:')
for k in top: print(int(d['code'][k]), int(d['pop'][k]), round(float(d['lat'][k]), 4), round(float(d['lon'][k]), 4), int(d['sun_min'][k]), int(d['day_min'][k]), float(d['ground'][k]), where(d['lat'][k], d['lon'][k]))
