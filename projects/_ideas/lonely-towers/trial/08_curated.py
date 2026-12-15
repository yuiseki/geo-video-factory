"""選んだ候補 (公表の高さ) について、孤立の度合いを 2 つの物差しで測り直す。

データ: 04 の仲間の一覧 (OSM の高さ・階数タグ 30 m 以上 + Wikidata の高さ 30 m 以上・階数 15 以上) に、
        抜けていた建物を手で足す (MANUAL、出典は Wikipedia の座標と高さ)。
物差し:
  A  d_half: 公表の高さ H の半分以上の建物・構造物 (ダム、滝、山、橋は除く) が、150 m より先でいちばん近くて何 km か。
  A' d_half_1km: 同じだが、1 km 以内を数えない (トマムの 2 棟のような「同じ開発の仲間」を 1 つの塊として見る)。
  ほかに、周り 3x3 の 1 km メッシュの人口 (国勢調査 2020) を 04 の値から付ける。
出力: trial/out/curated.csv
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/08_curated.py
"""
import duckdb, csv
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
C = f'{REPO}/tmp/.cache/lonely-towers'
OUT = f'{REPO}/projects/_ideas/lonely-towers/trial/out/curated.csv'
# 名前, 種類, 公表の高さ m, 年, lon, lat, 高さと年の出典
CUR = [
 ('SiSりんくうタワー (旧りんくうゲートタワービル)', '人が入る', 256.1, 1996, 135.29985, 34.41127, 'Wikipedia'),
 ('シェラトン・グランデ・オーシャンリゾート (シーガイア)', '人が入る', 154.0, 1994, 131.472833, 31.974611, 'Wikipedia 各都道府県で最も高いビル'),
 ('群馬県庁舎', '人が入る', 153.8, 1999, 139.06042, 36.3907, 'Wikipedia'),
 ('高松シンボルタワー', '人が入る', 151.3, 2004, 134.04657, 34.35244, 'Wikipedia 各都道府県で最も高いビル'),
 ('びわ湖大津プリンスホテル', '人が入る', 136.67, 1989, 135.88871, 35.00489, 'Wikipedia 各都道府県で最も高いビル'),
 ('スカイタワー41', '人が入る', 133.95, 1999, 140.281639, 38.138222, 'Wikipedia'),
 ('郡山ビッグアイ', '人が入る', 132.6, 2001, 140.38827, 37.39983, 'Wikipedia 各都道府県で最も高いビル'),
 ('ザ・タワー (星野リゾート トマム)', '人が入る', 118.8, None, 142.63081, 43.06339, 'OSM 36 階 x 3.3 (未照合)'),
 ('茨城県庁舎', '人が入る', 116.0, 1999, 140.44691, 36.3419, 'Wikipedia 各都道府県で最も高いビル'),
 ('スカイステージ33 (小牧)', '人が入る', 110.6, None, 136.98365, 35.30237, 'Wikidata'),
 ('鴨川グランドタワー', '人が入る', 108.9, None, 140.11221, 35.11271, 'OSM 33 階 x 3.3 (未照合)'),
 ('今治国際ホテル', '人が入る', 101.7, 1996, 133.00053, 34.06205, 'Wikipedia 各都道府県で最も高いビル'),
 ('苗場プリンスホテル 6 号館付近 (湯沢町)', '人が入る', 99.0, None, 138.79536, 36.78993, 'OSM height (未照合)'),
 ('ミッドライズタワー多治見', '人が入る', 96.5, None, 137.1195, 35.33397, 'OSM height'),
 ('ANA クラウンプラザ安比高原 タワー棟', '人が入る', 62.7, None, 140.96948, 40.0024, 'OSM 19 階 x 3.3 (未照合)'),
 ('G1TOWER (日立のエレベーター試験塔)', '塔', 213.5, 2010, 140.51389, 36.40224, 'Wikipedia'),
 ('広野火力発電所の煙突', '塔', 230.0, None, 141.01908, 37.23897, 'OSM height (未照合)'),
 ('第二大煙突 (大分)', '塔', 200.0, 1972, 131.87712, 33.25834, 'OSM height、start_date (未照合)'),
 ('SOLAÉ (三菱電機のエレベーター試験塔)', '塔', 173.0, 2007, 136.81931, 35.245, 'Wikipedia'),
 ('フジテックのエレベーター研究塔 (彦根)', '塔', 170.0, 2006, 136.28136, 35.29694, 'Wikipedia SOLAÉ の順位表'),
 ('ゴールドタワー (宇多津)', '塔', 158.0, 1988, 133.80838, 34.3114, 'Wikidata'),
 ('海峡ゆめタワー', '塔', 153.0, 1996, 130.92974, 33.9498, 'Wikipedia 各都道府県で最も高いビルの脚注'),
 ('クロスランドおやべ 展望塔', '塔', 118.0, None, 136.87867, 36.65667, 'Wikipedia'),
 ('南レク馬瀬山公園 宇和海展望タワー', '塔', 110.0, 1977, 132.55185, 32.95102, 'OSM'),
 ('望郷の塔 (根室)', '塔', 96.0, 1987, 145.80846, 43.38513, 'OSM height、落成は Wikipedia'),
 ('牛久大仏', '像', 120.0, 1993, 140.22028, 35.9825, 'Wikipedia'),
 ('世界平和大観音 (淡路、2023 年に撤去済み)', '像', 100.0, 1982, 134.97678, 34.50294, 'Wikipedia'),
 ('北海道天徳大観音 (芦別)', '像', 88.0, None, 142.198, 43.5281, 'Wikidata'),
 ('加賀大観音', '像', 73.0, None, 136.34889, 36.32583, 'Wikidata'),
]
MANUAL = [  # 仲間の一覧に無かったもの: 名前, 高さ, lon, lat
 ('霞城セントラル', 114.65, 140.326722, 38.249917),
 ('シェラトン・グランデ・オーシャンリゾート', 154.0, 131.472833, 31.974611),
 ('鹿児島中央タワー', 99.98, 130.5418, 31.5842),          # 座標は鹿児島中央駅前の概略 (未照合)
 ('OASISひろば21', 101.17, 131.6106, 33.2353),            # 座標は大分市中心部の概略 (未照合)
 ('B-Con Plaza グローバルタワー', 125.0, 131.4922, 33.2908), # 座標は別府市の概略 (未照合)
]
EXCL = 'ダム|滝|峠|湖|堰|大橋|橋梁|主塔|風車|クレーン|発電所|[Hh]ydro|[Pp]ower [Ss]tation|[Dd]am'
c = duckdb.connect()
c.execute(f"""CREATE TABLE nb AS SELECT name, h, lon, lat FROM '{C}/classified.parquet' WHERE kind <> 'exclude' AND NOT regexp_matches(coalesce(name,''), '{EXCL}')
  UNION ALL SELECT name, h_est, lon, lat FROM '{C}/osm_bldg_heights.parquet' WHERE h_est >= 30 AND NOT regexp_matches(coalesce(name,''), '{EXCL}')""")
