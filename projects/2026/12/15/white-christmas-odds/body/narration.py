"""本編（全10章）のナレーション合成（VOICEVOX 四国めたん ノーマル・標準速度 1.0）。

../script.md の各章 `語り:` ブロックを読み取り、ローカル起動中の VOICEVOX Engine
(127.0.0.1:50021) で 1 行ずつ合成して `out/voice/<hash>.wav`・`out/timing.json`・
`out/kana_all.txt` を生成する。

Usage:
    python3 body/narration.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
VOICE_DIR = OUT / "voice"

VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER = 2              # 四国めたん（ノーマル）
SPEED = 1.0              # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0 # VOICEVOX 標準の間
SAMPLE_RATE = 48000

GAP = 0.45               # 行間の無音（秒）
CHAPTER_GAP = 1.5        # 章間の目安（秒）

# 漢字・地名・数値の読み揺れ防止（字幕表記 → VOICEVOX 入力表記）
# 注意:
# - ひらがなの「は」は助詞「わ」と誤読されやすいため、数値は漢数字やカタカナを使う
# - ひらがなの「に」で始まる語（にほん等）は直前の語に結合しやすいため、漢字またはカタカナ「ニホン」を使う
RESPELL: list[tuple[str, str]] = [
    ("JPCZ", "ジェーピーシーゼット"),
    ("日本海寒帯気団収束帯", "ニホンカイ、カンタイキダン、シュウソクタイ"),
    ("脊梁山脈", "せきりょうさんみゃく"),
    ("南岸低気圧", "なんがんていきあつ"),
    ("倶知安", "クッチャン"),
    ("留萌", "ルモイ"),
    ("苫小牧", "トマコマイ"),
    ("浦河", "ウラカワ"),
    ("釧路", "クシロ"),
    ("帯広", "オビヒロ"),
    ("埼玉は熊谷", "埼玉は、クマガヤ"),
    ("熊谷", "クマガヤ"),
    ("彦根", "ヒコネ"),
    ("大船渡", "オオフナト"),
    ("石巻", "イシノマキ"),
    ("小名浜", "オナハマ"),
    ("会津若松", "アイヅワカマツ"),
    ("上越", "ジョウエツ"),
    ("聖夜", "セイヤ"),
    ("雪片", "セッペン"),
    ("目視観測", "モクシカンソク"),
    ("年最深積雪", "ネンサイシンセキセツ"),
    ("疑問符", "ギモンフ"),
    # 動詞の誤読防止（降りました→おりました、降りやすい→おりやすい、通っても→かよっても）
    ("雪が降りました", "雪がふりました"),
    ("雪が降りやすい", "雪がふりやすい"),
    ("通っても", "とおっても"),
    # 日本系（ニッポン化・直前語結合防止）
    ("日本を", "ニホンを"),
    ("日本人", "ニホンジン"),
    ("日本列島", "ニホンレットウ"),
    ("日本海上", "ニホンカイジョウ"),
    ("日本海側", "ニホンカイガワ"),
    ("日本海", "ニホンカイ"),
    ("日本の", "ニホンの"),
    ("日本全国", "ニホンゼンコク"),
    ("日本独特", "ニホンドクトク"),
    # 定義記号（Cがスィイにならないように）
    ("定義A", "テイギエー"),
    ("定義B", "テイギビー"),
    ("定義C", "テイギシー"),
    # 日付・数値（読み揺れと語結合防止）
    ("12月24日と25日", "十二月二十四日と二十五日"),
    ("12月25日", "十二月二十五日"),
    ("12月24日", "十二月二十四日"),
    ("24日か25日", "二十四日か二十五日"),
    ("24日と25日", "二十四日と二十五日"),
    ("24日の夜", "二十四日の夜"),
    ("翌26日", "よく二十六日"),
    ("25日", "二十五日"),
    ("12月下旬", "十二月下旬"),
    ("12月中", "十二月中"),
    ("12月", "十二月"),
    ("平年値", "ヘイネンチ"),
    ("1月は2.8日", "一月は、ニテンハチニチ"),
    ("2月は3.5日", "二月は、サンテンゴニチ"),
    ("朝9時", "あさくじ"),
    ("大正7年", "たいしょうななねん"),
    ("1960年代", "千九百六十年代"),
    ("70年代", "七十年代"),
    ("80年代", "八十年代"),
    ("90年代", "九十年代"),
    ("2000年代", "二千年代"),
    ("2010年代", "二千十年代"),
    ("1億2614万人", "一億二千六百十四万人"),
    ("7788万人", "七千七百八十八万人"),
    ("1683万人", "千六百八十三万人"),
    ("1550万人", "千五百五十万人"),
    ("937万人", "九百三十七万人"),
    ("226万人", "二百二十六万人"),
    ("170万人", "百七十万人"),
    ("159万人", "百五十九万人"),
    ("158地点", "百五十八地点"),
    ("153地点", "百五十三地点"),
    ("153か所", "百五十三か所"),
    ("136年間", "百三十六年間"),
    ("115年間", "百十五年間"),
    ("115年", "百十五年"),
    ("65年間", "六十五年間"),
    ("30年間", "三十年間"),
    ("30年", "三十年"),
    ("24時間", "二十四時間"),
    ("12日", "十二日"),
    ("1日で", "いちにちで"),
    ("1日でも", "いちにちでも"),
    ("1年も", "いちねんも"),
    ("1回", "いっかい"),
    ("4回", "よんかい"),
    ("15回", "じゅうごかい"),
    ("29回", "二十九回"),
    ("1度も", "いちども"),
    ("1度から2度", "一度から、二度"),
    ("0度付近", "ゼロ度付近"),
    ("1つ目", "ひとつめ"),
    ("2つ目", "ふたつめ"),
    ("3つ目", "みっつめ"),
    ("1つ変える", "ひとつかえる"),
    ("1つでも", "ひとつでも"),
    ("3つから21へ", "みっつから、二十一へ"),
    ("3分の1", "さんぶんのいち"),
    ("1センチ", "いっセンチ"),
    ("1000キロ", "せんキロ"),
    ("1キロメッシュ", "いちキロメッシュ"),
    ("標高2000メートル", "標高、二千メートル"),
    ("3000メートル", "さんぜんメートル"),
    ("47の県庁所在地", "四十七の県庁所在地"),
    ("47都市掛ける10年", "四十七都市かける十年"),
    ("470件", "四百七十件"),
    ("1件の差", "いっけんのさ"),
    ("1位タイ", "いちいタイ"),
    ("24都市", "二十四都市"),
    ("21都市", "二十一都市"),
    ("10都市", "十都市"),
    ("8都市", "八都市"),
    ("5都市", "五都市"),
    ("4都市", "四都市"),
    ("3都市", "三都市"),
    ("6割", "ろくわり"),
    ("0.6日", "れいてんろくにち"),
    ("1.8日", "いってんはちにち"),
    ("6.1日", "ろくてんいちにち"),
    ("2.1倍から2.7倍", "二点一倍から、二点七倍"),
    ("0.2ポイント", "れいてんにポイント"),
    ("10倍", "じゅうばい"),
    ("7倍", "ななばい"),
    ("5倍", "ごばい"),
    ("何パーセント", "なんパーセント"),
]

# 検品ルール: (原文キーワード, 期待するカナ部分一致)
RULES: list[tuple[str, str]] = [
    ("倶知安", "クッチャン"),
    ("留萌", "ルモイ"),
    ("苫小牧", "トマコマイ"),
    ("浦河", "ウラカワ"),
    ("釧路", "クシロ"),
    ("帯広", "オビヒロ"),
    ("大船渡", "オオフナト"),
    ("石巻", "イシノマキ"),
    ("小名浜", "オナハマ"),
    ("会津若松", "アイズワカマツ"),
    ("熊谷", "クマガヤ"),
    ("彦根", "ヒコネ"),
    ("脊梁山脈", "セキリョオサンミャク"),
    ("南岸低気圧", "ナンガンテイキアツ"),
    ("JPCZ", "ジェエピイシイゼット"),
    ("聖夜", "セイヤ"),
    ("雪片", "セッペン"),
    ("3分の1", "サンブンノイチ"),
    ("日本人", "ニホンジン"),
    ("高評価", "コオヒョオカ"),
    ("雪が降りました", "ユキガフリマシタ"),
    ("雪が降りやすい", "ユキガフリヤスイ"),
    ("通っても", "トオッテモ"),
]

WRONG: list[str] = [
    "ニッポン",
    "ワチテン",
    "クチヤス",
    "ルホウ",
    "サンフンノイチ",
    "オリマシタ",
    "オリヤスイ",
    "カヨッテモ",
    "サイタマハクマガヤ",
    "テンキガ/イキョオ",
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
