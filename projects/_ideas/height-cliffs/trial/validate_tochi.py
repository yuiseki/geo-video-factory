"""Check the PLATEAU-based floor estimates against Tokyo's land-use survey (土地利用現況調査 令和3年, 区別).

Data: Tokyo buildings (REPO/tmp/.cache/tokyo-flat-or-tall/floor/*.csv); the survey's open data CSV 57 (平均階数 区別)
and 45 (容積率 区別, gross and net), saved under REPO/tmp/.cache/height-cliffs/tochi_r3/ (cp932), from
https://www.toshiseibi.metro.tokyo.lg.jp/about/chousa/tochi_c/tochi_kekka_r3/list ;
ward areas from jp-admin-2026-09 municipalities.parquet.
Method: average storeys = sum(footprint x storeys) / sum(footprint) (the survey's 延べ面積 / 建築面積);
gross FAR = sum(footprint x storeys) / ward area. Pearson r and the ratio PLATEAU / survey per ward.
Usage: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with 'numpy<2' --with pandas python -I validate_tochi.py
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
F = REPO / 'tmp/.cache/tokyo-flat-or-tall/floor'
T = REPO / 'tmp/.cache/height-cliffs/tochi_r3'
ADM = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'


def main():
    con = duckdb.connect()
    con.execute('install spatial; load spatial; set geometry_always_xy=true')
    p = con.execute(f"""select city_code, sum(w*st)/sum(w) storeys, sum(w*st) gfa, count(*) n from (
        select city_code, case when roof_area_m2 between 1 and 200000 then roof_area_m2 end w,
               coalesce(try_cast(storeys_above as int), greatest(1, round(height_m/3.5))) st
        from read_csv_auto('{F}/131*.csv') where height_m > 0 and height_m < 700) where w is not null group by 1""").df()
    names = con.execute(f"""select city ward, sum(ST_Area_Spheroid(geometry)) area from '{ADM}'
        where pref = '東京都' and city like '%区' group by 1""").df()
    s57 = pd.read_csv(T / 't57.csv', encoding='cp932')
    s45 = pd.read_csv(T / 't45.csv', encoding='cp932')
    s = s57.iloc[:, [0, 3]].set_axis(['name', 'storeys_survey'], axis=1).merge(
        s45.iloc[:, [0, 2, 3]].set_axis(['name', 'far_gross_survey', 'far_net_survey'], axis=1))
    s['city_code'] = range(13101, 13124)
    m = s.merge(p, on='city_code')
    m = m.merge(names.rename(columns={'ward': 'name'}), on='name', how='left')
    m['far_gross_plateau'] = m.gfa / m.area * 100
    m['ratio_storeys'] = m.storeys / m.storeys_survey
    m['ratio_far'] = m.far_gross_plateau / m.far_gross_survey
    print(m[['name', 'storeys_survey', 'storeys', 'ratio_storeys', 'far_gross_survey', 'far_gross_plateau', 'ratio_far']].round(2).to_string())
    m = m[m.name != '渋谷区']   # Shibuya's own tiles carry no roof area: excluded
    print('without Shibuya: r storeys', round(np.corrcoef(m.storeys, m.storeys_survey)[0, 1], 3),
          ' r gross FAR', round(np.corrcoef(m.far_gross_plateau.fillna(0), m.far_gross_survey)[0, 1], 3))


if __name__ == '__main__':
    main()
