"""日本でいちばん多い大字・町の名前を数える。

データ:
  アドレス・ベース・レジストリ (デジタル庁、CC BY 4.0) の凍結版 abr-src-2026-09
  /sata_hdd_24tb/hf_data/__published/abr-src-2026-09/data/parquet/
    mt_town_all.parquet      町字 727,428 行 (2026-09-25 公表)
    mt_town_pos_all.parquet  代表点 (2025-10-27 公表、版がずれる)
    mt_city_pos_all.parquet  市区町村の代表点 (位置の予備)

方法:
  - 単位は「市区町村 (政令市は区) の中の、大字・町の名前 1 つ」。lg_code と名前の組で重複を落とす。
    丁目と小字の行は、同じ大字・町に属するので 1 つにまとまる。
  - 名前の正規化: 先頭の「大字」「字」を外す (登録の流儀が市町村で違うため)。
    読みは小書きの揺れ (ホンチヨウ と ホンチョウ) をそろえる。
  - 完全一致の順位、末尾の「町」を外した語幹の順位、語の部分 (接頭と接尾) の順位、
    都道府県ごとの割合 (新田、沢、谷、条、ケ丘、町の読み マチ/チョウ、谷の読み ヤ/タニ) を出す。
  - 位置: 大字・町の下の代表点 (machiaza_id の上 4 桁が同じもの) の平均。無ければ市区町村の代表点。
  - 小字は都道府県ごとの登録の偏りが大きい (福島 8 万行、岡山 2 行) ので、全国の順位には使わない。

出力: REPO/tmp/.cache/commonest-place-names/ に oaza.parquet、各種の csv。標準出力に要約。

使い方 (REPO で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I projects/_ideas/commonest-place-names/trial/01_count_names.py
"""
import os
import duckdb

ABR = '/sata_hdd_24tb/hf_data/__published/abr-src-2026-09/data/parquet'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
OUT = os.path.join(REPO, 'tmp/.cache/commonest-place-names')
os.makedirs(OUT, exist_ok=True)

con = duckdb.connect()
q = lambda s: con.execute(s).fetchall()

KANA_FIX = "translate(oaza_cho_kana, 'ャュョッァィゥェォヶ', 'ヤユヨツアイウエオケ')"
con.execute(f"""
create table oaza as
with t as (
  select lg_code, left(machiaza_id, 4) as oaza_id, pref, city, ward,
         regexp_replace(oaza_cho, '^(大字|字)', '') as name,
         regexp_replace({KANA_FIX}, '^(オオアザ|アザ)', '') as kana,
         oaza_cho as raw
  from '{ABR}/mt_town_all.parquet' where oaza_cho <> '' and ablt_date = ''
),
g as (
  select lg_code, oaza_id, any_value(pref) pref, any_value(city) city, any_value(ward) ward,
         any_value(name) name, mode(kana) kana, any_value(raw) raw
  from t group by lg_code, oaza_id
),
pos as (
  select lg_code, left(machiaza_id, 4) oaza_id,
         avg(rep_lon::double) lon, avg(rep_lat::double) lat
  from '{ABR}/mt_town_pos_all.parquet' where rep_lon <> '' group by 1, 2
),
cpos as (
  select lg_code, rep_lon::double lon, rep_lat::double lat from '{ABR}/mt_city_pos_all.parquet'
)
select g.*, coalesce(pos.lon, cpos.lon) lon, coalesce(pos.lat, cpos.lat) lat,
       pos.lon is not null as own_pos
from g left join pos using (lg_code, oaza_id) left join cpos using (lg_code)
""")
# 同じ市区町村に同名の大字が別 id で 2 つある場合を 1 つにする
con.execute("""
create table u as
select lg_code, name, any_value(pref) pref, any_value(city) city, any_value(ward) ward,
       mode(kana) kana, avg(lon) lon, avg(lat) lat, bool_or(own_pos) own_pos
from oaza group by lg_code, name
""")
con.execute(f"copy u to '{OUT}/oaza.parquet'")
N = q("select count(*) from u")[0][0]
print('大字・町 (lg_code と名前の組):', N, ' 自前の代表点あり:', q("select count(*) from u where own_pos")[0][0])
print('大字/字 の接頭を外した数:', q("select count(*) from oaza where raw <> name")[0][0])

print('\n== 完全一致 上位 40 ==')
rows = q("select name, count(*) n, count(distinct pref) np from u group by 1 order by n desc, name limit 40")
for i, (n, c, p) in enumerate(rows, 1):
    print(i, n, c, f'{p}都道府県')
con.execute(f"copy (select name, count(*) n, count(distinct pref) n_pref from u group by 1 order by n desc) to '{OUT}/rank_exact.csv'")

print('\n== 語幹 (末尾の 町 を外し、X と X町 を合算) 上位 30 ==')
con.execute("create table s as select *, case when length(name) > 1 and name like '%町' then left(name, length(name)-1) else name end stem from u")
for r in q("select stem, count(*) n, sum((name like '%町')::int) with_machi from s group by 1 order by n desc limit 30"):
    print(r)
