"""Snowfall normals along the line: Sekigahara against Nagoya, Gifu, Hikone, Kyoto and the Suzuka side.

データ: 気象庁 過去の気象データ検索 平年値 (年・月ごとの値)。岐阜 (prec_no=52)、滋賀 (60)、愛知 (51)、三重 (53)、京都 (61) の
      うち、雪を観測している地点 (地点の一覧の 5 番目の印が 1)。平年値は 1991〜2020 年 (雪は地点により統計期間が短い)。
方法: 地点の一覧から雪を観測する地点を拾い、平年値の表の「降雪の深さ合計」と「最深積雪」の年の値と 12〜2 月の値を読む。
      取得は 1 回ずつ 2 秒空ける。HTML は REPO/tmp/.cache/route-terrain/jma/ に置く。
出力: 標準出力と REPO/tmp/.cache/route-terrain/sekigahara_snow.json
使い方: systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% -- python3 -I 04_snow.py
"""
import json
import pathlib
import re
import time
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[6]
OUT = REPO / "tmp/.cache/route-terrain/jma"
BASE = "https://www.data.jma.go.jp/stats/etrn/"
PREFS = {52: "岐阜", 60: "滋賀", 51: "愛知", 53: "三重", 61: "京都"}


def get(name, url):
    path = OUT / name
    if not path.exists() or path.stat().st_size == 0:
        req = urllib.request.Request(BASE + url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        path.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        time.sleep(2)
    return path.read_text("utf-8", "replace")


def table(html):
    rows = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        rows.append([re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)])
    return rows


def num(text):
    m = re.match(r"-?[\d.]+", text)
    return float(m.group()) if m else None


OUT.mkdir(parents=True, exist_ok=True)
found = []
for prec, pref in PREFS.items():
    html = get(f"pref_{prec}.html", f"select/prefecture.php?prec_no={prec}")
    seen = set()
    for kind, block, name, _, la, lam, lo, lom, alt, *flags in re.findall(
            r"viewPoint\('([as])','(\d+)','([^']+)','([^']*)','(\d+)','([\d.]+)','(\d+)','([\d.]+)','([\d.-]+)','(\d)','(\d)','(\d)','(\d)','(\d)'", html):
        if flags[4] != "1" or block in seen:
            continue
        seen.add(block)
        page = "nml_sfc_ym.php" if kind == "s" else "nml_amd_ym.php"
        rows = table(get(f"nml_{prec}_{block}.html", f"view/{page}?prec_no={prec}&block_no={block}&year=&month=&day=&view="))
        head = next((r for r in rows if r and r[0] == "要素"), None)
        if kind == "s":
            # 気象台の表は見出しが 3 段。データの行では、13 番目が降雪の深さの合計、15 番目が最深積雪
            # (名古屋の表で確かめた: 年の行は 降雪 12 cm、日合計の最大 7 cm、最深積雪 8 cm)。
            i_fall, i_depth = 13, 15
        elif head and any("降雪の深さ合計" in h for h in head):
            i_fall = next(i for i, h in enumerate(head) if "降雪の深さ合計" in h)
            i_depth = next(i for i, h in enumerate(head) if "最深積雪" in h)
        else:
            print(f"  {pref} {name}: 平年値の表に降雪の列が無い")
            continue
        by = {r[0]: r for r in rows if r and r[0] in ("12月", "1月", "2月", "年", "統計期間")}
        if "年" not in by or len(by["年"]) <= i_depth:
            continue
        found.append({"pref": pref, "name": name, "block": block, "alt_m": float(alt),
                      "lat": int(la) + float(lam) / 60, "lon": int(lo) + float(lom) / 60,
                      "period": by["統計期間"][i_fall] if "統計期間" in by else None,
                      "snowfall_year_cm": num(by["年"][i_fall]), "max_depth_year_cm": num(by["年"][i_depth]),
                      "snowfall_dec_jan_feb_cm": [num(by[m][i_fall]) for m in ("12月", "1月", "2月")]})
found.sort(key=lambda s: -(s["snowfall_year_cm"] or 0))
for s in found:
    print(f"{s['pref']} {s['name']} (標高 {s['alt_m']:.0f} m、{s['lat']:.2f}N {s['lon']:.2f}E): 降雪の深さ合計 年 {s['snowfall_year_cm']} cm、"
          f"最深積雪 {s['max_depth_year_cm']} cm、統計期間 {s['period']}")
(REPO / "tmp/.cache/route-terrain/sekigahara_snow.json").write_text(json.dumps(found, ensure_ascii=False, indent=1))
