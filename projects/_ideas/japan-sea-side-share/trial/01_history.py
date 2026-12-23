"""8 県 (主の線) と 12 道県 (広い線) に住む人の割合の推移、1721 年から 2025 年。

再現の手順:
1. 総務省統計局「日本の長期統計系列」表 2-5 (都道府県、男女別人口、1884 から 2009 年) の xls を
   tmp/.cache/japan-sea-side-share/stat/chouki_02-05.xls に置く (元のページは閉じたので、国会図書館 WARP か Internet Archive の写し)。
2. e-Stat 国勢調査 時系列データ 第 1 表 (1920 から 2020 年) を xls に直し tmp/.cache/yamaguchi-no-big-city/src/conv/ts_pref.xls に置く。
3. e-Stat 令和 7 年国勢調査 人口等基本集計 第 1-1 表を tmp/.cache/lost-rail-cities/census2025_1-1.xlsx に置く。
4. ウィキペディア日本語版「江戸時代の日本の人口統計」の本文を stat/wp_edo.txt に置く (値を読むだけ。旧国の人口)。
5. systemd-run の上限を付けて uv run --no-project --with xlrd --with openpyxl python 01_history.py
出力: out/pref_pop.csv、out/share.csv、out/pace.csv、out/edo.csv
"""
import csv
import re

import openpyxl
import xlrd

from common import CACHE, CORE, CORE_KUNI, HONSHU, OUT, PREFS, ROOT, WIDE



def long_series():
    """1884 から 2009 年の毎年 (明治は 5 年おき)。"""
    s = xlrd.open_workbook(CACHE / "stat/chouki_02-05.xls").sheet_by_index(0)
    cols = {}
    for c in range(3, s.ncols):
        name = re.sub(r"[\s　]", "", str(s.cell_value(3, c)))
        for p in PREFS + ["全国"]:
            if name in (p, p + "都", p + "府", p + "県"):
                cols.setdefault(p, c)
    assert len(cols) == 48
    return {int(s.cell_value(r, 1)): {p: s.cell_value(r, c) for p, c in cols.items() if isinstance(s.cell_value(r, c), float)}
            for r in range(7, 105)}


def census_series():
    s = xlrd.open_workbook(ROOT / "tmp/.cache/yamaguchi-no-big-city/src/conv/ts_pref.xls").sheet_by_index(0)
    head, out = s.row_values(6), {}
    for i in range(8, s.nrows):
        m = re.match(r"(\d\d)000_(\D+)$", str(s.cell_value(i, 0)))
        if not m or "（" in m.group(2):
            continue
        p = "全国" if m.group(1) == "00" else PREFS[int(m.group(1)) - 1]
        for j, h in enumerate(head):
            y = re.match(r"(\d{4})年", str(h))
            if y and isinstance(s.cell_value(i, j), float):
                out.setdefault(int(y.group(1)), {})[p] = s.cell_value(i, j)
    ws = openpyxl.load_workbook(ROOT / "tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0]
    for r in ws.iter_rows(values_only=True):
        m = re.match(r"(\d\d)000$", str(r[5]))
        if r[0] == "a" and m:
            out.setdefault(2025, {})["全国" if m.group(1) == "00" else PREFS[int(m.group(1)) - 1]] = float(r[7])
    assert all(len(v) >= 47 for v in out.values())
    return out


def edo():
    """旧国の人口。1721 から 1846 年は武士などを除く幕府の調べ、1872 年と 1873 年は本籍人口。"""
    t = (CACHE / "stat/wp_edo.txt").read_text()
    t = t[t.index("+江戸時代の全国国別人口"):]
    t = t[:t.index("\n|}")]
    years = [int(y) for y in re.findall(r"^!style.*?（(\d{4})年）", t, re.M)][:14]
    pop = {}
    for line in t.split("\n"):
        if not line.startswith("|align=left|"):
            continue
        line = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", line)
        c = line[len("|align=left|"):].split("||")
        name = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]|&nbsp;|'", lambda m: m.group(1) or "", c[0]).strip()
        pop[name] = [int(x.replace(",", "").replace("'", "")) if re.fullmatch(r"[\d,']+", x) else None for x in c[1:15]]
    miss = [k for k in CORE_KUNI if k not in pop]
    print("旧国の数", len(pop), "見つからない", miss)
    total = next(v for k, v in pop.items() if k.startswith("以上合計"))
    return years, total, pop


def main():
    long, cen = long_series(), census_series()
    rows = []
    for y in sorted(set(long) | set(cen)):
        src = "国勢調査" if y in cen else ("乙種現住人口" if y < 1920 else "推計など")
        d = cen.get(y) or long[y]
        nat = sum(d.get(p, 0) for p in PREFS)
        hon = sum(d.get(p, 0) for p in HONSHU)
        core, wide = sum(d[p] for p in CORE), sum(d[p] for p in WIDE)
        rows.append([y, src, int(nat), int(hon), int(core), core / nat, core / hon, int(wide), wide / nat, d["北海道"] / nat, d["福岡"] / nat])
    with open(OUT / "share.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("year,source,japan,honshu,core8,core8_share,core8_share_honshu,wide12,wide12_share,hokkaido_share,fukuoka_share".split(","))
        w.writerows([[round(x, 5) if isinstance(x, float) else x for x in r] for r in rows])
    with open(OUT / "pref_pop.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year"] + PREFS)
        for y in sorted(set(long) | set(cen)):
            d = cen.get(y) or long[y]
            w.writerow([y] + [int(d[p]) if p in d else "" for p in PREFS])
    keep = [r for r in rows if r[1] != "推計など"]
    print("年 出所 8県の人口 全国比 本州比 広い線 | 10年あたりの差(pt) 縮み(%)")
    prev = None
    pace = []
    for r in keep:
        extra = ""
        if r[0] != 1945:
            if prev:
                dy = (r[0] - prev[0]) / 10
                pt, pc = (r[5] - prev[5]) * 100 / dy, ((r[5] / prev[5]) ** (1 / dy) - 1) * 100
                pc_h = ((r[6] / prev[6]) ** (1 / dy) - 1) * 100
                dp = (r[4] / prev[4]) ** (1 / dy) * 100 - 100
                pace.append([prev[0], r[0], round(pt, 3), round(pc, 2), round(pc_h, 2), round(dp, 2)])
                extra = f"{pt:+.2f} {pc:+.1f}% 本州 {pc_h:+.1f}% 人口 {dp:+.1f}%"
            prev = r
        print(r[0], r[1], f"{r[4]:,} {r[5]:.2%} {r[6]:.2%} {r[8]:.2%} |", extra)
    with open(OUT / "pace.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("from,to,core8_pt_per10y,core8_pct_per10y,core8_pct_per10y_honshu,core8_pop_pct_per10y".split(","))
        w.writerows(pace)
    years, total, pop = edo()
    print("旧国 (8 県にほぼ重なる 13 国)")
    with open(OUT / "edo.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("year,japan,core_kuni,share".split(","))
        for i, y in enumerate(years):
            c = sum(pop[k][i] for k in CORE_KUNI)
            w.writerow([y, total[i], c, round(c / total[i], 5)])
            print(y, f"{total[i]:,} {c:,} {c / total[i]:.2%}", "越後", pop["越後"][i])


if __name__ == "__main__":
    main()
