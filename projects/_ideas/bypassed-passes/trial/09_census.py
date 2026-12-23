"""令和 3 年度 全国道路・街路交通情報調査の箇所別基本表から、国道の「冬期通行不可」の区間と、「旧道」の交通量を出す。
入力: 国土交通省 https://www.mlit.go.jp/road/census/r3/ の箇所別基本表 (kasyoNN.csv)
道路種別 3 が一般国道。現道旧道区分 1 現道、2 旧道、3 新道、4 旧道集約。異常気象時等通行規制区分 5〜8 が冬期通行不可。"""
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[4]
d = pd.concat([pd.read_csv(f, encoding='cp932', dtype=str).assign(pref=f.stem[-2:]) for f in sorted((R / 'tmp/.cache/narrow-national-routes/census').glob('kasyo[0-9]*.csv'))])
d = d[d['道路種別'].isin(['3'])]
d['no'] = d['路線番号'].astype(int)
d['km'] = d['区間延長（ｋｍ）'].astype(float)
d['v24'] = pd.to_numeric(d['２４時間自動車類交通量（上下合計）／合計（台）'], errors='coerce')
d['kisei'] = d['異常気象時等通行規制区分']
d['kyu'] = d['現道旧道区分']
if __name__ == '__main__':
    print('国道の区間', len(d), round(d.km.sum()))
    w = d[d.kisei.isin(list('5678'))]
    print('冬期通行不可: 区間', len(w), '延長 km', round(w.km.sum(), 1), '路線', w.no.nunique(), '県', w.pref.nunique())
    print(w.groupby('pref').km.agg(['size', 'sum']).sort_values('sum', ascending=False).head(12))
    print('交通不能区間', (d['区間種別'] == '6').sum(), d[d['区間種別'] == '6'].km.sum())
    k = d[d.kyu == '2']
    print('旧道の区間', len(k), round(k.km.sum()), '24 時間の中央値', k.v24.median(), '現道', d[d.kyu == '1'].v24.median(), '新道', d[d.kyu == '3'].v24.median())
    c = ['no', '市区町村コード', 'km', 'v24', '起点側／路線名等', '終点側／路線名等', '上り／交通量観測地点地名']
    print(w.sort_values('km', ascending=False)[c].head(50).to_string())
    # 旧道がいまも国道の峠: 県と路線の番号を引数にすると、その区間を全部出す (例: 40-200 41-263)。どの区間が峠かは、観測地点の地名を地図で見て決める
    import sys
    for a in sys.argv[1:]:
        p, n = a.split('-')
        print(a); print(d[(d.pref == p) & (d.no == int(n))][['現道旧道区分', 'km', 'v24', '起点側／路線名等', '終点側／路線名等', '上り／交通量観測地点地名']].to_string())
