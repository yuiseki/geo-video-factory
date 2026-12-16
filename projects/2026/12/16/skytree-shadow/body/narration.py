"""The body's narration of the Skytree shadow video, taken from ../script.md: every line under a chapter's 語り: heading is sent to VOICEVOX,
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
    ("冬至", "トオジ"), ("夏至", "ゲシ"), ("春分", "シュンブン"), ("正午", "ショオゴ"), ("634メートル", "ロッピャクサンジュウヨンメエトル"),
    ("毛呂山町", "モロヤママチ"), ("志木", "シキ"), ("板橋本町", "イタバシホンチョオ"), ("西ケ原", "ニシガハラ"), ("田端", "タバタ"),
    ("台東区", "タイトオク"), ("荒川区", "アラカワク"), ("北区", "キタク"), ("武蔵", "ムサシ"), ("秩父", "チチブ"),
    ("葛飾区", "カツシカク"), ("松戸市", "マツドシ"), ("市川市", "イチカワシ"), ("北国分", "キタコクブン"), ("元山", "モトヤマ"),
    ("柏市", "カシワシ"), ("我孫子市", "アビコシ"), ("利根川", "トネガワ"), ("行方市", "ナメガタシ"), ("江戸川", "エドガワ"),
    ("十条", "ジュウジョオ"), ("矢切", "ヤギリ"), ("本影", "ホンエイ"), ("半影", "ハンエイ"), ("天望デッキ", "テンボオデッキ"),
    ("ゲイン塔", "ゲイントオ"), ("双曲線", "ソオキョクセン"), ("日時計", "ヒドケエ"), ("日影", "ヒカゲ"),
    ("工作物", "コオサクブツ"), ("東武線", "トオブセン"), ("年に一度", "ネンニイチド"), ("1日", "イチニチ"), ("1か所", "イッカショ"),
    ("1キロ", "イチキロ"), ("1つ目", "ヒトツメ"), ("2つ目", "フタツメ"), ("2つ", "フタツ"), ("高評価", "コオヒョオカ"),
    ("1駅", "ヒトエキ"), ("6分の間", "ロップンノアイダ"), ("13分の1", "ジュウサンブンノイチ"), ("6分の1", "ロクブンノイチ"), ("8分の1", "ハチブンノイチ"), ("ときがわ町", "トキガワマチ"), ("毛呂駅", "モロエキ"), ("尾根", "オネ"), ("7.7倍", "ナナテンナナバイ"), ("107倍", "ヒャクナナバイ"),
]
WRONG = ["ニッポン", "トシニ", "ヒカゲノ/ヒ", "イチニチ/ジ", "フンノイチ", "プンノイチ", "ナメガ/タ", "ナメ/ガ", "アビ/コ", "ヤ/ギリ", "ゼロ/ハップン"]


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
    # 2026-12-16, read from every line's kana (add here whatever reads wrong)
    "毛呂山町": "もろやままち",
    "行方市": "なめがた市",                 # なめがたし splits ナ'メガ/タシ, ナメガタシ ナメ/ガ/タ/シ
    "北国分": "きたこくぶん",
    "我孫子市": "アビコシ",                 # in hiragana アビ/コ/シ
    "矢切": "ヤギリ",                       # in hiragana ヤ/ギリ
    "13分の1": "じゅうさんぶんのいち", "6分の1": "ろくぶんのいち", "8分の1": "はちぶんのいち",   # else 分 as minutes
    "本影": "ほんえい", "半影": "はんえい",
    "1日": "いちにち",
    "1か所": "いっかしょ",
    "1駅分": "ひとえきぶん",
    "毛呂駅": "もろえき",                 # else ケロ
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
