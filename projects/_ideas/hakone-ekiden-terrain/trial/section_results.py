"""Section-by-section results of the Hakone Ekiden (82nd-102nd) from the official site, and how far apart runners finish.

取得: https://www.hakone-ekiden.jp/record/tournament-section.php?tn=<番号>&section=<区> (公式サイト、関東学生陸上競技連盟・読売新聞社)
置き場: REPO/tmp/.cache/hakone-ekiden-terrain/official/ (取り直せる)
出力: 同 results.json と spread.txt。順位の付いた走者だけを数え、「参考」(関東学生連合など) は外す。
使い方: python3 trial/section_results.py [--fetch]
"""
import html
import json
import re
import statistics as st
import sys
import time
import urllib.request
from pathlib import Path

REPO = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp/.cache/hakone-ekiden-terrain/official"
RACES = range(82, 103)
# 公式サイトの大会の番号 tn は第 96 回までは回と同じで、その先は飛び飛びになっている (2026-12-22 に確かめた)
TN = {97: 99, 98: 101, 99: 102, 100: 103, 101: 104, 102: 106}


def plain(src):
    src = re.sub(r"(?s)<(script|style).*?</\1>", "", src)
    return [x.strip() for x in html.unescape(re.sub(r"<[^>]+>", "\n", src)).split("\n") if x.strip()]


def seconds(s):
    m = re.fullmatch(r"(?:(\d+)時間)?(\d+)分(\d+)秒", s)
    return int(m[1] or 0) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None


def fetch():
    CACHE.mkdir(parents=True, exist_ok=True)
    for n in RACES:
        for sec in range(1, 11):
            p = CACHE / f"r{n:03d}_s{sec:02d}.html"
            if p.exists():
                continue
            u = f"https://www.hakone-ekiden.jp/record/tournament-section.php?tn={TN.get(n, n)}&section={sec}"
            with urllib.request.urlopen(u, timeout=40) as r:
                p.write_bytes(r.read())
            time.sleep(0.4)


def main():
    if "--fetch" in sys.argv:
        fetch()
    out = {}
    for n in RACES:
        for sec in range(1, 11):
            src = (CACHE / f"r{n:03d}_s{sec:02d}.html").read_text(encoding="utf-8")
            row = plain(src)
            assert any(f"区間詳細{n}回" in x for x in row[:3]), (n, sec, row[:5])
            times = []
            for i, x in enumerate(row):
                v = seconds(x)
                if v and 3000 < v < 7200 and re.fullmatch(r"\d+", row[i - 3]):
                    times.append(v)
            out[f"{n}-{sec}"] = times
    (CACHE / "results.json").write_text(json.dumps(out), encoding="utf-8")
    rep = []
    for lo, hi in ((93, 102), (82, 92)):
        rep.append(f"== 第{lo}〜{hi}回: 区間 1 位と 10 位の差、1 位と最下位の差、標準偏差 (各回の値の平均、秒) と完走者数 ==")
        for sec in range(1, 11):
            t = [sorted(out[f"{n}-{sec}"]) for n in range(lo, hi + 1)]
            g10, gl = [a[9] - a[0] for a in t], [a[-1] - a[0] for a in t]
            rep.append(f"{sec:2d}区  1-10位 {st.mean(g10):6.1f}  中央値 {st.median(g10):6.1f}  1-最下位 {st.mean(gl):6.1f}"
                       f"  SD {st.mean(st.pstdev(a) for a in t):5.1f}  人数 {[len(a) for a in t]}  各回 {g10}")
    (CACHE / "spread.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
