"""鉄道か軌道の許しを受けて客を運んだモノレール 16 本の一覧を書き出し、数える。

再現の手順 (リポジトリの根で、1 つずつ順に):
  python3 projects/_ideas/vanished-monorails/trial/01_count.py
  python3 projects/_ideas/vanished-monorails/trial/02_cost.py
  python3 projects/_ideas/vanished-monorails/trial/03_charts.py
  python3 projects/_ideas/vanished-monorails/trial/04_pairs.py
02 は国土交通省の建設工事費デフレーター (年度次) の Excel を
  tmp/.cache/vanished-monorails/defl/nendo.xlsx に置いてから動かす。
03 の全国の地図は jp-admin の prefectures.parquet があるフォルダを JP_ADMIN_DIR で渡す。
04 の線は、OSM の日本の抽出から abandoned:railway=monorail を抜いた
  tmp/.cache/vanished-monorails/rail.geojsonseq があるときだけ重ねる。

数える単位は事業者ごとの路線網。千葉の 1 号線と 2 号線、大阪の本線と彩都線は、それぞれ 1 本。
「営業中」には、休止したまま廃止を待っていた期間を入れない。last は休止または廃止の日 (その日は走っていない)。
length は廃止の時、いま走る路線は 2026 年の営業キロ。
"""
import csv
import datetime as dt
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "research/monorails.csv"
TODAY = dt.date(2026, 12, 24)
LAW = dt.date(1972, 11, 17)  # 都市モノレールの整備の促進に関する法律の公布

FIELDS = "name operator length_km type purpose aid lon lat open last closed date_source".split()
# purpose: 園=遊園地や動物園の足、博=博覧会と市街の足、空=空港の足、街=住宅地や市街の足
# aid: 1974 年度からの、支柱と桁を道路の一部として造る補助を受けた路線
ROWS = [
    ("上野", "東京都交通局", 0.3, "懸垂", "園", 0, 139.770, 35.715, "1957-12-17", "2019-11-01", "2023-12-27", "廃止は公的、開業は二次"),
    ("犬山", "名古屋鉄道", 1.2, "跨座", "園", 0, 136.950, 35.391, "1962-03-21", "2008-12-28", "2008-12-28", "廃止は公的、開業は二次"),
    ("よみうりランド", "関東レース倶楽部", 3.0, "跨座", "園", 0, 139.517, 35.624, "1964-01-01", "1978-12-01", "1978-12-01", "年は公的、日は二次"),
    ("東山公園", "名古屋市交通局協力会", 0.5, "懸垂", "園", 0, 136.978, 35.157, "1964-02-08", "1974-06-01", "1974-12-18", "年は公的、日は二次"),
    ("東京モノレール", "東京モノレール", 17.8, "跨座", "空", 0, 139.757, 35.60, "1964-09-17", "", "", "公的"),
    ("向ヶ丘遊園", "小田急電鉄", 1.1, "跨座", "園", 0, 139.569, 35.614, "1966-04-23", "2000-02-13", "2001-02-01", "廃止は公的、開業は二次"),
    ("ドリームランド", "ドリーム交通", 5.3, "跨座", "園", 0, 139.51, 35.37, "1966-05-02", "1967-09-24", "2003-09-18", "廃止は公的、開業と運休は二次"),
    ("姫路", "姫路市", 1.6, "跨座", "博", 0, 134.683, 34.827, "1966-05-17", "1974-04-11", "1979-01-26", "年は公的、日は二次"),
    ("湘南モノレール", "湘南モノレール", 6.6, "懸垂", "街", 0, 139.50, 35.33, "1970-03-07", "", "", "公的"),
    ("北九州モノレール", "北九州高速鉄道", 8.8, "跨座", "街", 1, 130.88, 33.85, "1985-01-09", "", "", "公的"),
    ("千葉モノレール", "千葉都市モノレール", 15.2, "懸垂", "街", 1, 140.13, 35.62, "1988-03-28", "", "", "公的"),
    ("大阪モノレール", "大阪モノレール", 28.0, "跨座", "街", 1, 135.52, 34.80, "1990-06-01", "", "", "公的"),
    ("スカイレール", "スカイレールサービス", 1.3, "懸垂", "街", 0, 132.593, 34.427, "1998-08-28", "2024-05-01", "2024-05-01", "廃止は公的、開業は二次"),
    ("多摩モノレール", "多摩都市モノレール", 16.0, "跨座", "街", 1, 139.42, 35.68, "1998-11-27", "", "", "公的"),
    ("ディズニーリゾートライン", "舞浜リゾートライン", 5.0, "跨座", "園", 0, 139.88, 35.63, "2001-07-27", "", "", "公的"),
    ("ゆいレール", "沖縄都市モノレール", 17.0, "跨座", "街", 1, 127.70, 26.22, "2003-08-10", "", "", "公的"),
]


def load():
    rows = [dict(zip(FIELDS, r)) for r in ROWS]
    for r in rows:
        for k in ("open", "last", "closed"):
            r[k] = dt.date.fromisoformat(r[k]) if r[k] else None
        r["days"] = ((r["last"] or TODAY) - r["open"]).days
    return rows


def running(rows, day):
    return [r for r in rows if r["open"] <= day and (r["last"] is None or r["last"] > day)]


def main():
    rows = load()
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS + ["service_years"])
        for r in rows:
            w.writerow([("" if r[k] is None else r[k]) for k in FIELDS] + [round(r["days"] / 365.25, 1)])
    gone = [r for r in rows if r["closed"]]
    live = [r for r in rows if not r["closed"]]
    print("全部", len(rows), "消えた", len(gone), "走る", len(live), "走る km", round(sum(r["length_km"] for r in live), 1),
          "消えた km", round(sum(r["length_km"] for r in gone), 1))
    for label, test in (("法律の前", lambda r: r["open"] < LAW), ("法律の後", lambda r: r["open"] >= LAW),
                        ("道路の補助", lambda r: r["aid"]), ("補助なし", lambda r: not r["aid"]),
                        *((p, lambda r, p=p: r["purpose"] == p) for p in "園博空街"),
                        ("跨座", lambda r: r["type"] == "跨座"), ("懸垂", lambda r: r["type"] == "懸垂"),
                        ("2 km 未満", lambda r: r["length_km"] < 2), ("5.5 km 以上", lambda r: r["length_km"] >= 5.5)):
        s = [r for r in rows if test(r)]
        print(f"{label}: {len(s)} 本のうち消えた {sum(bool(r['closed']) for r in s)}", [r["name"] for r in s])
    print("営業した長さ")
    for r in sorted(rows, key=lambda r: r["days"]):
        print("  ", r["name"], r["days"], "日", round(r["days"] / 365.25, 1), "年", "" if r["closed"] else "(いまも)")
    ueno = next(r for r in rows if r["name"] == "上野")
    tokyo = next(r for r in rows if r["name"] == "東京モノレール")
    print("東京が上野の営業の長さを抜いた日", tokyo["open"] + dt.timedelta(days=ueno["days"] + 1))
    prev = None
    for y in range(1957, 2027):
        n = len(running(rows, min(dt.date(y, 12, 31), TODAY)))
        if n != prev:
            print(y, n, end=" / ")
        prev = n
    print()


if __name__ == "__main__":
    main()
