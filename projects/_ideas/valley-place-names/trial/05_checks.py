"""結果の確かめ: (1) ズーム 12 の標高と、共有キャッシュにあるズーム 14 の標高の差、(2) 公表値との突き合わせ、
(3) 半径 500 m でも順位が変わらないか、(4) 九州の「迫」、(5) 主な字の割合の 95% 区間。

データ: relief.parquet、points.parquet、REPO/tmp/.cache/gsi/dem_png/14 (ほかの企画が取った分、あるところだけ)。
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python -I trial/05_checks.py > research/checks.txt
"""
import sys, pathlib, math
import duckdb, numpy as np
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_dem_grid import _decode_dem_png_nan
C = REPO / 'tmp/.cache/valley-place-names'
c = duckdb.connect()
c.execute(f"create table p as select p.pref, p.city, p.ward, p.oaza_cho, r.* from '{C}/points.parquet' p join '{C}/relief.parquet' r using (lg_code, oaza_cho) where r.h0 is not null")
rows = c.execute("select lon, lat, h0 from p").fetchall()
Z = 14; N = 2 ** Z; d = []
for lon, lat, h in rows:
    fx = (lon + 180) / 360 * N; fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N
    f = REPO / f'tmp/.cache/gsi/dem_png/14/{int(fx)}/{int(fy)}.png'
    if f.exists() and f.stat().st_size:
        g = _decode_dem_png_nan(f.read_bytes())
        v = g[int((fy % 1) * 256), int((fx % 1) * 256)]
        if not np.isnan(v): d.append(h - v)
d = np.array(d)
print('# (1) z12 - z14 の標高差: 件数', len(d), '中央値', round(float(np.median(d)), 2), '絶対値の中央値', round(float(np.median(abs(d))), 2), '90%点', round(float(np.percentile(abs(d), 90)), 2))
print('\n# (2) 公表値との突き合わせ用 (町の代表点の標高)')
for q in ["pref='長野県' and city='軽井沢町' and oaza_cho='大字軽井沢'", "pref='長野県' and city='軽井沢町'", "city='渋谷区' and oaza_cho='渋谷'", "pref='山梨県' and city='富士河口湖町'", "pref='東京都' and city='新宿区' and oaza_cho='西新宿'"]:
    print(q, c.execute(f"select oaza_cho, round(h0,1), round(pct1k,2) from p where {q} limit 5").fetchall())
print('\n# (3) 半径 500 m と 1 km の比べ (含む字)')
for k in ['台', '丘', '山', '峰', '高', '岡', '谷', '沢', '窪', '久保', '田', '川', '迫']:
    r = c.execute(f"select count(*), round(median(pct500),3), round(avg((pct500<0.5)::int),3), round(median(pct1k),3), round(avg((pct1k<0.5)::int),3) from p where oaza_cho like '%{k}%'").fetchall()[0]
    n, s = r[0], r[4]; ci = 1.96 * math.sqrt(s * (1 - s) / n) if n else 0
    print(k, 'n', n, 'pct500 中央値', r[1], '下半分500', r[2], 'pct1k 中央値', r[3], '下半分1k', r[4], '±', round(ci, 3))
