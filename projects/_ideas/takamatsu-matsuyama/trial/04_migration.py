"""四国の 4 つの県都へ、どの県から引っ越したか。住民基本台帳人口移動報告 (手元の複製 estat-jumin-idou) から数える。
使い方 (リポジトリの根で): 環境変数 IDOU に estat-jumin-idou/data/parquet の場所を入れて
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 04_migration.py"""
import os, sys, duckdb
D = os.environ["IDOU"] + "/observations/"
c = duckdb.connect(); c.execute("set memory_limit='3GB'")
if len(sys.argv) > 1:
    r = c.sql(f"select * from '{D}{sys.argv[1]}.parquet' limit 3"); print(r.columns); print(r.fetchall())
else:
    # 2020 年から 2025 年の合計。移動前の県、移動後の市
    c.sql(f"""create table m as select cat01_label src, area_code a, area_label dst, time_label y, value_num v
      from '{D}0003419943.parquet' where cat02_label='総数' and cat03_label='移動者'""")
    cities = {"37201": "高松市", "38201": "松山市", "36201": "徳島市", "39201": "高知市"}
    prefs = ["徳島県", "香川県", "愛媛県", "高知県"]
    print(c.sql("select distinct y from m order by 1").fetchall())
    for code, n in cities.items():
        t = c.sql(f"select sum(v) from m where a='{code}' and src='総数'").fetchone()[0]
        r = {p: c.sql(f"select sum(v) from m where a='{code}' and src='{p}'").fetchone()[0] for p in prefs}
        own = {"37": "香川県", "38": "愛媛県", "36": "徳島県", "39": "高知県"}[code[:2]]
        oth = sum(v for p, v in r.items() if p != own)
        print(n, "総数", t, r, "四国のほかの 3 県から", oth)
        print("  上位", c.sql(f"select src,sum(v) s from m where a='{code}' and src not in ('総数','{own}') group by 1 order by s desc limit 7").fetchall())
    print("四国 4 県どうしの県の間")
    for d in prefs:
        print(d, "へ", {p: c.sql(f"select sum(v) from m where dst='{d}' and src='{p}'").fetchone()[0] for p in prefs})
    # 4 県から、県の外のどこへ出るか
    big = c.sql("select distinct dst from m where a like '__000'").fetchall()
    for p in prefs:
        print(p, "から", c.sql(f"select dst,sum(v) s from m where src='{p}' and a like '%000' and a<>'00000' and dst<>'{p}' and right(a,3)='000' group by 1 order by s desc limit 8").fetchall())
