"""大字・町 (と丁目) の代表点を、アドレス・ベース・レジストリから 1 地名 1 点に集める。

データ: abr-src-2026-09 の mt_town_all.parquet (町字の名前) と mt_town_pos_all.parquet (代表点、EPSG:4612 ≒ WGS84)。
方法: 同じ市区町村 (lg_code) の同じ大字・町名 (oaza_cho) を 1 地名とする。代表点は、
  大字そのものの行 (丁目も小字も空) の点があればそれ、無ければ丁目の点の平均。
  名前の取り方: 丁目の有無にかかわらず oaza_cho の文字列。廃止 (ablt_date あり) の行は除く。
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/01_points.py
出力: REPO/tmp/.cache/valley-place-names/points.parquet (lg_code, pref, city, ward, oaza_cho, oaza_cho_kana, lon, lat, src)
"""
import duckdb, pathlib
D = '/sata_hdd_24tb/hf_data/__published/abr-src-2026-09/data/parquet'
OUT = pathlib.Path(__file__).resolve().parents[4] / 'tmp/.cache/valley-place-names/points.parquet'
c = duckdb.connect()
c.execute(f"""
create table t as
select t.lg_code, t.machiaza_id, t.pref, t.city, t.ward, t.oaza_cho, t.oaza_cho_kana, t.chome, t.koaza,
       try_cast(p.rep_lon as double) lon, try_cast(p.rep_lat as double) lat
from '{D}/mt_town_all.parquet' t left join '{D}/mt_town_pos_all.parquet' p using (lg_code, machiaza_id)
where coalesce(t.ablt_date,'')='' and t.oaza_cho<>''
""")
c.execute(f"""
copy (
with g as (
  select lg_code, any_value(pref) pref, any_value(city) city, any_value(ward) ward, oaza_cho, any_value(oaza_cho_kana) oaza_cho_kana,
    avg(lon) filter (where chome='' and koaza='' and lon is not null) lon_o, avg(lat) filter (where chome='' and koaza='' and lon is not null) lat_o,
    avg(lon) filter (where chome<>'' and lon is not null) lon_c, avg(lat) filter (where chome<>'' and lon is not null) lat_c
  from t group by lg_code, oaza_cho)
select lg_code, pref, city, ward, oaza_cho, oaza_cho_kana,
  coalesce(lon_o, lon_c) lon, coalesce(lat_o, lat_c) lat, case when lon_o is not null then 'oaza' when lon_c is not null then 'chome' else 'none' end src
from g) to '{OUT}' (format parquet)
""")
print(c.execute(f"select src, count(*) from '{OUT}' group by 1").fetchall())
