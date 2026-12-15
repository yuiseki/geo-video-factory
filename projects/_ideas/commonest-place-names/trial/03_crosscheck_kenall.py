"""ABR の数え方を、別の出どころ (日本郵便の郵便番号データ KEN_ALL) で突き合わせる。

データ:
  日本郵便「郵便番号データ (読み仮名データの促音・拗音を小書きで表記するもの)」全国一括 ken_all.zip
  https://www.post.japanpost.jp/zipcode/dl/kogaki-zip.html から取得 (2026-12-15)。
  REPO/tmp/.cache/commonest-place-names/dl_kenall/ken_all_utf8.csv (CP932 を UTF-8 に変換したもの)
  ABR 側: 01_count_names.py の oaza.parquet

方法:
  - KEN_ALL の 町域名 から括弧の中 (丁目や番地の注記) を外し、「以下に掲載がない場合」「一円」
    「の次に番地がくる場合」を除く。先頭の「大字」「字」も外す。
  - 単位は 全国地方公共団体コード 5 桁と町域名の組。ABR と同じく完全一致の順位を出す。
  - 末尾が「町」の町域の読み (ﾏﾁ / ﾁｮｳ) と、末尾が「谷」の読み (ﾔ / ﾀﾆ・ﾀﾞﾆ) を都道府県別に数え、
    ABR の割合と並べる。

使い方 (REPO で、01 の後に):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I projects/_ideas/commonest-place-names/trial/03_crosscheck_kenall.py
"""
import os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
CACHE = os.path.join(REPO, 'tmp/.cache/commonest-place-names')
K = os.path.join(CACHE, 'dl_kenall/ken_all_utf8.csv')

con = duckdb.connect()
q = lambda s: con.execute(s).fetchall()
con.execute(f"""
create table k as
select distinct column00 as code, column06 as pref, column07 as city,
  regexp_replace(regexp_replace(column08, '（.*$', ''), '^(大字|字)', '') as name,
  regexp_replace(regexp_replace(column05, '\\(.*$', ''), '^(ｵｵｱｻﾞ|ｱｻﾞ)', '') as kana
from read_csv('{K}', header=false, all_varchar=true)
where column08 not in ('以下に掲載がない場合') and column08 not like '%一円' and column08 not like '%の次に番地がくる場合'
""")
con.execute("create table kn as select code, name, any_value(pref) pref, any_value(kana) kana from k where name <> '' group by 1, 2")
print('KEN_ALL の 町域 (コードと名前の組):', q("select count(*) from kn")[0][0])
print('\n== KEN_ALL 完全一致 上位 25 ==')
for i, r in enumerate(q("select name, count(*) n from kn group by 1 order by n desc, name limit 25"), 1):
    print(i, *r)

U = os.path.join(CACHE, 'oaza.parquet')
print('\n== 都道府県別 町=マチ の割合 (KEN_ALL / ABR) ==')
rows = q(f"""
with a as (select pref, avg((kana like '%マチ')::int) r, count(*) n from '{U}' where name like '%町' and length(name)>1
           and (kana like '%マチ' or kana like '%チヨウ') group by 1),
     b as (select pref, avg((kana like '%ﾏﾁ')::int) r, count(*) n from kn where name like '%町' and length(name)>1
           and (kana like '%ﾏﾁ' or kana like '%ﾁｮｳ') group by 1)
select a.pref, round(100*b.r,1), b.n, round(100*a.r,1), a.n from a join b using (pref) order by a.r desc
""")
for r in rows:
    print(r)
print('\n== 都道府県別 谷=ヤ の割合 (KEN_ALL / ABR) 、谷が 10 以上 ==')
rows = q(f"""
with a as (select pref, avg((kana like '%ヤ')::int) r, count(*) n from '{U}' where name like '%谷'
           and (kana like '%ヤ' or kana like '%タニ' or kana like '%ダニ') group by 1),
     b as (select pref, avg((kana like '%ﾔ')::int) r, count(*) n from kn where name like '%谷'
           and (kana like '%ﾔ' or kana like '%ﾀﾆ' or kana like '%ﾀﾞﾆ') group by 1)
select a.pref, round(100*b.r,1), b.n, round(100*a.r,1), a.n from a join b using (pref) where a.n >= 10 order by a.r desc
""")
for r in rows:
    print(r)
