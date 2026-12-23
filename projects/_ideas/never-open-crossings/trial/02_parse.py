"""カルテの PDF を読み、地方ごとの一覧と突き合わせて、踏切 1 か所 1 行の表を作る (手順は 01_fetch.py の冒頭)。

- カルテから: 名前、所在地、道路、路線、事業者、ピーク時遮断時間、列車の本数、横断本数、踏切長、交通量、
  開かずの踏切の印、対策の進捗、除却年度
- 一覧 (関東、中部、近畿、九州) から: 開かずの踏切の印。カルテの読み取りと合うかを確かめる
- 開かずの踏切の数は、国の発表 (2021 年 10 月、539 か所) と、関東の一覧の集計表とも比べる
出力: tmp/.cache/never-open-crossings/crossings.csv と、開かずの踏切だけの research/open-crossings.csv
"""
import csv
import re
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/never-open-crossings"
PREF = re.compile(r"(北海道|東京都|京都府|大阪府|.{2,3}県)")


# カルテの「対策の実施状況」を目で読んで確かめた、2021 年 9 月より後の変化 (2026 年 3 月末の版)
CHANGED = {
    "hkd/0000/1": "除却 (令和5年度)", "ktr/0000/500": "除却 (令和3年度)", "ktr/0000/501": "除却 (令和3年度)",
    "ktr/0000/545": "除却 (令和4年度)", "ktr/0000/653": "除却 (令和6年度)", "ktr/0000/678": "除却 (令和6年度)",
    "ktr/0000/630": "廃止 (2026年12月7日、カルテの後の報道)",
    "ktr/0000/110": "20 分に減った", "ktr/0000/584": "18 分に減った", "ktr/0000/120": "34 分に減った",
}


def layout(pdf):
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout


def num(s):
    s = unicodedata.normalize("NFKC", s or "").replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group()) if m else None


def field(t, label, stop=r"\s{2,}|\n"):
    m = re.search(label + r"[ 　]+(\S.*?)(?:" + stop + ")", t)
    return m.group(1).strip() if m else ""


def parse(t, src):
    r = {"src": src}
    r["name"] = field(t, "踏切道名")
    r["yomi"] = field(t, "よみがな")
    r["addr"] = field(t, "所在地")
    r["road"] = field(t, "道路名")
    r["line"] = field(t, "鉄道路線名")
    r["operator"] = field(t, "鉄道事業者名")
    r["peak_min"] = num(field(t, r"ピーク時遮断時間\(分\)"))
    r["tracks"] = num(field(t, r"横断本数\(本\)"))
    r["length_m"] = num(field(t, r"踏切長\(m\)"))
    m = re.search(r"自動車交通量.*?\n(?:\s*\n)*(.*?)基準算定データ", t, re.S)
    v = unicodedata.normalize("NFKC", m.group(1)) if m else ""
    for k, lab in (("cars", "台/日"), ("people", "人/日"), ("trains", "本/日")):
        m = re.search(r"\(" + lab + r"\)\s*([\d,]+)", v)
        r[k] = num(m.group(1)) if m else None
    # カルテ踏切の基準の印: 見出しの行のあとの、最初の記号の行
    m = re.search(r"開かずの踏切\s+自動車.*?\n(.*?)法指定の状況", t, re.S)
    marks = []
    for ln in (m.group(1).split("\n") if m else []):
        c = re.findall(r"[◯○〇●\-－―ー‐−]", re.sub(r"[^\s◯○〇●\-－―ー‐−]\S*", "", ln))
        if len(c) >= 6:
            marks = c
            break
    r["marks"] = "".join("1" if c in "◯○〇●" else "0" for c in marks)
    r["open"] = r["marks"][:1]
    m = re.search(r"除却年度\s+(\S.*?)(?:\s{2,}|\n)", t)
    r["removed"] = m.group(1).strip() if m else ""
    m = re.search(r"事業完了年度.*?\n(?:\s*\n)*\s*(\S.*?)(?:\s{2,}|\n)", t)
    r["done"] = m.group(1).strip() if m else ""
    m = re.search(r"設置状況.*?\n(?:\s*\n)*(.*?)対策内容", t, re.S)
    r["progress"] = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    m = re.search(r"対策内容(.*?)事業完了年度", t, re.S)
    r["measure"] = re.sub(r"\s+", " ", m.group(1)).strip()[:400] if m else ""
    m = PREF.match(unicodedata.normalize("NFKC", r["addr"]))
    r["pref"] = m.group(1) if m else ""
    return r


def main():
    rows = []
    for region in ("hkd", "thr", "ktr", "hrr", "cbr", "kkr", "cgr", "skr", "qsr"):
        for f in sorted((CACHE / "karte" / region).glob("*.pdf")):
            pages = layout(f).split("\f")
            for i, t in enumerate(pages):
                if "踏切道安全通行カルテ" in t and "ピーク時遮断時間" in t:
                    rows.append(parse(t, f"{region}/{f.stem}/{i + 1}"))
                elif t.strip():
                    print("カルテでないページ", region, f.stem, i + 1, len(t.strip()))
                elif i == 0:
                    print("文字の無い PDF", region, f.stem)
    print("行", len(rows), Counter(r["src"][:3] for r in rows))
    for k in ("name", "addr", "line", "peak_min", "trains", "tracks", "open", "pref"):
        bad = [r["src"] for r in rows if r[k] in (None, "")]
        print("空", k, len(bad), bad[:12])
    op = [r for r in rows if r["open"] == "1"]
    print("開かず", len(op), Counter(r["pref"] for r in op).most_common())
    print("印が無いのに 40 分以上", [(r["src"], r["name"], r["peak_min"]) for r in rows if r["open"] == "0" and (r["peak_min"] or 0) >= 40][:20])
    print("印があるのに 40 分未満", [(r["src"], r["name"], r["peak_min"]) for r in op if (r["peak_min"] or 0) < 40][:20])
    # 一覧との突き合わせ
    for region in ("ktr", "cbr", "kkr", "qsr"):
        n = Counter()
        for p in pymupdf.open(CACHE / "lists" / f"{region}.pdf"):
            for tb in p.find_tables().tables:
                for c in tb.extract():
                    c = [(x or "").replace("\n", "") for x in c]
                    j = 2 if region == "kkr" else 0
                    if PREF.fullmatch(c[j]):
                        n["all"] += 1
                        n[c[j]] += "○" in c[j + 7] or "◯" in c[j + 7]
        got = Counter(r["pref"] for r in op if r["src"].startswith(region))
        print("一覧", region, n["all"], {k: (v, got[k]) for k, v in n.items() if k != "all" and (v or got[k])})
    out = Path(__file__).resolve().parents[1] / "research/open-crossings.csv"
    keep = {"pref": "都道府県", "name": "踏切", "addr": "所在地", "operator": "事業者", "line": "路線", "peak_min": "混む1時間に閉まる分",
            "trains": "1日の列車", "tracks": "線路の本数", "length_m": "踏切の長さm"}
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([*keep.values(), "2021年9月より後の変化"])
        hot = [r for r in rows if (r["peak_min"] or 0) >= 40]
        for r in sorted(hot, key=lambda r: (-r["peak_min"], r["src"])):
            v = [r[k] if not isinstance(r[k], float) else f"{r[k]:g}" for k in keep]
            v[0] = v[0] or "北海道"
            w.writerow([*v, CHANGED.get(r["src"], "")])
    print("539 か所の表", len(hot))
    with open(CACHE / "crossings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
