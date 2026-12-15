"""地名の漢字ごとに、代表点が周りより低いか高いかを集計する。

データ: relief.parquet (03_relief.py)、points.parquet (01_points.py)、ABR mt_town_all (丁目の有無と読み)。
方法:
  - 地名 (大字・町) に含まれる漢字ごとに、件数、標高 h0 の中央値、tpi500 (m) の中央値、pct1k の中央値、
    「半径 1 km の中で下半分 (pct1k < 0.5)」の割合を出す。件数 300 以上の漢字を、pct1k の中央値で並べる。
  - 末尾の漢字 (末尾の「町」「村」「新田」を外した最後の字) でも同じことをする。
  - 谷で終わる地名を読み (…ヤ / …タニ・ダニ / …ヤツ・ヤト・ヤチ) と地方で分ける。
  - 「…が丘 / ケ丘 / ヶ丘」と「…台」を、丁目がある (住居表示や区画整理を経た可能性が高い) かで分ける。
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/04_by_kanji.py > research/by_kanji.txt
"""
import pathlib, duckdb
REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/valley-place-names'
A = '/sata_hdd_24tb/hf_data/__published/abr-src-2026-09/data/parquet/mt_town_all.parquet'
c = duckdb.connect()
c.execute(f"""
create table p as
select p.*, r.h0, r.tpi500, r.pct500, r.tpi1k, r.pct1k,
  cast(substr(p.lg_code,1,2) as int) pc,
  case when cast(substr(p.lg_code,1,2) as int)<=7 then '1北海道東北' when cast(substr(p.lg_code,1,2) as int)<=14 then '2関東'
       when cast(substr(p.lg_code,1,2) as int)<=23 then '3中部' when cast(substr(p.lg_code,1,2) as int)<=30 then '4近畿'
       when cast(substr(p.lg_code,1,2) as int)<=35 then '5中国' when cast(substr(p.lg_code,1,2) as int)<=39 then '6四国' else '7九州沖縄' end region,
  regexp_replace(regexp_replace(p.oaza_cho, '(町|村|新田)$', ''), '[ケヶがガノの]', '', 'g') stem,
  coalesce(ch.n_chome,0) n_chome
from '{C}/points.parquet' p join '{C}/relief.parquet' r using (lg_code, oaza_cho)
left join (select lg_code, oaza_cho, count(*) filter (where chome<>'') n_chome from '{A}' where coalesce(ablt_date,'')='' group by all) ch using (lg_code, oaza_cho)
where r.h0 is not null
""")
def q(sql):
    return c.execute(sql).fetchall()
STATS = "count(*) n, round(median(h0),1) h0, round(median(tpi500),1) tpi500, round(median(pct1k),3) pct1k, round(avg((pct1k<0.5)::int),3) low_share"
print('# 全体', q(f"select {STATS} from p"))
c.execute("create table ch as select p.*, unnest(regexp_extract_all(oaza_cho, '[\\x{4E00}-\\x{9FFF}]')) k from p")
c.execute("create table chu as select distinct on (lg_code, oaza_cho, k) * from ch")
print('\n# 含まれる漢字ごと (件数 300 以上、pct1k の中央値の低い順、上位 25 と下位 25)')
rows = q(f"select k, {STATS} from chu group by k having count(*)>=300 order by pct1k, tpi500")
print('漢字の種類', len(rows))
for r in rows[:25]: print(r)
print('...')
for r in rows[-25:]: print(r)
print('\n# 注目の字 (含む)')
for k in ['谷','窪','久','沢','澤','田','川','池','沼','台','丘','岡','山','峰','高','坂','上','下','新','原','野','平','崎','浜','島']:
    print(k, q(f"select {STATS} from chu where k='{k}'"))
print('\n# 久保 を含む', q(f"select {STATS} from p where oaza_cho like '%久保%'"))
print('\n# 末尾の字ごと (件数 300 以上)')
rows = q(f"select right(stem,1) k, {STATS} from p group by 1 having count(*)>=300 order by pct1k")
for r in rows: print(r)
print('\n# 谷で終わる: 読みと地方')
c.execute(r"""create table yt as select *, regexp_replace(oaza_cho_kana, '(マチ|チョウ|ムラ|シンデン)$', '') kk from p where stem like '%谷'""")
for r in q(f"""select region, case when kk like '%タニ' or kk like '%ダニ' then 'tani' when kk like '%ヤツ' or kk like '%ヤト' or kk like '%ヤチ' or kk like '%ヤド' then 'yatsu' when kk like '%ヤ' then 'ya' else 'other' end yomi, {STATS} from yt group by all order by 1,2"""): print(r)
print('\n# 地方ごとの谷・沢・窪/久保で終わる地名の数と 1 万地名あたり')
for r in q("""select region, count(*) n_all, count(*) filter (where stem like '%谷') tani, count(*) filter (where stem like '%沢' or stem like '%澤') sawa,
  count(*) filter (where stem like '%窪' or stem like '%久保') kubo, count(*) filter (where stem like '%台') dai, count(*) filter (where stem like '%丘') oka
  from p group by 1 order by 1"""): print(r)
print('\n# 丘 で終わる (が丘・ケ丘を含む) と 台 で終わる、丁目の有無で')
for r in q(f"select right(stem,1) k, n_chome>0 has_chome, {STATS} from p where right(stem,1) in ('丘','台','谷','沢') group by all order by 1,2"): print(r)
print('\n# 「が丘 / ケ丘 / ヶ丘」の形', q(f"select {STATS} from p where regexp_matches(oaza_cho, '[ケヶがガ]丘')"))
print('\n# 丘で終わり、周りの下半分 (pct1k<0.3) にある例 (標高の低い順 20)')
for r in q("select pref, city, ward, oaza_cho, round(h0,1), round(tpi500,1), round(pct1k,2), n_chome from p where right(stem,1)='丘' and pct1k<0.3 order by h0 limit 20"): print(r)
print('\n# 台で終わり、標高 5 m 未満の例 (件数と 20 例)', q("select count(*) from p where right(stem,1)='台' and h0<5"))
for r in q("select pref, city, ward, oaza_cho, round(h0,1), round(tpi500,1), round(pct1k,2) from p where right(stem,1)='台' and h0<5 order by h0 limit 20"): print(r)
print('\n# 谷で終わり、周りの上位 (pct1k>0.8) にある例 (20)', q("select count(*) from p where right(stem,1)='谷' and pct1k>0.8"))
for r in q("select pref, city, ward, oaza_cho, round(h0,1), round(tpi500,1), round(pct1k,2) from p where right(stem,1)='谷' and pct1k>0.8 order by tpi500 desc limit 20"): print(r)
print('\n# 東京 23 区の谷で終わる地名', q(f"select {STATS} from p where pc=13 and city like '%区' and stem like '%谷'"))
for r in q("select city, oaza_cho, round(h0,1), round(tpi500,1), round(pct1k,2) from p where pc=13 and city like '%区' and stem like '%谷' order by pct1k"): print(r)
