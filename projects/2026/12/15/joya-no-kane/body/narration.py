"""本編（全9章）のナレーション合成（VOICEVOX 四国めたん ノーマル・標準速度 1.0）。

../script.md の各章 `語り:` ブロックを読み取り、ローカル起動中の VOICEVOX Engine
(127.0.0.1:50021) で 1 行ずつ合成して `out/voice/<hash>.wav`・`out/timing.json`・
`out/kana_all.txt` を生成する。

Usage:
    python3 projects/2026/12/15/joya-no-kane/body/narration.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
VOICE_DIR = OUT / "voice"

VOICEVOX_URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPEAKER = 2               # 四国めたん（ノーマル）
SPEED = 1.0               # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0  # VOICEVOX 標準の間
SAMPLE_RATE = 48000

GAP = 0.45                # 行間の無音（秒）
CHAPTER_GAP = 1.5         # 章間の目安（秒）

# 漢字・地名・数値の読み揺れ防止（字幕表記 → VOICEVOX 入力表記）
# 注意:
# - ひらがなの「は」は助詞「わ」と誤読されやすいため、数値は漢数字やカタカナを使う
# - ひらがなの「に」で始まる語（にほん等）は直前の語に結合しやすいため、カタカナ「ニホン」を使う
RESPELL: list[tuple[str, str]] = [
    # 固有名詞・歴史用語・難読地名
    ("日本橋本石町", "ニホンバシ、ホンゴクチョウ"),
    ("石町時の鐘", "コクチョウ、トキノカネ"),
    ("鐘撞銭", "カネツキセン"),
    ("宝永8年", "ホウエイ、ハチネン"),
    ("鋳直された", "イナオサレタ"),
    ("口径", "コウケイ"),
    ("逆転層", "ギャクテンソウ"),
    ("鐘楼", "ショウロウ"),
    ("知恩院", "チオンイン"),
    ("大鐘", "オオガネ"),
    ("三条大橋", "サンジョウオオハシ"),
    ("芝や高輪", "シバや、タカナワ"),
    ("寛永13年", "カンエイ、ジュウサンネン"),
    ("親綱", "オヤヅナ"),
    ("子綱", "コヅナ"),
    ("島田裕巳", "シマダ、ヒロミ"),
    ("黎明館", "レイメイカン"),
    ("薩摩藩", "サツマハン"),
    ("廃仏毀釈", "ハイブツキシャク"),
    ("還俗", "ゲンゾク"),
    ("うるま市", "ウルマシ"),
    ("浦添市", "ウラソエシ"),
    ("宜野湾市", "ギノワンシ"),
    ("東雲", "シノノメ"),
    ("美浜区", "ミハマク"),
    ("浦安市", "ウラヤスシ"),
    ("滝沢市", "タキザワシ"),
    ("南大東村", "ミナミダイトウソン"),
    ("小笠原村", "オガサワラムラ"),
    ("十島村", "トシマムラ"),
    ("新得町", "シントクチョウ"),
    ("小金井市", "コガネイシ"),
    ("千手院", "センジュイン"),
    ("牧之原市", "マキノハラシ"),
    ("大澤寺", "ダイタクジ"),
    ("那覇市首里", "ナハシ、シュリ"),
    ("浄土真宗本願寺派", "ジョウドシンシュウ、ホンガンジハ"),
    ("金属類回収令", "キンゾクルイ、カイシュウレイ"),
    ("供出", "キョウシュツ"),
    ("煩悩", "ボンノウ"),
    ("遮音", "シャオン"),
    # 動詞の誤読防止（撞く→どうく 等）
    ("撞かれる", "ツカれる"),
    ("撞いた", "ツイた"),
    ("撞きます", "ツキます"),
    ("撞かない", "ツカない"),
    ("撞く", "ツク"),
    ("撞き", "ツキ"),
    # 日本系（ニッポン化・直前語結合防止）
    ("日本人", "ニホンジン"),
    ("日本全国", "ニホンゼンコク"),
    ("日本の", "ニホンの"),
    ("日本を", "ニホンを"),
    ("日本で", "ニホンで"),
    ("日本に", "ニホンに"),
    # 単位付き数値（か寺・人・メートル・キロ・回・分・時・日付）
    ("1億2614万人", "一億二千六百十四万人"),
    ("1億2600万人", "一億二千六百万人"),
    ("1億2211万人", "一億二千二百十一万人"),
    ("1億521万人", "一億五百二十一万人"),
    ("6390万人", "六千三百九十万人"),
    ("2094万人", "二千九十四万人"),
    ("11万2000人", "十一万二千人"),
    ("8万3000人", "八万三千人"),
    ("7万9000人", "七万九千人"),
    ("7万4000人", "七万四千人"),
    ("4万4000人", "四万四千人"),
    ("6万人", "六万人"),
    ("116万4622区画", "百十六万四千六百二十二クカク"),
    ("7万6484か寺", "七万六千四百八十四かジ"),
    ("6万6285か寺", "六万六千二百八十五かジ"),
    ("2万9882か寺", "二万九千八百八十二かジ"),
    ("6万6千", "六万六千"),
    ("1万1448回", "一万千四百四十八回"),
    ("2964人", "二千九百六十四人"),
    ("1066の寺", "千六十六の寺"),
    ("478か寺", "四百七十八かジ"),
    ("106か寺", "百六かジ"),
    ("87か寺", "八十七かジ"),
    ("718か所", "七百十八か所"),
    ("410の町", "四百十の町"),
    ("27.4か寺", "ニジュウナナテンヨンかジ"),
    ("20.3か寺", "ニジュッテンサンかジ"),
    ("18.0か寺", "ジュウハッテンゼロかジ"),
    ("12.1か寺", "ジュウニテンイチかジ"),
    ("4.2か寺", "ヨンテンニかジ"),
    ("1754メートル", "千七百五十四メートル"),
    ("1256メートル", "千二百五十六メートル"),
    ("1038メートル", "千三十八メートル"),
    ("494メートル", "四百九十四メートル"),
    ("306キロ", "三百六キロ"),
    ("223キロ", "二百二十三キロ"),
    ("120キロ", "百二十キロ"),
    ("31キロ", "三十一キロ"),
    ("108回", "ヒャクハチカイ"),
    ("4文", "よんもん"),
    ("1.7メートル", "イッテンナナメートル"),
    ("3.3メートル", "サンテンサンメートル"),
    ("2.8メートル", "ニテンハチメートル"),
    ("6.2キロ", "ロクテンニキロ"),
    ("1.4キロ", "イッテンヨンキロ"),
    ("2.4キロ", "ニテンヨンキロ"),
    ("1.1キロ", "イッテンイチキロ"),
    ("令和6年度", "レイワ、ロクネンド"),
    ("明治2年", "メイジ、ニネン"),
    ("8月30日", "はちがつさんじゅうにち"),
    ("9月1日", "くがつついたち"),
    ("夜10時から朝6時", "よるじゅうじから、あさろくじ"),
    ("6分か7分", "ろっぷんか、ななふん"),
    ("1人", "ひとり"),
    ("16人", "じゅうろくにん"),
    ("17人", "じゅうななにん"),
    ("4分の1", "ヨンブンノイチ"),
    ("1つ目", "ひとつめ"),
    ("2つ目", "ふたつめ"),
    ("1つの点", "ひとつの点"),
    ("1つもない", "ひとつもない"),
    ("1つ1つ", "ひとつひとつ"),
    ("1つだけ", "ひとつだけ"),
    ("1つの数字", "ひとつの数字"),
    ("2つあります", "ふたつあります"),
    ("4つを", "よっつを"),
    ("4倍以上", "よんばいいじょう"),
    ("2倍", "にばい"),
    ("9割", "きゅうわり"),
    ("3割台から8割台", "さんわりだいから、はちわりだい"),
]

# 検品ルール: (原文キーワード, 期待するカナ部分一致)
RULES: list[tuple[str, str]] = [
    ("日本橋本石町", "ニホンバシ"),
    ("石町時の鐘", "コクチョオ"),
    ("鐘撞銭", "カネツキセン"),
    ("知恩院", "チオンイン"),
    ("三条大橋", "サンジョオオオハシ"),
    ("島田裕巳", "シマダ"),
    ("黎明館", "レイメイカン"),
    ("廃仏毀釈", "ハイブツキシャク"),
    ("還俗", "ゲンゾク"),
    ("浦添市", "ウラソエシ"),
    ("宜野湾市", "ギノワンシ"),
    ("東雲", "シノノメ"),
    ("十島村", "トシマムラ"),
    ("新得町", "シントクチョオ"),
    ("千手院", "センジュイン"),
    ("大澤寺", "ダイタクジ"),
    ("那覇市首里", "ナハシ"),
    ("金属類回収令", "キンゾクルイ"),
    ("4分の1", "ヨンブンノイチ"),
    ("日本人", "ニホンジン"),
    ("高評価", "コオヒョオカ"),
]

WRONG: list[str] = [
    "ニッポン",
    "イシマチ",
    "ドウク",
    "ドウカ",
    "ドウキ",
    "ドウイ",
    "オオサワデラ",
    "トオキョオワ",
    "トウウン",
]


def lines_from_script(md: str) -> list[tuple[str, str]]:
    """script.md から (章番号, セリフ) を順に抽出する。"""
    out: list[tuple[str, str]] = []
    chap, inside = None, False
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


def spoken(text: str) -> str:
    out = text
    for k, v in RESPELL:
        out = out.replace(k, v)
    return out


def plain(kana: str) -> str:
    return re.sub(r"[ '_/、]", "", kana).replace("ー", "オ").replace("ウ", "オ")


def check(written: str, kana: str) -> list[str]:
    bad: list[str] = []
    p = plain(kana)
    for w, want in RULES:
        n = written.count(w)
        if n and p.count(plain(want)) < n:
            bad.append(f"{w} -> {want}")
    raw = re.sub(r"[ '_、]", "", kana)
    raw_noslash = raw.replace("/", "")
    for w in WRONG:
        if ("/" in w and w in raw) or ("/" not in w and w in raw_noslash):
            bad.append(f"wrong {w}")
    return bad


def extract_phrases(query: dict) -> list[list]:
    """accent_phrases から [kana_str, start_sec] のリストを算出する。"""
    scale = max(float(query.get("speedScale", 1.0)), 1e-4)
    pause_scale = max(float(query.get("pauseLengthScale", 1.0)), 1e-4)
    t = float(query.get("prePhonemeLength", 0.1)) / scale
    phrases = []
    for ap in query.get("accent_phrases", []):
        moras = ap.get("moras", [])
        k = "".join(m.get("text", "") for m in moras)
        phrases.append([k, round(t, 3)])
        for m in moras:
            c = m.get("consonant_length") or 0.0
            v = m.get("vowel_length") or 0.0
            t += (c + v) / scale
        pm = ap.get("pause_mora")
        if pm:
            c = pm.get("consonant_length") or 0.0
            v = pm.get("vowel_length") or 0.0
            t += (c + v) * pause_scale / scale
    return phrases


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def synth(text: str) -> tuple[Path, str, list[list]]:
    sp = spoken(text)
    key = hashlib.sha1(f"{SPEAKER}:{SPEED}:{PAUSE_LENGTH_SCALE}:{SAMPLE_RATE}:{sp}".encode("utf-8")).hexdigest()[:16]
    wav_path = VOICE_DIR / f"{key}.wav"
    meta_path = VOICE_DIR / f"{key}.json"
    if wav_path.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return wav_path, meta["kana"], meta["phrases"]

    q_url = f"{VOICEVOX_URL}/audio_query?" + urllib.parse.urlencode({"text": sp, "speaker": SPEAKER})
    req = urllib.request.Request(q_url, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        query = json.loads(r.read().decode("utf-8"))
    query["speedScale"] = SPEED
    query["pauseLengthScale"] = PAUSE_LENGTH_SCALE
    query["outputSamplingRate"] = SAMPLE_RATE

    kana = query.get("kana") or "".join(
        m.get("text", "")
        for ap in query.get("accent_phrases", [])
        for m in ap.get("moras", [])
    )
    phrases = extract_phrases(query)

    s_url = f"{VOICEVOX_URL}/synthesis?" + urllib.parse.urlencode({"speaker": SPEAKER})
    s_req = urllib.request.Request(
        s_url,
        data=json.dumps(query).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(s_req, timeout=60) as r:
        wav_path.write_bytes(r.read())
    meta_path.write_text(json.dumps({"kana": kana, "phrases": phrases, "spoken": sp}, ensure_ascii=False), encoding="utf-8")
    return wav_path, kana, phrases


def main() -> int:
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    script_text = (HERE.parent / "script.md").read_text(encoding="utf-8")
    items = lines_from_script(script_text)
    if not items:
        print("ERROR: no lines parsed from script.md", file=sys.stderr)
        return 1

    rows, t, prev, fails = [], 0.0, None, 0
    report: list[str] = []
    for chap, text in items:
        if prev is not None and chap != prev:
            t += CHAPTER_GAP
        wav, kana, phrases = synth(text)
        d = wav_seconds(wav)
        bad = check(text, kana)
        fails += bool(bad)
        rows.append({
            "chapter": chap,
            "text": text,
            "spoken": spoken(text),
            "kana": kana,
            "start": round(t, 2),
            "dur": round(d, 2),
            "wav": str(wav.relative_to(HERE)),
            "phrases": phrases,
        })
        report.append(
            f"{'NG' if bad else 'ok'} {chap:>2} {t:7.1f} {d:5.1f}  {text}\n   {kana}"
            + (f"\n   FAIL: {bad}" if bad else "")
        )
        t += d + GAP
        prev = chap

    per: dict[str, list] = {}
    for r in rows:
        per.setdefault(r["chapter"], [0.0, 0, 0])
        per[r["chapter"]][0] += r["dur"] + GAP
        per[r["chapter"]][1] += len(r["text"])
        per[r["chapter"]][2] += 1
    summary = [f"chapter {int(c):02d}: {v[0]:6.1f} s, {v[1]:4d} chars, {v[2]:2d} lines" for c, v in per.items()]
    summary.append(
        f"body total {t:.1f} s ({t / 60:.2f} min), {sum(len(r['text']) for r in rows)} chars, {len(rows)} lines, {fails} fail"
    )
    (OUT / "timing.json").write_text(
        json.dumps({"total": round(t, 2), "speaker": SPEAKER, "speed": SPEED, "lines": rows}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    (OUT / "kana_all.txt").write_text("\n".join(report + [""] + summary) + "\n", encoding="utf-8")
    print("\n".join([r for r in report if r.startswith("NG")] + summary))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
