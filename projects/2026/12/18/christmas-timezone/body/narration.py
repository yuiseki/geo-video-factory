"""本編（全7章）のナレーション合成（VOICEVOX 四国めたん ノーマル・標準速度 1.0）。

../script.md の各章 `語り:` ブロックを読み取り、ローカル起動中の VOICEVOX Engine
(127.0.0.1:50021) で 1 行ずつ合成して `out/voice/<hash>.wav`・`out/timing.json`・
`out/kana_all.txt` を生成する。ハッシュキャッシュによりリテイク時は変更行のみ再合成する。

Usage:
    python3 projects/2026/12/18/christmas-timezone/body/narration.py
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
CHAPTER_GAP = 1.4        # 章間の目安（秒）

# 漢字・地名・数値の読み揺れ防止（字幕表記 → VOICEVOX 入力表記）
RESPELL: list[tuple[str, str]] = [
    ("IANAタイムゾーンデータベース", "アイエーエヌエー、タイムゾーンデータベース"),
    ("zone.tab です", "ゾーンタブです"),          # 字幕の空白で「、です」と切れるのを防ぐ
    ("zone1970.tab で", "ゾーン、せんきゅうひゃくななじゅう、タブで"),
    ("Etc/GMT+12 という", "イーティーシー、ジーエムティー、プラスじゅうにという"),
    ("zone1970.tab", "ゾーン、せんきゅうひゃくななじゅう、タブ"),
    ("zone.tab", "ゾーンタブ"),
    ("Etc/GMT+12", "イーティーシー、ジーエムティー、プラスじゅうに"),
    ("アメリカ領サモア", "アメリカりょうサモア"),
    ("ニュージーランド領", "ニュージーランドりょう"),
    ("ニュージーランド本土", "ニュージーランドほんど"),
    ("日付変更線", "ひづけへんこうせん"),
    ("遅い時間帯", "遅い時間タイ"),
    ("時間帯", "じかんたい"),
    ("海の上や", "海のうえや"),
    ("夏時間", "なつじかん"),
    ("旧首位", "きゅうしゅい"),
    ("最後尾", "さいこうび"),
    ("大みそか", "おおみそか"),
    ("丸一日", "まるいちにち"),
    ("暦", "こよみ"),
    ("日本時間", "ニホンジカン"),
    ("日本の", "ニホンの"),
    ("日本で", "ニホンで"),
    ("日本が", "ニホンが"),
    ("12月24日", "十二月二十四日"),
    ("12月25日", "十二月二十五日"),
    ("12月26日", "十二月二十六日"),
    ("12月30日", "十二月三十日"),
    ("12月31日", "十二月三十一日"),
    ("1月1日", "一月一日"),
    ("24日", "二十四日"),
    ("25日", "二十五日"),
    ("26日", "二十六日"),
    ("1994年", "千九百九十四年"),
    ("1995年", "千九百九十五年"),
    ("2026年", "二千二十六年"),
    ("夕方6時59分", "夕方ろくじごじゅうきゅうふん"),
    ("夜7時59分", "夜しちじごじゅうきゅうふん"),
    ("夜7時15分", "夜しちじじゅうごふん"),
    ("夜7時", "夜しちじ"),
    ("夜8時15分", "夜はじじゅうごふん"),
    ("夜8時", "夜はちじ"),
    ("夜10時59分", "夜じゅうじごじゅうきゅうふん"),
    ("夜11時59分59秒", "夜じゅういちじごじゅうきゅうふんごじゅうきゅうびょう"),
    ("夜11時59分", "夜じゅういちじごじゅうきゅうふん"),
    ("夜11時", "夜じゅういちじ"),
    ("朝9時", "朝くじ"),
    ("午前0時00分00秒", "午前れいじれいふんれいびょう"),
    ("午前0時", "午前れいじ"),
    ("午前10時", "午前じゅうじ"),
    ("午前11時", "午前じゅういちじ"),
    ("418地点", "四百十八地点"),
    ("416地点", "四百十六地点"),
    ("312地点", "三百十二地点"),
    ("6地点", "六地点"),
    ("3地点", "三地点"),
    ("2地点", "二地点"),
    ("1か所", "一か所"),
    ("1秒", "一秒"),
    ("1分間", "一分間"),
    ("1分", "一分"),
    ("15分間", "十五分間"),
    ("15分", "十五分"),
    ("45分間", "四十五分間"),
    ("45分", "四十五分"),
    ("1時間", "一時間"),
    ("10時間", "十時間"),
    ("11時間", "十一時間"),
    ("12時間45分", "十二時間四十五分"),
    ("12時間", "十二時間"),
    ("13時間45分", "十三時間四十五分"),
    ("14時間", "十四時間"),
    ("20時間", "二十時間"),
    ("24時間", "二十四時間"),
    ("25時間", "二十五時間"),
    ("48時間45分", "四十八時間四十五分"),
    ("48時間", "四十八時間"),
    ("49時間", "四十九時間"),
    ("50時間", "五十時間"),
    ("1週間", "一週間"),
    ("5日間", "五日間"),
    ("4日", "よっか"),
    ("2日", "ふつか"),
    ("1日", "いちにち"),
    ("1品", "いっぴん"),
    ("1つ目", "ひとつめ"),
    ("2つ目", "ふたつめ"),
    ("3つ", "みっつ"),
    ("2つ", "ふたつ"),
    ("夜はじじゅうごふん", "夜はちじじゅうごふん"),
]

# 漢字のまま渡したほうが正しく読まれる所 (RESPELL の「時間帯」→「じかんたい」を当てない)。
# VOICEVOX 0.26.1 では、ひらがなにすると「というじ/かんたいが」「じかんたいはぬしに」と崩れる。
KEEP: list[str] = [
    "という時間帯が",
    "この時間帯は主に",
    "遅い時間帯で",
]

RULES: list[tuple[str, str]] = [
    ("キリティマティ島", "キリティマティトオ"),
    ("チャタム諸島", "チャタムショトオ"),
    ("協定世界時", "キョオテエセカイジ"),
    ("旧首位", "キュウシュイ"),
    ("最後尾", "サイコオビ"),
    ("高評価", "コオヒョオカ"),
    ("時間帯", "ジカンタイ"),
    ("大みそか", "オオミソカ"),
]

WRONG: list[str] = [
    "ニッポン",
    "ジカンオビ",
    "トオハ",
    "ウワヤ",
    "ワチテン",
    "イッピョウ",
    "ハヌシニ",
    "ジ/カンタイ",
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
    for i, k in enumerate(KEEP):
        out = out.replace(k, chr(0xE000 + i))
    for k, v in RESPELL:
        out = out.replace(k, v)
    for i, k in enumerate(KEEP):
        out = out.replace(chr(0xE000 + i), k)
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
