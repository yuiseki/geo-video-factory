"""元のデータを取得する。

再現の手順 (リポジトリの根で、上から順に):
  python3 projects/_ideas/newtown-same-age/trial/01_download.py
  python3 projects/_ideas/newtown-same-age/trial/02_join.py
  python3 projects/_ideas/newtown-same-age/trial/02b_station.py <小地域の境界の parquet のフォルダ>
  python3 projects/_ideas/newtown-same-age/trial/03_analyse.py
  python3 projects/_ideas/newtown-same-age/trial/03b_types.py
  python3 projects/_ideas/newtown-same-age/trial/04_map.py <小地域の境界の parquet のフォルダ>
2 番目からは systemd-run --user --scope で MemoryMax を掛けて流す。

取得する物:
- 国土交通省「全国の住宅団地リスト」「全国のニュータウンリスト」(PDL1.0)
- 令和 7 年 (2025 年) 国勢調査の小地域集計 (e-Stat、2026-12-01 公表)。表 3 (年齢 5 歳階級、平均年齢) と
  表 7-1 (住宅の所有の関係)。ファイルの番号は都道府県ごとに 16 ずつ増える。中身の市区町村コードで照合する。
- 国勢調査の小地域集計 (e-Stat の統計 GIS) の年齢 5 歳階級、2000 年から 2020 年。
どちらも CC BY 4.0 互換。都道府県ごとに 1 件ずつ、1 秒あけて取る。
"""
import time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "tmp/.cache/newtown-same-age"
UA = {"User-Agent": "Mozilla/5.0"}
MLIT = ["001268948.xlsx", "001268949.pdf", "001257060.xls", "001257051.pdf"]
TABLES = {"age2020": "T001082", "age2015": "T000849", "age2010": "T000573",
          "age2005": "T000051", "age2000": "T000002"}
TABLES25 = {"age2025": 40527722, "tenure2025": 40527729}  # 群馬県 (10) の番号


def get(url, path, magic):
    if path.exists():
        return
    for k in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
            if data[:len(magic)] == magic:
                path.write_bytes(data)
                time.sleep(1)
                return
            print("not expected", url, data[:60], flush=True)
        except Exception as e:
            print("retry", url, e, flush=True)
        time.sleep(5 * (k + 1))
    print("FAILED", url, flush=True)


if __name__ == "__main__":
    (OUT / "mlit").mkdir(parents=True, exist_ok=True)
    for f in MLIT:
        get("https://www.mlit.go.jp/common/" + f, OUT / "mlit" / f, b"")
    for name, base in TABLES25.items():
        d = OUT / "estat" / name
        d.mkdir(parents=True, exist_ok=True)
        for p in range(1, 48):
            n = base + 16 * (p - 10)
            get(f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={n:012d}&fileKind=1", d / f"{p:02d}.csv", b"")
    print("2025 done", flush=True)
    for name, sid in TABLES.items():
        d = OUT / "estat" / name
        d.mkdir(parents=True, exist_ok=True)
        for p in range(1, 48):
            get(f"https://www.e-stat.go.jp/gis/statmap-search/data?statsId={sid}&code={p:02d}&downloadType=2",
                d / f"{p:02d}.zip", b"PK\x03\x04")
    print("== done ==")
