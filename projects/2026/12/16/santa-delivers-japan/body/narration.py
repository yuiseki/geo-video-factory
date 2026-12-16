"""santa-delivers-japan. The body's narration, taken from ../script.md: every line under a chapter's 語り: heading is sent to VOICEVOX,
its kana checked against RULES, and its length measured, so the video's rough length is known.

    python3 narration.py            # writes out/voice/<hash>.wav, out/timing.json, out/kana_all.txt; exit 1 on a rule failure

Uses the opening's voice, speed and synth (../opening/narration.py). RESPELL adds the body's own respellings to
the opening's. The kana of every line must still be read by a person: RULES only catch misreadings already seen.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# the opening's module has the same file name, so load it under another name
_spec = importlib.util.spec_from_file_location("opening_narration", HERE.parent / "opening" / "narration.py")
op = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(op)

OUT = HERE / "out"
GAP = 0.45            # quiet after each line
CHAPTER_GAP = 1.5     # quiet between chapters

# (written, expected kana). Kana as VOICEVOX writes them, compared without accent marks, ー read as the vowel.
RULES = [
    ("小笠原", "オガサワラ"), ("母島", "ハハジマ"), ("父島", "チチジマ"), ("青ヶ島", "アオガシマ"), ("八丈島", "ハチジョオジマ"),
    ("大東島", "ダイトオジマ"), ("与那国島", "ヨナグニジマ"), ("伊豆", "イズ"), ("那覇", "ナハ"), ("仙台", "センダイ"),
    ("北海道", "ホッカイドオ"), ("東京駅", "トオキョオエキ"), ("名古屋", "ナゴヤ"), ("大阪", "オオサカ"), ("広島", "ヒロシマ"),
    ("博多", "ハカタ"), ("鹿児島", "カゴシマ"), ("沖縄", "オキナワ"), ("秋田県", "アキタケン"), ("神奈川県", "カナガワケン"),
    ("川崎市中原区", "カワサキシナカハラク"), ("大阪府", "オオサカフ"), ("東京都", "トオキョオト"), ("築地", "ツキジ"),
    ("裃", "カミシモ"), ("三太九郎", "サンタクロオ"), ("明治33年", "メエジサンジュウサンネン"), ("45人", "ヨンジュウゴニン"),
    ("雌", "メス"), ("雄", "オス"), ("角", "ツノ"), ("巡回セールスマン問題", "ジュンカイセエルスマンモンダイ"),
    ("ウォータールー", "ウォオタアルウ"), ("LKH", "エルケエエイチ"), ("NORAD", "ノオラッド"), ("ショウプ", "ショオプ"),
    ("大佐", "タイサ"), ("1キロメッシュ", "イチキロメッシュ"), ("1キロ四方", "イチキロシホオ"), ("1つ目", "ヒトツメ"),
    ("2つ目", "フタツメ"), ("3つ目", "ミッツメ"), ("3つ", "ミッツ"), ("1本", "イッポン"), ("1便", "イチビン"),
    ("6日", "ムイカ"), ("24時間", "ニジュウヨジカン"), ("12時間", "ジュウニジカン"), ("8個", "ハッコ"), ("3個", "サンコ"),
    ("6倍", "ロクバイ"), ("3分の1", "サンブンノイチ"), ("6割", "ロクワリ"), ("7割", "ナナワリ"), ("13倍", "ジュウサンバイ"),
    ("5周", "ゴシュウ"), ("1軒", "イッケン"), ("10台", "ジュウダイ"), ("1年", "イチネン"), ("80回", "ハチジュッカイ"),
    ("6時", "ロクジ"), ("夕方", "ユウガタ"), ("明け方", "アケガタ"), ("夜中", "ヨナカ"), ("高評価", "コオヒョオカ"), ("異変", "イヘン"),
    ("1マス", "ヒトマス"), ("日本中", "ニホンジュウ"), ("4,343人", "ヨンセンサンビャクヨンジュウサンニン"),
]
WRONG = ["ニッポン", "フンノ", "ニ/ホン"]   # フンノ: 3分の1 read as minutes; ニ/ホン: 日本の split as 二本の


def lines_from_script(md: str) -> list[tuple[str, str]]:
    """(chapter number, line) for each 「…」 bullet under a chapter's 語り: heading, in order."""
    out, chap, inside = [], None, False
    for raw in md.splitlines():
        m = re.match(r"## (\d+)\. ", raw)
        if raw.startswith("## "):
            chap, inside = (m.group(1) if m else None), False
            continue
        if raw.strip() == "語り:":
            inside = chap is not None
            continue
        if raw.strip().endswith(":") and not raw.startswith("- "):
            inside = False
            continue
        lm = re.match(r"- 「(.+)」\s*$", raw)
        if inside and lm:
            out.append((chap, lm.group(1)))
    return out