r = c.execute("select count(*), round(avg((pct1k<0.5)::int),3), round(avg((pct500<0.5)::int),3) from p").fetchall()[0]
print('全体', r)
print('\n# (4) 迫 で終わる地名の地方 (pref コード 40 以上を九州沖縄)')
print(c.execute("select cast(substr(lg_code,1,2) as int)>=40 kyushu, count(*), round(median(pct1k),3), round(avg((pct1k<0.5)::int),3) from p where oaza_cho like '%迫' or oaza_cho like '%迫町' group by 1").fetchall())
print('\n# (5) 標高の絶対値の中央値 (台 と 谷)')
print(c.execute("select 'tai', round(median(h0),1) from p where oaza_cho like '%台%' union all select 'tani', round(median(h0),1) from p where oaza_cho like '%谷%' union all select 'all', round(median(h0),1) from p").fetchall())
print('\n# (6) 台を含み、周りの下半分にある割合を、谷を含み上半分にある割合と並べる')
print(c.execute("select round(avg((pct1k<0.5)::int),3) from p where oaza_cho like '%台%'").fetchall(), c.execute("select round(avg((pct1k>=0.5)::int),3) from p where oaza_cho like '%谷%'").fetchall())
print('\n# (7) 山 を含む地名: 末尾が山 / 山が先頭 (山田、山下など)')
print(c.execute("select case when regexp_matches(oaza_cho,'山(町|村)?$') then 'end' when oaza_cho like '山%' then 'start' else 'mid' end, count(*), round(median(pct1k),3), round(avg((pct1k<0.5)::int),3), round(median(h0),1) from p where oaza_cho like '%山%' group by 1").fetchall())
print('\n# (8) 平仮名を含む地名 (新しい名付けの目安) の台・丘', c.execute("select count(*), round(median(pct1k),3), round(avg((pct1k<0.5)::int),3) from p where regexp_matches(oaza_cho,'[ぁ-ん]') and regexp_matches(oaza_cho,'[台丘]')").fetchall())
print('\n# (9) 大字・町の施行日 (ABR の efct_date の最小値) で分ける。1970 年以降に生まれた地名か')
A = '/sata_hdd_24tb/hf_data/__published/abr-src-2026-09/data/parquet/mt_town_all.parquet'
c.execute(f"create table e as select lg_code, oaza_cho, min(nullif(efct_date,'')) ed from '{A}' where coalesce(ablt_date,'')='' group by all")
c.execute("create table pe as select p.*, e.ed, case when e.ed is null then 'unknown' when e.ed >= '1970' then 'new' else 'old' end era from p left join e using (lg_code, oaza_cho)")
print('全体の era 分布', c.execute("select era, count(*), round(avg((pct1k<0.5)::int),3) from pe group by 1 order by 1").fetchall())
for k in ['台', '丘', '谷', '沢', '山']:
    print(k, c.execute(f"select era, count(*), round(median(pct1k),3), round(avg((pct1k<0.5)::int),3) from pe where oaza_cho like '%{k}%' group by 1 order by 1").fetchall())
print('施行日の最小値の分布 (年代、全体)', c.execute("select substr(ed,1,3) d, count(*) from pe group by 1 order by 1").fetchall())
print('台・丘を含む地名の施行年代', c.execute("select substr(ed,1,3) d, count(*) from pe where regexp_matches(oaza_cho,'[台丘]') group by 1 order by 1").fetchall())
print('  注: efct_date は大半が 1947 年代の置き値で、名付けの年代には使えない (上の分布)。')
print('\n# (10) 地方ごとの 台・丘・谷・沢・山 を含む地名の「下半分」割合と、地方全体')
for r in c.execute("""select case when cast(substr(lg_code,1,2) as int)<=7 then '1北海道東北' when cast(substr(lg_code,1,2) as int)<=14 then '2関東'
  when cast(substr(lg_code,1,2) as int)<=23 then '3中部' when cast(substr(lg_code,1,2) as int)<=30 then '4近畿' else '5中国四国九州' end rg,
  round(avg((pct1k<0.5)::int),3) all_,
  round(avg((pct1k<0.5)::int) filter (where oaza_cho like '%台%'),3) tai, count(*) filter (where oaza_cho like '%台%') n_tai,
  round(avg((pct1k<0.5)::int) filter (where oaza_cho like '%丘%'),3) oka,
  round(avg((pct1k<0.5)::int) filter (where oaza_cho like '%谷%'),3) tani, count(*) filter (where oaza_cho like '%谷%') n_tani,
  round(avg((pct1k<0.5)::int) filter (where oaza_cho like '%沢%'),3) sawa,
  round(avg((pct1k<0.5)::int) filter (where oaza_cho like '%山%'),3) yama
  from p group by 1 order by 1""").fetchall(): print(r)
