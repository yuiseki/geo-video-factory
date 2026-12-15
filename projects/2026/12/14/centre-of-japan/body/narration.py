"""The body's narration, taken from ../script.md: every line under a chapter's 語り: heading is sent to VOICEVOX,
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
    ("関市", "セキシ"), ("飯田市", "イイダシ"), ("佐久市", "サクシ"), ("根羽村", "ネバムラ"), ("北杜市", "ホクトシ"),
    ("中津川", "ナカツガワ"), ("南木曽町", "ナギソマチ"), ("妻籠", "ツマゴ"), ("武儀", "ムギ"), ("糸魚川", "イトイガワ"),
    ("択捉島", "エトロフトオ"), ("南鳥島", "ミナミトリシマ"), ("沖ノ鳥島", "オキノトリシマ"), ("与那国島", "ヨナグニジマ"),
    ("宗谷岬", "ソオヤミサキ"), ("禄剛崎", "ロッコオザキ"), ("富山湾", "トヤマワン"), ("関ケ原", "セキガハラ"),
    ("米原市", "マイバラシ"), ("若狭湾", "ワカサワン"), ("品川区", "シナガワク"), ("新宿区", "シンジュクク"),
    ("西脇市", "ニシワキシ"), ("軽井沢", "カルイザワ"), ("角餅", "カクモチ"), ("丸餅", "マルモチ"), ("木曽路", "キソジ"),
    ("中山道", "ナカセンドオ"), ("日本人", "ニホンジン"), ("1人", "ヒトリ"), ("9人", "キュウニン"), ("3か所", "サンカショ"),
    ("1か所", "イッカショ"), ("1本", "イッポン"), ("2本", "ニホン"), ("2つ", "フタツ"), ("7つ", "ナナツ"), ("3つ", "ミッツ"),
    ("4つ", "ヨッツ"), ("1つ", "ヒトツ"), ("1位", "イチイ"), ("国勢調査", "コクセエチョウサ"), ("重心", "ジュウシン"),
    ("周波数", "シュウハスウ"), ("架線", "カセン"), ("審議会", "シンギカイ"), ("答申", "トオシン"), ("10分の1", "ジュウブンノイチ"),
    ("4分の1", "ヨンブンノイチ"), ("4分の3", "ヨンブンノサン"), ("10分の9", "ジュウブンノキュウ"), ("ヘルツ", "ヘルツ"),
    ("お正月", "オショオガツ"), ("妻籠宿", "ツマゴジュク"), ("右上", "ミギウエ"), ("札", "フダ"), ("高評価", "コオヒョオカ"),
]
WRONG = ["ニッポン", "ツマゴヤド", "ミギジョオ", "ナナツノ/ナ", "ジュップン", "ヨンプン"]   # ジュップン: 分数を時間の分と読む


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
    return re.sub(r"[ '_/、]", "", kana).replace("ー", "ウ")


def check(written: str, kana: str) -> list[str]:
    bad, p = [], plain(kana)
    for w, want in RULES:
        n = written.count(w)
        if n and p.count(want.replace("ー", "ウ")) < n:
            bad.append(f"{w} -> {want}")
    raw = re.sub(r"[ '_、]", "", kana)
    bad += [f"wrong {w}" for w in WRONG if w in raw]
    return bad


RESPELL: dict[str, str] = {
    # 分数は「ジュップンノイチ」(10 分) と読まれる
    "右上の札": "みぎうえのふだ",        # else ミギジョオノ サツ
    "妻籠宿": "つまごじゅく",            # else ツマゴヤド
    # the channel reads 日本 as ニホン, as the opening does (日本人, 日本の); VOICEVOX says ニッポン before these
    "日本列島": "にほんれっとう", "日本中": "にほんじゅう", "日本地図": "にほんちず", "日本を": "にほんを", "日本に": "にほんに",
    "10分の1": "じゅうぶんのいち", "4分の1": "よんぶんのいち", "4分の3": "よんぶんのさん", "10分の9": "じゅうぶんのきゅう",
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
        wav, kana, _ = op.synth(text)
        d = op.seconds(wav)
        bad = check(text, kana)
        fails += bool(bad)
        rows.append({"chapter": chap, "text": text, "spoken": op.spoken(text), "kana": kana, "start": round(t, 2),
                     "dur": round(d, 2), "wav": str(wav.relative_to(HERE))})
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
