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
    ("凌雲閣", "リョオウンカク"), ("霞が関", "カスミガセキ"), ("世田谷区", "セタガヤク"), ("千代田区", "チヨダク"),
    ("足立区", "アダチク"), ("練馬区", "ネリマク"), ("大田区", "オオタク"), ("中央区", "チュウオオク"), ("港区", "ミナトク"),
    ("浅草", "アサクサ"), ("丸の内", "マルノウチ"), ("日本興業銀行", "ニホンコオギョオギンコオ"), ("武藤清", "ムトオキヨシ"),
    ("鹿島建設", "カジマケンセツ"), ("大林組", "オオバヤシグミ"), ("皇居", "コオキョ"), ("銀座", "ギンザ"),
    ("柔剛論争", "ジュウゴオロンソオ"), ("剛構造", "ゴオコオゾオ"), ("柔構造", "ジュウコオゾオ"), ("火の見やぐら", "ヒノミヤグラ"),
    ("100尺", "ヒャクシャク"), ("187万件", "ヒャクハチジュウナナマンケン"), ("580棟", "ゴヒャクハチジュットオ"),
    ("148万棟", "ヒャクヨンジュウハチマントオ"), ("62万棟", "ロクジュウニマントオ"), ("292棟", "ニヒャクキュウジュウニトオ"),
    ("東京23区", "ニジュウサンク"), ("23区", "ニジュウサンク"), ("12階建て", "ジュウニカイダテ"), ("36階建て", "サンジュウロッカイダテ"),
    ("2階建て", "ニカイダテ"), ("1階", "イッカイ"), ("8階", "ハッカイ"), ("4倍", "ヨンバイ"), ("17分の1", "ジュウナナブンノイチ"),
    ("7分の1", "ナナブンノイチ"), ("5分の1", "ゴブンノイチ"), ("3分の1", "サンブンノイチ"), ("1日", "イチニチ"), ("16回", "ジュウロッカイ"),
    ("90分", "キュウジュップン"), ("22個", "ニジュウニコ"), ("国際宇宙ステーション", "コクサイウチュウステエション"),
    ("静止衛星", "セエシエエセエ"), ("宇宙エレベーター", "ウチュウエレベエタア"), ("南大西洋", "ミナミタイセエヨオ"),
    ("低層住居専用地域", "テエソオジュウキョセンヨオチイキ"), ("摩天楼", "マテンロオ"), ("防災白書", "ボオサイハクショ"),
    ("1棟", "イットオ"), ("建物の数", "タテモノノカズ"), ("道路", "ドオロ"), ("後編", "コオヘン"), ("挑みます", "イドミマ"), ("高評価", "コオヒョオカ"), ("少し上", "スコシウエ"), ("いちばん上", "イチバンウエ"), ("上の階", "ウエノカイ"),
]
WRONG = ["ニッポン", "ムネ", "ツヨシ", "スウソ", "スウデ"]   # ムネ: 棟 after a number read as the ridge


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
    "CTBUH": "シーティービーユーエイチ",
    "GPS": "ジーピーエス",
    "100尺": "ひゃくしゃく",
    "火の見やぐら": "ひのみやぐら",
    "1万2,742キロメートル": "いちまんにせんななひゃくよんじゅうにキロメートル",
    "1万7,137キロメートル": "いちまんななせんひゃくさんじゅうななキロメートル",
    "2万200キロメートル": "にまんにひゃくキロメートル",
    "17分の1": "じゅうななぶんのいち", "7分の1": "ななぶんのいち", "5分の1": "ごぶんのいち", "3分の1": "さんぶんのいち",
    "日本興業銀行": "にほんこうぎょうぎんこう",
    "日本の": "にほんの", "日本で": "にほんで",
    "森JPタワー": "もりジェーピータワー",
    "サンシャイン60": "サンシャインシックスティ",
    # 棟 after a number is read ムネ (the ridge) unless spelt out
    "4万3千棟": "よんまんさんぜんとう", "580棟": "ごひゃくはちじゅっとう", "148万棟": "ひゃくよんじゅうはちまんとう", "187万件": "ヒャクハチジュウナナマンケン",
    "62万棟": "ろくじゅうにまんとう", "292棟": "にひゃくきゅうじゅうにとう", "最後の1棟": "さいごのいっとう",
    "8,000棟": "はっせんとう", "49万棟": "よんじゅうきゅうまんとう", "27万棟": "にじゅうななまんとう", "10万棟": "じゅうまんとう", "19万5千棟": "じゅうきゅうまんごせんとう", "1万2千棟": "いちまんにせんとう",
    "凌雲閣": "りょううんかく", "剛構造": "ごうこうぞう", "柔構造": "じゅうこうぞう", "柔剛論争": "じゅうごうろんそう",
    "鹿島建設": "かじまけんせつ",
    "数そのもの": "カズそのもの",  # else スウ
    "少し上には": "すこしうえには", "いちばん上の": "いちばんうえの", "凌雲閣は上の階": "りょううんかくわ、うえのかい",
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
