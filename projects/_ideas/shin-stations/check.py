"""新幹線の駅と計画のショートの台本 (scripts.json) を点検する。使い方: python3 check.py [担当のフォルダ名...]

引用は、tmp/.cache/shin-stations/<担当>/raw/ に保存した原文に、そのまま在ることを確かめる (空白の違いは見ない)。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE.parents[2] / "tmp/.cache/shin-stations"
AREAS = ["tokaido-sanyo", "north", "kyushu-unbuilt", "operation"]
LIMIT = 160  # 台詞の字の合計。過去の 30 秒以内の回は 142〜162 字


def flat(s):
    return re.sub(r"\s+", "", s)


def problems(w, raw):
    """raw は、保存したファイルの名前 -> 本文。"""
    bad = []
    for k in ("slug", "title", "head", "sub", "answer", "side", "lines", "note", "description"):
        if not w.get(k):
            bad.append(f"{k} が無い")
    if bad:
        return bad
    if not re.fullmatch(r"[a-z0-9-]+", w["slug"]):
        bad.append("slug は英小文字、数字、- だけ")
    if not w["title"].endswith("？") or len(w["title"]) > 40:
        bad.append("題は「？」で終わる 40 字まで")
    if len(w["head"]) > 11:
        bad.append("head は 11 字まで")
    if not 5 <= len(w["lines"]) <= 7:
        bad.append("台詞は 5〜7 行")
    total = sum(len(x["say"]) for x in w["lines"])
    if total > LIMIT:
        bad.append(f"台詞の合計は {LIMIT} 字まで (今は {total} 字)")
    if not 120 <= len(w["description"]) <= 1500 or "出典" not in w["description"]:
        bad.append("概要欄は 120〜1500 字で、出典を入れる")
    for i, x in enumerate(w["lines"]):
        cap = x.get("caption", "").split("|")
        if len(cap) != 2 or any(not 1 <= len(c) <= 11 for c in cap):
            bad.append(f"{i} 行目: 字幕は 2 行、1 行 11 字まで")
        if not x.get("picture"):
            bad.append(f"{i} 行目: 画の説明が無い")
        if 1 <= i < len(w["lines"]) - 1 and not x.get("sources"):
            bad.append(f"{i} 行目: 出典が無い")
        for s in x.get("sources", []):
            if not s.get("url", "").startswith("http"):
                bad.append(f"{i} 行目: URL が無い")
            if flat(s.get("quote", "")) == "" or flat(s["quote"]) not in flat(raw.get(s.get("file", ""), "")):
                bad.append(f"{i} 行目: 引用が原文 {s.get('file')} に無い")
            if s.get("url", "") not in w["description"]:
                bad.append(f"{i} 行目: 出典の URL が概要欄に無い {s.get('url')}")
    return bad


def saved(folder):
    """保存した原文。PDF は、pdftotext で同じ名前の .txt にしておく。"""
    return {p.name: p.read_text(errors="replace") for p in folder.iterdir() if p.suffix in (".md", ".txt", ".html")}


def main(areas):
    count, seen = 0, {}
    for a in areas:
        raw = saved(RAW / a / "raw")
        for w in json.loads((HERE / a / "scripts.json").read_text()):
            bad = problems(w, raw)
            if w.get("slug") in seen:
                bad.append(f"slug が {seen[w['slug']]} と重なる")
            seen[w.get("slug")] = a
            count += bool(bad)
            print(f"{a}/{w.get('slug')}: " + ("OK" if not bad else " / ".join(bad)))
    return count


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:] or AREAS) else 0)