c.executemany("INSERT INTO nb VALUES (?, ?, ?, ?)", [list(m) for m in MANUAL])
rows = []
for name, kind, H, year, lon, lat, src in CUR:
    q = f"""SELECT sqrt(power((lon-{lon})*111320*cos(radians({lat})),2)+power((lat-{lat})*110950,2)) d, name, h FROM nb
            WHERE h >= {H}/2 AND abs(lon-{lon})<1.2 AND abs(lat-{lat})<1.0"""
    a = c.execute(q + " AND d > 150 ORDER BY d LIMIT 1").fetchall()
    b = c.execute(q + " AND d > 1000 ORDER BY d LIMIT 1").fetchall()
    pop = c.execute(f"SELECT pop9 FROM '{C}/merged.parquet' ORDER BY power(lon-{lon},2)+power(lat-{lat},2) LIMIT 1").fetchall()[0][0]
    fa = (round(a[0][0]/1000, 1), a[0][1], round(a[0][2])) if a else ('>100', None, None)
    fb = (round(b[0][0]/1000, 1), b[0][1], round(b[0][2])) if b else ('>100', None, None)
    rows.append([name, kind, H, year, fa[0], fa[1], fa[2], fb[0], fb[1], fb[2], pop, src])
rows.sort(key=lambda r: -(r[4] if isinstance(r[4], float) else 999))
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['name', 'kind', 'H_m', 'year', 'd_half_km', 'nearest', 'nearest_h', 'd_half_1km_km', 'nearest_1km', 'nearest_1km_h', 'pop_3x3km', 'height_source'])
    w.writerows(rows)
for r in rows: print(r)
