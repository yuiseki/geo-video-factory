"""都心の半径 2.5 km の円で、建物の高さ (地上から) の分布を、空港の天井がある福岡と、天井が効かない仙台・広島で比べる。

データ: plateau_tops.py が書いた REPO/tmp/.cache/invisible-ceiling/bldg/{fukuoka,sendai,hiroshima}_*.parquet (PLATEAU LOD1, 2024 年度版)
方法: 高さ h = measuredHeight。中心は都心の二つの核の中点 (福岡: 天神と博多駅、仙台: 仙台駅と一番町、広島: 紙屋町と広島駅)。
      仙台は仙台空港の標点から約 14 km、広島は 2012 年に広島西飛行場がヘリポートになって大きな円が無くなった (trivia.md)。
使い方: python3 compare_cities.py
"""
import glob
from pathlib import Path
import numpy as np, pandas as pd
CACHE = Path(__file__).resolve().parents[6] / 'tmp/.cache/invisible-ceiling/bldg'
CENTERS = {'fukuoka': (130.410, 33.5905), 'sendai': (140.8760, 38.2620), 'hiroshima': (132.4670, 34.3965)}
for city, (lon0, lat0) in CENTERS.items():
    fs = [f for f in glob.glob(str(CACHE / f'{city}_*.parquet')) if Path(f).stat().st_size > 100]
    if not fs:
        print(city, 'データなし'); continue
    d = pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates('gml_id')
    k = np.cos(np.radians(lat0))
    r = np.hypot((d.lon - lon0) * 111320 * k, (d.lat - lat0) * 110574)
    d = d[(r <= 2500) & d.measured_height.notna()]
    h = d.measured_height
    print(f'{city}: 建物 {len(d)} 棟、20 m 以上 {int((h>=20).sum())}、45 m 以上 {int((h>=45).sum())}、60 m 以上 {int((h>=60).sum())}、'
          f'80 m 以上 {int((h>=80).sum())}、100 m 以上 {int((h>=100).sum())}、最高 {h.max():.1f} m、20 m 以上の中の 45 m 以上の割合 {100*(h>=45).sum()/max(1,(h>=20).sum()):.1f}%')