con.execute(f"copy (select stem, count(*) n from s group by 1 order by n desc) to '{OUT}/rank_stem.csv'")

print('\n== 名前の長さ ==')
print(q("select length(name) l, count(*) from u group by 1 order by 1 limit 12"))
print('1 文字の名前 上位:', q("select name, count(*) n from u where length(name)=1 group by 1 order by n desc limit 15"))

print('\n== 接尾 (末尾の語) ==')
SUF = ['町', '新田', '新町', '本町', '田', '谷', '沢', '澤', '川', '山', '野', '原', '島', '崎', '浜', '台', '丘', '岡', '条', '通', '村', '新', '内', '口', '尻', '畑', '平', '窪', '久保', '坂', '江', '浦', '場', '屋', '宮', '寺', '林', '森', '井', '松', '木', '石', '戸', '瀬', '関']
for s_ in SUF:
    n = q(f"select count(*) from u where name like '%{s_}'")[0][0]
    print(s_, n, f'{100*n/N:.2f}%')

print('\n== 町 を外した上での最後の字 上位 25 ==')
for r in q("select right(stem,1) c, count(*) n from s group by 1 order by n desc limit 25"):
    print(r)

print('\n== 接頭 (最初の字) 上位 30 ==')
for r in q("select left(name,1) c, count(*) n from u group by 1 order by n desc limit 30"):
    print(r)

print('\n== 字を含む (どこでも) ==')
for c in ['田', '山', '川', '野', '谷', '沢', '新', '上', '下', '中', '東', '西', '南', '北', '大', '小', '本', '原', '島', '井', '松']:
    n = q(f"select count(*) from u where name like '%{c}%'")[0][0]
    print(c, n, f'{100*n/N:.1f}%')

# 都道府県別の指標
con.execute(f"""
create table pref_stats as
select pref, count(*) n,
  avg((name like '%新田')::int) shinden,
  avg((name like '%新田%')::int) shinden_any,
  avg((name like '%沢' or name like '%澤')::int) sawa,
  avg((name like '%谷')::int) tani,
  avg((name like '%町')::int) machi_suffix,
  avg((regexp_matches(name, '[0-9０-９一二三四五六七八九十]+条'))::int) jo,
  avg((regexp_matches(name, '(ケ|ヶ|が|ガ)?(丘|台)$'))::int) oka_dai,
  sum((name like '%町' and kana like '%マチ')::int) machi_machi,
  sum((name like '%町' and kana like '%チヨウ')::int) machi_cho,
  sum((name like '%谷' and kana like '%ヤ')::int) tani_ya,
  sum((name like '%谷' and (kana like '%タニ' or kana like '%ダニ'))::int) tani_tani,
  sum((name like '%谷' and (kana like '%ヤツ' or kana like '%ヤト' or kana like '%ヤチ'))::int) tani_yatsu,
  sum((name like '%新田' and kana like '%シンデン')::int) shinden_shinden,
  sum((name like '%新田' and (kana like '%ニツタ' or kana like '%シンタ' or kana like '%アラタ'))::int) shinden_other
from u group by pref order by min(lg_code)
""")
con.execute(f"copy pref_stats to '{OUT}/pref_stats.csv'")
print('\n== 都道府県別 ==')
for r in q("""select pref, n, round(100*shinden,1), round(100*sawa,1), round(100*tani,1), round(100*machi_suffix,1),
           machi_machi, machi_cho, tani_ya, tani_tani, tani_yatsu, round(100*oka_dai,1), round(100*jo,1) from pref_stats"""):
    print(r)

print('\n== 新田 の読み ==', q("select kana_end, count(*) from (select case when kana like '%シンデン' then 'シンデン' when kana like '%ニツタ' then 'ニッタ' when kana like '%シンタ' then 'シンタ' when kana like '%アラタ' then 'アラタ' else 'その他' end kana_end from u where name like '%新田') group by 1 order by 2 desc"))
print('新田で終わる 都道府県 上位:', q("select pref, count(*) n from u where name like '%新田' group by 1 order by n desc limit 12"))
print('新田 を含む:', q("select count(*) from u where name like '%新田%'"))
print('谷の読み 全国:', q("select sum((kana like '%ヤ')::int), sum((kana like '%タニ' or kana like '%ダニ')::int), sum((kana like '%ヤツ' or kana like '%ヤト' or kana like '%ヤチ')::int), count(*) from u where name like '%谷'"))
print('町の読み 全国:', q("select sum((kana like '%マチ')::int), sum((kana like '%チヨウ')::int), count(*) from u where name like '%町'"))

print('\n== 本町 の読みと分布 ==')
print(q("select kana, count(*) from u where name='本町' group by 1 order by 2 desc"))
print(q("select pref, count(*) from u where name='本町' group by 1 order by 2 desc limit 15"))
for nm in ['栄町', '幸町', '新町', '緑町', '旭町', '中央', '山田', '新田', '中村', '上', '下', '中']:
    print(nm, q(f"select count(*) from u where name='{nm}'")[0][0],
          q(f"select pref, count(*) from u where name='{nm}' group by 1 order by 2 desc limit 6"))
