"""道路メンテナンス年報の点検結果 (5 年分) を合わせて、全国の道路トンネルの長さと完成年度の一覧を作る。

再現の手順 (リポジトリの根で、上限を掛けて実行する):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <この番号順のスクリプト>
  01_tunnels.py  一覧を作る
  02_osm.py      OpenStreetMap からトンネルの線を抜く
  03_passes.py   峠道とトンネルの道を測り、断面を作る
  04_maps.py     PNG を描く
入力: tmp/.cache/longest-road-tunnels/maint/rNN-02-M.xlsx
  国土交通省 道路メンテナンス年報 令和 3〜7 年度のページの「02-1〜3_トンネル点検結果」
  https://www.mlit.go.jp/road/sisaku/yobohozen/yobohozen_maint_r07.html (r06、r05、r04、r03 も同じ)
出力: tmp/.cache/longest-road-tunnels/tunnels.csv と、画面への集計
"""
import re
from pathlib import Path

import openpyxl
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/longest-road-tunnels'

rows = []
for f in sorted((C / 'maint').glob('r*-02-*.xlsx')):
    ws = openpyxl.load_workbook(f, data_only=True).worksheets[0]
    n = 0
    for r in ws.iter_rows(values_only=True):
        r = [c for c in r]
        # 列: 名前、フリガナ、路線、年度、延長、管理者、県、市町村、判定
        try:
            i = next(k for k, c in enumerate(r) if c is not None)
            name, kana, road, year, length, owner, pref, city = [str(c or '').strip() for c in r[i:i + 8]]
            L = float(length.replace(',', ''))
        except (StopIteration, ValueError):
            continue
        y = int(year) if re.fullmatch(r'\d{4}', year) else None
        rows.append(dict(src=f.stem, name=name, kana=kana, road=road, year=y, length=L, owner=owner, pref=pref, city=city))
        n += 1
    print(f.name, n)
d = pd.DataFrame(rows)
# 年度をまたぐ同じトンネルを 1 つにする。名前は空白と括弧書き (上り線など) を除いた頭の 3 字で比べる。
# 同じ年度の中の同名同長は上下線なので残す
d['k'] = d.name.str.replace(r'[\s　]|[（(【].*?[）)】]', '', regex=True).str[:3]
d['r'] = d.length.round().astype(int)
d['fy'] = d.src.str[:3]
keep, seen = [], set()
for fy, g in d.sort_values('fy', ascending=False).groupby('fy', sort=False):
    ks = [(k, p, r) for k, p, r in zip(g.k, g.pref, g.r)]
    keep.append(g[[all((k, p, r + e) not in seen for e in (-1, 0, 1)) for k, p, r in ks]])
    seen |= set(ks)
u = pd.concat(keep).drop(columns=['k', 'r', 'fy']).sort_values('length', ascending=False)
u.to_csv(C / 'tunnels.csv', index=False)
print('合わせた数', len(u), '延長 km', round(u.length.sum() / 1000))
print(u[u.length>=4000][['name', 'road', 'year', 'length', 'owner', 'pref', 'city', 'src']].to_csv(sep='|', index=False))
b = [(a, ((u.length >= a) & (u.length < a + 100)).sum()) for a in range(4000, 6000, 100)]
print('100 m ごとの数', b)

# 古い順に、その時点までの最長を塗り替えたもの (今も点検されているものだけ。造り直された分は後の年度になる)
m = 0
for _, r in u.dropna(subset=['year']).sort_values(['year', 'length'], ascending=[True, False]).iterrows():
    if r.length > m:
        m = r.length
        print('最長の更新', int(r.year), r['name'], r.length, r.pref, r.city, r.road)
