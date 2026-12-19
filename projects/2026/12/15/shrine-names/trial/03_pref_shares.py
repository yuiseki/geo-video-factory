"""都道府県ごとに、名前の付いた神社のうち各系統が何割かを出し、1 位と 2 位の系統を並べる。
あわせて、面の大きさ (祠ほどの小ささか) で系統の順位が変わるかを見る。

データ: REPO/tmp/.cache/shrine-names/shrines_classified.parquet (02_classify_names.py の出力)

方法:
  - 分母は「系統が付いた神社 + その他」(名前があり、建物の名・総称でない神社)。名前なしは除く。
    OSM の網羅率が都道府県で違うので、数ではなく割合で比べる。
  - 面の本当の広さは way_area * cos(lat)^2 (EPSG:3857 の膨らみを戻す)。
  - 広さで 3 つに分ける: 30 m2 未満 (祠ほど)、30〜150 m2、150 m2 以上。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/03_pref_shares.py
出力: 標準出力と research/data/pref_top_lineage.csv, research/data/size_band_by_lineage.csv
"""
import os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
F = os.path.join(REPO, "tmp/.cache/shrine-names/shrines_classified.parquet")
OUTD = os.path.abspath(os.path.join(HERE, "../research/data"))

c = duckdb.connect()
c.execute(f"""
CREATE VIEW s AS SELECT *, way_area*pow(cos(radians(lat)),2) AS area_m2 FROM '{F}'
WHERE pref IS NOT NULL AND kei NOT IN ('名前なし','建物の名・総称')
""")
c.execute("""
CREATE TABLE share AS
SELECT pref_code, pref, kei, count(*) n,
       count(*)::DOUBLE / sum(count(*)) OVER (PARTITION BY pref_code) AS share,
       sum(count(*)) OVER (PARTITION BY pref_code) AS denom
FROM s GROUP BY pref_code, pref, kei
""")
c.execute("""
CREATE TABLE ranked AS
SELECT *, row_number() OVER (PARTITION BY pref_code ORDER BY n DESC) rk
FROM share WHERE kei <> 'その他'
""")
rows = c.execute("""
SELECT a.pref_code, a.pref, a.denom, a.kei, a.n, round(a.share*100,1),
       b.kei, b.n, round(b.share*100,1)
FROM ranked a JOIN ranked b ON a.pref_code=b.pref_code AND b.rk=2
WHERE a.rk=1 ORDER BY a.pref_code
""").fetchall()
with open(f"{OUTD}/pref_top_lineage.csv", "w") as f:
    f.write("pref_code,pref,denom,top1,top1_n,top1_pct,top2,top2_n,top2_pct\n")
    for r in rows:
        f.write(",".join(map(str, r)) + "\n")
        print(r)

print("\n系統ごとに、割合がいちばん高い都道府県 (分母 100 以上)")
for r in c.execute("""
SELECT kei, arg_max(pref, share), round(max(share)*100,1),
       round(sum(n)::DOUBLE*100/ (SELECT count(*) FROM s),1) AS national_pct
FROM share WHERE denom>=100 AND kei<>'その他' GROUP BY kei ORDER BY national_pct DESC
""").fetchall():
    print(r)

print("\n広さの帯ごとの系統の順位 (面だけ)")
c.execute("""
CREATE TABLE band AS SELECT kei,
  CASE WHEN area_m2<30 THEN 'a_<30' WHEN area_m2<150 THEN 'b_30-150' ELSE 'c_>=150' END AS band,
  count(*) n FROM s WHERE src='polygon' GROUP BY ALL
""")
c.execute(f"COPY (SELECT * FROM band ORDER BY band, n DESC) TO '{OUTD}/size_band_by_lineage.csv'")
for b in ["a_<30", "b_30-150", "c_>=150"]:
    print(b, c.execute(f"SELECT kei, n FROM band WHERE band='{b}' AND kei<>'その他' ORDER BY n DESC LIMIT 6").fetchall())
