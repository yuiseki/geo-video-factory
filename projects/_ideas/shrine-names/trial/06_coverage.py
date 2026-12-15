"""OSM の神社の数を、文化庁『宗教年鑑 令和7年版』の都道府県別の神社の数 (宗教団体、宗教法人を含む) と比べる。

データ:
  - REPO/tmp/.cache/shrine-names/shrines_classified.parquet (02 の出力)
  - research/data/shukyo_nenkan_r07_jinja_by_pref.csv (宗教年鑑 令和7年版 p.36 の「⑵ 都道府県別」の神社の列を
    書き写したもの。47 都道府県の和 80,570 が表の総数 80,570 と一致することを確かめた)

方法: 都道府県ごとに OSM の神社の数 / 宗教年鑑の神社の数 を出す。OSM は法人でない祠も含むので 100% を超えうる。
      名前の付いた社に限った比も出す。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/06_coverage.py
出力: research/data/coverage_by_pref.csv と標準出力
"""
import os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
F = os.path.join(REPO, "tmp/.cache/shrine-names/shrines_classified.parquet")
DD = os.path.abspath(os.path.join(HERE, "../research/data"))
c = duckdb.connect()
c.execute(f"""
CREATE TABLE cov AS
SELECT n.pref_code, n.pref_short, n.jinja AS nenkan,
       count(s.osm_id) AS osm,
       count(s.osm_id) FILTER (WHERE s.kei NOT IN ('名前なし','建物の名・総称')) AS osm_named,
       round(count(s.osm_id)*100.0/n.jinja,1) AS cov_pct,
       round(count(s.osm_id) FILTER (WHERE s.kei NOT IN ('名前なし','建物の名・総称'))*100.0/n.jinja,1) AS named_cov_pct
FROM read_csv('{DD}/shukyo_nenkan_r07_jinja_by_pref.csv', types={{'pref_code':'VARCHAR'}}) n
LEFT JOIN '{F}' s ON s.pref_code = n.pref_code
GROUP BY n.pref_code, n.pref_short, n.jinja ORDER BY n.pref_code
""")
c.execute(f"COPY cov TO '{DD}/coverage_by_pref.csv'")
for r in c.execute("SELECT * FROM cov ORDER BY cov_pct DESC").fetchall():
    print(r)
print(c.execute("SELECT sum(nenkan), sum(osm), round(sum(osm)*100.0/sum(nenkan),1), "
                "corr(osm, nenkan) FROM cov").fetchall())
