"""国土数値情報「海水浴台帳」(1984 年) を表にして、県ごとの数、東京湾と大阪湾の一覧を出す。

出典: 国土交通省 国土数値情報 海水浴台帳データ (C25-59T、PDL1.0)
  https://nlftp.mlit.go.jp/ksj/gmlold/datalist/gmlold_KsjTmplt-C25.html
再現の手順 (リポジトリの根で):
  1. 上のページの zip を tmp/.cache/vanished-beaches/ksj/x/ に展開する
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 -I projects/_ideas/vanished-beaches/trial/01_ledger1984.py
出力: tmp/.cache/vanished-beaches/out/ledger1984.csv
"""
from pathlib import Path
import xml.etree.ElementTree as ET
import pandas as pd

C = Path(__file__).resolve().parents[4] / "tmp/.cache/vanished-beaches"
K = "{http://nlftp.mlit.go.jp/ksj/schemas/ksj-app}"
rows = []
for b in ET.parse(C / "ksj/x/C25-59T.xml").getroot().iter(K + "SwimmingBeachLedger"):
    t = lambda n: (b.findtext(K + n) or "").strip()
    r = dict(mesh2=t("secondaryMeshCode"), code=t("administrativeAreaCode"), n=t("totalNumberOfSwimmingBeaches"),
             length_m=int(t("length") or 0) / 10, no=t("swimBeachNumber"), name=t("swimBeachName"), admin=t("administrator"))
    for tag, p in (("numberOfVisitors", "u"), ("resultOfWaterQualitySurvey", "q")):
        e = b.find(K + tag)
        for y in range(56, 63):
            v = e.findtext(f".//{K}s{y}") if e is not None else None
            r[f"{p}{y}"] = int(v) if v and v.strip().lstrip("-").isdigit() else None
    rows.append(r)
d = pd.DataFrame(rows)
d["pref"] = d.code.str[:2]
print("行", len(d), " 名前と市町村とメッシュが同じ行を 1 つにすると", len(d.drop_duplicates(["code", "name", "mesh2"])),
      " 名前と市町村だけなら", len(d.drop_duplicates(["code", "name"])))
d.to_csv(C / "out/ledger1984.csv", index=False)
u = d.drop_duplicates(["code", "name"])
print(u.groupby("pref").size().to_dict())
for y in range(56, 63):
    print("昭和", y, "利用者の記入あり", int((u[f"u{y}"] > 0).sum()), "合計(千人)", int(u[f"u{y}"].fillna(0).sum()),
          "1万人以上", int((u[f"u{y}"] >= 10).sum()), "5万人以上", int((u[f"u{y}"] >= 50).sum()),
          "10万人以上", int((u[f"u{y}"] >= 100).sum()), "水質", u[f"q{y}"].value_counts().to_dict())
pd.set_option("display.width", 200, "display.max_rows", 400)
print(u[u.pref.isin(["12", "13", "14", "27", "28"])][["mesh2", "code", "name", "length_m", "u56", "u59", "u62", "q59"]].to_string())