def plain(kana: str) -> str:
    # long vowels come as ー, ウ or オ (トウ and トオ); compare with all three folded to オ
    return re.sub(r"[ '_/、]", "", kana).replace("ー", "オ").replace("ウ", "オ")


def check(written: str, kana: str) -> list[str]:
    bad, p = [], plain(kana)
    for w, want in RULES:
        n = written.count(w)
        if n and p.count(plain(want)) < n:
            bad.append(f"{w} -> {want}")
    raw = re.sub(r"[ '_]", "", kana)
    bad += [f"wrong {w}" for w in WRONG if w in raw]
    return bad


RESPELL: dict[str, str] = {
    "日本の": "にほんの", "日本は": "にほんは", "日本で": "にほんで", "日本に": "にほんに", "日本だけ": "にほんだけ", "日本を": "にほんを",
    "雄は": "おすは", "角": "ツノ", "日本のサンタ": "ニホンのサンタ",
    "日本中": "ニホンジュウ",
    "3分の1": "さんぶんのいち",
    "裃": "かみしも",
    "三太九郎": "サンタクロウ",
    "LKH": "エルケーエイチ",
    "NORAD": "ノーラッド",
    "1キロメッシュ": "いちキロメッシュ", "1キロ四方": "いちキロしほう",
    "1つ目": "ひとつめ", "2つ目": "ふたつめ", "3つ目": "みっつめ",
    "1マス": "ひとマス", "1つのマス": "ひとつのマス",
    "6日に1便": "むいかにいちびん",
}


def main(argv: list[str]) -> int:
    op.RESPELL.update(RESPELL)
    op.OUT = OUT / "voice"
    op.OUT.mkdir(parents=True, exist_ok=True)
    rows, t, prev, fails = [], 0.0, None, 0
    report = []
    for chap, text in lines_from_script((HERE.parent / "script.md").read_text()):
        if prev is not None and chap != prev:
            t += CHAPTER_GAP
        wav, kana, phrases = op.synth(text)
        d = op.seconds(wav)
        bad = check(text, kana)
        fails += bool(bad)
        rows.append({"chapter": chap, "text": text, "spoken": op.spoken(text), "kana": kana, "start": round(t, 2),
                     "dur": round(d, 2), "wav": str(wav.relative_to(HERE)), "phrases": phrases})
        report.append(f"{'NG' if bad else 'ok'} {chap} {t:7.1f} {d:5.1f}  {text}\n   {kana}" + (f"\n   {bad}" if bad else ""))
        t += d + GAP
        prev = chap
    per = {}
    for r in rows:
        per.setdefault(r["chapter"], [0.0, 0])
        per[r["chapter"]][0] += r["dur"] + GAP
        per[r["chapter"]][1] += len(r["text"])
    summary = [f"chapter {c}: {v[0]:6.1f} s, {v[1]} chars" for c, v in per.items()]
    summary.append(f"body total {t:.1f} s ({t / 60:.1f} min), {sum(len(r['text']) for r in rows)} chars, {len(rows)} lines, {fails} fail")
    (OUT / "timing.json").write_text(json.dumps({"total": round(t, 2), "lines": rows}, ensure_ascii=False, indent=1))
    (OUT / "kana_all.txt").write_text("\n".join(report + [""] + summary) + "\n")
    print("\n".join([r for r in report if r.startswith("NG")] + summary))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
