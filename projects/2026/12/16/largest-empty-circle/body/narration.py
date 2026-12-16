"""largest-empty-circle. The body's narration, taken from ../script.md: every line under a chapter's 語り: heading is sent to VOICEVOX,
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
    ("北海道", "ホッカイドオ"), ("日高山脈", "ヒダカサンミャク"), ("新ひだか町", "シンヒダカチョオ"), ("幌尻岳", "ポロシリダケ"),
    ("襟裳", "エリモ"), ("十勝", "トカチ"), ("浦河町", "ウラカワチョオ"), ("北見市", "キタミシ"), ("大雪山", "タイセツザン"),
    ("イトムカ", "イトムカ"), ("天塩山地", "テシオサンチ"), ("遠別町", "エンベツチョオ"), ("羽幌炭砿", "ハボロタンコオ"),
    ("夕張", "ユウバリ"), ("シューパロ", "シュウパロ"), ("大夕張", "オオユウバリ"), ("鹿島地区", "カシマチク"),
    ("苫前町", "トママエチョオ"), ("三毛別", "サンケベツ"), ("羆", "ヒグマ"), ("開拓地", "カイタクチ"),
    ("朝日山地", "アサヒサンチ"), ("三面", "ミオモテ"), ("奥三面", "オクミオモテ"), ("縄文", "ジョオモン"),
    ("白神山地", "シラカミサンチ"), ("屋久島", "ヤクシマ"), ("津軽", "ツガル"), ("砂子瀬", "スナコセ"), ("川原平", "カワラタイ"),
    ("南アルプス", "ミナミアルプス"), ("徳山", "トクヤマ"), ("藤橋村", "フジハシムラ"), ("那賀町", "ナカチョオ"),
    ("西都市", "サイトシ"), ("奥多摩町", "オクタママチ"), ("丹沢", "タンザワ"), ("秩父", "チチブ"), ("鴨川市", "カモガワシ"),
    ("香川県", "カガワケン"), ("大阪府", "オオサカフ"), ("演習林", "エンシュウリン"), ("渡良瀬", "ワタラセ"), ("遊水地", "ユウスイチ"),
    ("足尾", "アシオ"), ("廃村", "ハイソン"), ("平地", "ヘイチ"), ("行そのもの", "ギョオソノモノ"), ("鉱毒", "コオドク"), ("谷中村", "ヤナカムラ"), ("羽田", "ハネダ"), ("夢洲", "ユメシマ"),
    ("矢臼別", "ヤウスベツ"), ("演習場", "エンシュウジョオ"), ("大潟村", "オオガタムラ"), ("八郎潟", "ハチロオガタ"),
    ("干拓", "カンタク"), ("海抜", "カイバツ"), ("総合中心地", "ソオゴオチュウシンチ"), ("大潟富士", "オオガタフジ"),
    ("沖ノ鳥島", "オキノトリシマ"), ("北小島", "キタコジマ"), ("東小島", "ヒガシコジマ"), ("硫黄島", "イオオトオ"),
    ("島民", "トオミン"), ("疎開", "ソカイ"), ("常駐", "ジョオチュウ"), ("孀婦岩", "ソオフガン"), ("伊豆諸島", "イズショトオ"),
    ("双葉町", "フタバマチ"), ("静内中札内線", "シズナイナカサツナイセン"), ("北海道道111号", "ホッカイドオドオヒャクジュウイチゴオ"),
    ("北方領土", "ホッポオリョオド"), ("千葉港", "チバコオ"), ("国勢調査", "コクセエチョオサ"), ("異変", "イヘン"),
    ("1キロ四方", "イチキロシホオ"), ("250メートル四方", "ニヒャクゴジュウメエトルシホオ"), ("1人", "ヒトリ"), ("1軒", "イッケン"),
    ("1本", "イッポン"), ("1頭", "イットオ"), ("1か所", "イッカショ"), ("12", "ジュウニ"),
    ("3分の2", "サンブンノニ"), ("3分の1", "サンブンノイチ"), ("1000分の1", "センブンノイチ"), ("8割", "ハチワリ"),
    ("5割", "ゴワリ"), ("2割", "ニワリ"), ("42戸", "ヨンジュウニコ"), ("179世帯", "ヒャクナナジュウキュウセタイ"),
    ("466世帯", "ヨンヒャクロクジュウロクセタイ"), ("2つ", "フタツ"), ("3つ", "ミッツ"), ("4つ", "ヨッツ"),
    ("高評価", "コオヒョオカ"), ("日本一", "ニホンイチ"), ("我が国", "ワガクニ"),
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
    "日本の": "にほんの", "日本は": "にほんは", "日本で": "にほんで", "日本に": "にほんに", "日本を": "にほんを", "日本地図": "にほんちず",
    "日本一": "にほんいち",
    "新ひだか町": "しんひだかちょう", "浦河町": "うらかわちょう", "遠別町": "えんべつちょう", "苫前町": "とままえちょう",
    "那賀町": "なかちょう", "奥三面": "おくみおもて", "三面": "みおもて", "三毛別": "さんけべつ", "大夕張": "おおゆうばり",
    "シューパロ湖": "シューパロこ", "白神": "しらかみ", "夢洲": "ゆめしま", "北小島": "きたこじま", "東小島": "ひがしこじま",
    "廃村": "はいそん", "平地": "へいち", "行そのもの": "ぎょうそのもの", "住む人がいなく": "すむひとがいなく",
    "いま人が": "いまひとが",
    "3分の1": "さんぶんのいち", "3分の2": "さんぶんのに", "1000分の1": "せんぶんのいち",
    "1キロ四方": "いちキロしほう", "250メートル四方": "にひゃくごじゅうメートルしほう",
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
