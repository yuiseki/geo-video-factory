"""roads-to-the-moon. The body's narration, taken from ../script.md: every line under a chapter's 語り: heading is sent to VOICEVOX,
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
CHAPTER_GAP = 1.5     # quiet between chapters, for the cut and the k/7 card

# (written, expected kana). Kana as VOICEVOX writes them, compared without accent marks, ー read as the vowel.
RULES = [
    ("国道", "コクドオ"), ("都道府県道", "トドオフケンドオ"), ("市町村道", "シチョオソンドオ"), ("高速道路", "コオソクドオロ"),
    ("北海道", "ホッカイドオ"), ("茨城県", "イバラキケン"), ("愛知県", "アイチケン"), ("長野県", "ナガノケン"),
    ("東京都", "トオキョオト"), ("沖縄県", "オキナワケン"), ("鳥取県", "トットリケン"), ("福岡県", "フクオカケン"),
    ("岐阜県", "ギフケン"), ("前編", "ゼンペン"), ("異変", "イヘン"), ("剥がして", "ハガシテ"), ("舗装", "ホソオ"),
    ("砂利", "ジャリ"), ("通学路", "ツウガクロ"), ("田んぼ", "タンボ"), ("登山道", "トザンドオ"), ("林道", "リンドオ"),
    ("歩道", "ホドオ"), ("4トン", "ヨントン"), ("アポロ11号", "アポロジュウイチゴオ"), ("昭和28年", "ショオワニジュウハチネン"),
    ("昭和51年度", "ショオワゴジュウイチネンド"), ("8つ目", "ヤッツメ"), ("24番目", "ニジュウヨンバンメ"),
    ("4番目", "ヨンバンメ"), ("23位", "ニジュウサンイ"), ("1周", "イッシュウ"), ("5周", "ゴシュウ"), ("2周", "ニシュウ"),
    ("3周", "サンシュウ"), ("8分の1周", "ハチブンノイッシュウ"), ("5分の1", "ゴブンノイチ"), ("3分の1", "サンブンノイチ"),
    ("8割", "ハチワリ"), ("7割", "ナナワリ"), ("2度目", "ニドメ"), ("72倍", "ナナジュウニバイ"), ("4倍", "ヨンバイ"),
    ("2倍", "ニバイ"), ("平方キロメートル", "ヘエホオキロメエトル"), ("1か所", "イッカショ"), ("69万か所", "ロクジュウキュウマンカショ"),
    ("1本", "イッポン"), ("家の前", "イエノマエ"), ("細い道", "ホソイミチ"), ("乗用車", "ジョオヨオシャ"), ("高評価", "コオヒョオカ"),
    ("月", "ツキ"),
]
WRONG = ["ニッポン", "フンノ"]           # フンノ: 5分の1 read as minutes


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
    raw = re.sub(r"[ '_、]", "", kana)
    bad += [f"wrong {w}" for w in WRONG if w in raw]
    return bad


RESPELL: dict[str, str] = {
    "日本の": "にほんの", "日本は": "にほんは", "日本で": "にほんで", "日本に": "にほんに",
    # 分の after a number is read フン (minutes) unless spelt out
    "なぜ日本の": "なぜ、にほんの",                       # else ナゼニ/ホンノ
    "なんとかすれ違える": "なんとか、すれちがえる",       # else ナント/カスレタガエル
    "5分の1": "ごぶんのいち", "3分の1": "さんぶんのいち", "8分の1周": "はちぶんのいっしゅう",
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
