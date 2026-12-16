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
CHAPTER_GAP = 1.5     # quiet between chapters, for the cut

# (written, expected kana). Kana as VOICEVOX writes them, compared without accent marks, ー read as the vowel.
RULES = [
    ("東京23区", "ニジュウサンク"), ("23区", "ニジュウサンク"), ("皇居", "コオキョ"), ("千代田区", "チヨダク"), ("豊島区", "トシマク"),
    ("中野区", "ナカノク"), ("武蔵野市", "ムサシノシ"), ("所沢", "トコロザワ"), ("柏", "カシワ"), ("関内", "カンナイ"),
    ("幕張", "マクハリ"), ("八王子", "ハチオオジ"), ("立川", "タチカワ"), ("春日部", "カスカベ"), ("相模原", "サガミハラ"),
    ("入間", "イルマ"), ("町田市", "マチダシ"), ("世田谷区", "セタガヤク"), ("富山県", "トヤマケン"), ("埼玉県", "サイタマケン"),
    ("九龍城砦", "クウロンジョオサイ"), ("町人地", "チョオニンチ"), ("武家地", "ブケチ"), ("長屋", "ナガヤ"), ("江戸", "エド"),
    ("延べ床面積", "ノベユカメンセキ"), ("918棟", "キュウヒャクジュウハットオ"), ("環状七号線", "カンジョオナナゴオセン"),
    ("麻布台ヒルズ森JPタワー", "アザブダイヒルズモリジェエピイタワア"), ("市街化区域", "シガイカクイキ"), ("1人", "ヒトリ"),
    ("1戸", "イッコ"), ("2階建て", "ニカイダテ"), ("4分の3", "ヨンブンノサン"), ("1通り目", "ヒトトオリメ"), ("2通り目", "フタトオリメ"),
    ("日本人", "ニホンジン"), ("日本一", "ニホンイチ"), ("琵琶湖", "ビワコ"), ("上限", "ジョオゲン"), ("床", "ユカ"),
    ("高評価", "コオヒョオカ"), ("1本も", "イッポンモ"), ("1つ", "ヒトツ"),
    ("縁", "フチ"), ("少し外", "スコシソト"), ("立てば", "タテバ"), ("2.2人", "ニテンニニン"),
]
WRONG = ["ニッポン", "ムネ", "ハク", "トヨシマ", "キュウリュウ", "ニジュ/ウサン", "キョオニ/ジュウ"]   # the last two: 23区 split in two   # ムネ: 棟 after a number; ハク: 柏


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
    "918棟": "きゅうひゃくじゅうはっとう",
    "延べ床面積": "のべゆかめんせき",
    "柏": "かしわ",
    "九龍城砦": "クーロンじょうさい",
    "麻布台ヒルズ森JPタワー": "あざぶだいヒルズもりジェーピータワー",
    "町人地": "ちょうにんち", "武家地": "ぶけち",
    "豊島区": "としまく",
    "入間": "いるま",
    "日本人": "にほんじん", "日本一": "にほんいち", "日本の": "にほんの",
    "1人": "ひとり", "1戸": "いっこ",
    "1通り目": "ひととおりめ", "2通り目": "ふたとおりめ", "3通り目": "さんとおりめ", "4通り目": "よんとおりめ", "4通り": "よんとおり",
    "0.4から0.9": "れいてんよんから、れいてんきゅう",
    "床": "ゆか",
    # 2026-12-16, read from every line's kana: 23区 in hiragana splits as ニ'ジュ/ウサン'ク, and 東京にじゅうさんく as
    # トオキョオニ/ジュウサンク (東京に十三区); in katakana it stays one word
    "東京23区": "東京ニジュウサンク", "23区": "ニジュウサンク",
    "縁": "ふち",                      # else エン (円の縁は: エンノエンワ)
    "4分の3": "よんぶんのさん",        # else ヨンプン (minutes)
    "少し外": "すこしそと",            # else ショオシガイ
    "立てば": "たてば",                # else ダテバ
    "でおよそ2.2人": "でおよそ、ニテンニニン",   # else ニイテン フタリ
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
