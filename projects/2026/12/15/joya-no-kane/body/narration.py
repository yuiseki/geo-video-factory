"""本編（全9章）のナレーション合成（VOICEVOX 四国めたん ノーマル・標準速度 1.0）。

../script.md の各章 `語り:` ブロックを読み取り、ローカル起動中の VOICEVOX Engine
(127.0.0.1:50021) で 1 行ずつ合成し、章ごとに `out/chNN/voice.wav` (整音済み)、`lines.json`
(行の時刻とアクセント句)、`kana.txt` (読みの検品用) を書く。行の声は `out/voice/` に残るので、
1 行だけ直したときはその行しか合成しない。

Usage:
    python3 projects/2026/12/15/joya-no-kane/body/narration.py        # 全章
    python3 projects/2026/12/15/joya-no-kane/body/narration.py 4      # 第 4 章だけ
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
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

LEAD, GAP, TAIL = 0.5, 0.45, 1.0  # 章の頭、行間、章の終わりの無音（秒）

# 漢字・地名・数値の読み揺れ防止（字幕表記 → VOICEVOX 入力表記）
# 注意:
# - ひらがなの「は」は助詞「わ」と誤読されやすいため、数値は漢数字やカタカナを使う
# - ひらがなの「に」で始まる語（にほん等）は直前の語に結合しやすいため、カタカナ「ニホン」を使う
RESPELL: list[tuple[str, str]] = [
    # カタカナや平仮名にすると句が割れて別の語に聞こえる地名がある (ウルマシ -> ウ'ル/マシ)。
    # 元の漢字で正しく読める語は書き換えない。
    ("歴史・美術センター黎明館", "歴史、美術センター、レイメイカン"),
    ("朝6時", "朝、六時"),
    ("行った調査", "おこなった調査"),
    ("後の論難", "のちの、ロンナン"),
    ("旧市街の縁", "旧市街のフチ"),
    # 固有名詞・歴史用語・難読地名
    ("日本橋本町", "ニホンバシ、本チョウ"),
    ("日本橋室町", "ニホンバシ、ムロマチ"),
    ("霊巌上人", "レイガン、ショウニン"),
    ("梵鐘", "ボンショウ"),
    ("一向宗", "イッコウシュウ"),
    ("石町時の鐘", "コクチョウ、トキノカネ"),
    ("鐘撞銭", "カネツキセン"),
    ("宝永8年", "ホウエイ、ハチネン"),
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
    ("浦添市", "ウラソエシ"),
    ("東雲", "シノノメ"),
    ("美浜区", "ミハマク"),
    ("南大東村", "ミナミダイトウソン"),
    ("小笠原村", "オガサワラムラ"),
    ("十島村", "トシマムラ"),
    ("新得町", "新得チョウ"),
    ("小金井市", "コガネイシ"),
    ("千手院", "せんじゅいん"),
    ("牧之原市", "マキノハラシ"),
    ("大澤寺", "ダイタクジ"),
    ("那覇市首里", "ナハシ、シュリ"),
    ("煩悩", "ボンノウ"),
    ("遮音", "シャオン"),
    # 動詞の誤読防止（撞く→どうく 等）
    ("撞かれる", "突かれる"),
    ("撞いた", "突いた"),
    ("撞きます", "突きます"),
    ("撞かない", "突かない"),
    ("撞く", "突く"),
    ("撞き", "突き"),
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
    ("7万6484か寺", "七万六千四百八十四ヶ寺"),
    ("6万6285か寺", "六万六千二百八十五ヶ寺"),
    ("2万9882か寺", "二万九千八百八十二ヶ寺"),
    ("6万6千", "六万六千"),
    ("1万1448回", "一万千四百四十八回"),
    ("2964人", "二千九百六十四人"),
    ("1066の寺", "千六十六の寺"),
    ("478か寺", "四百七十八ヶ寺"),
    ("106か寺", "百六ヶ寺"),
    ("87か寺", "八十七ヶ寺"),
    ("718か所", "七百十八か所"),
    ("410の町", "四百十の町"),
    ("27.4か寺", "ニジュウナナテンヨンヶ寺"),
    ("20.3か寺", "ニジュッテンサンヶ寺"),
    ("18.0か寺", "ジュウハッテンゼロヶ寺"),
    ("12.1か寺", "ジュウニテンイチヶ寺"),
    ("4.2か寺", "ヨンテンニヶ寺"),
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
    ("3.5キロ", "サンテンゴキロ"),
    ("1.3キロ", "イッテンサンキロ"),
    ("4.8キロ", "ヨンテンハチキロ"),
    ("2.4キロ", "ニテンヨンキロ"),
    ("令和6年度", "レイワ、ロクネンド"),
    ("明治2年", "メイジ、ニネン"),
    ("8月30日", "八月三十日"),
    ("9月1日", "九月一日"),
    ("夜10時から朝6時", "よるじゅうじから、あさろくじ"),
    ("6分か7分", "ろっぷんか、ななふん"),
    ("5人に1人", "五人に一人"),
    ("1人", "ひとり"),
    ("16人", "、十六人"),
    ("17人", "十七人"),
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
    ("9割", "きゅうわり"),
    ("屋外で2割台から8割台", "屋外で、二割台から、八割台"),
]

# 検品ルール: (原文キーワード, 期待するカナ部分一致)
RULES: list[tuple[str, str]] = [
    ("日本橋本町", "ニホンバシ、ホンチョオ"),
    ("霊巌上人", "レイガン"),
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
    ("大熊さん", "オオクマ"),
    ("鐘楼", "ショオロオ"),
    ("小田原", "オダワラ"),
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


def find_ffmpeg() -> str:
    for cand in (shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


def master(ffmpeg: str, src: Path, dst: Path) -> None:
    """ナレーションだけを -14 LUFS / -1.5 dBTP、ステレオ 48 kHz に整える (2 段の loudnorm)。"""
    pre = "pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120"
    norm = "loudnorm=I=-14:TP=-1.5:LRA=11"
    log = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(src), "-af", f"{pre},{norm}:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    measured = (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(src), "-af", f"{pre},{norm}{measured}",
                    "-ar", str(SAMPLE_RATE), "-ac", "2", str(dst)], check=True)


def build_chapter(chap: str, texts: list[str], ffmpeg: str) -> tuple[float, int]:
    """1 章だけを合成して out/chNN/ に voice.wav、lines.json、kana.txt を書く。ほかの章には触れない。"""
    out = OUT / f"ch{int(chap):02d}"
    out.mkdir(parents=True, exist_ok=True)
    pcm, rows, report, t, fails = [bytes(int(LEAD * SAMPLE_RATE) * 2)], [], [], LEAD, 0
    for i, text in enumerate(texts):
        wav, kana, phrases = synth(text)
        with wave.open(str(wav), "rb") as w:
            assert (w.getframerate(), w.getsampwidth(), w.getnchannels()) == (SAMPLE_RATE, 2, 1), wav
            data = w.readframes(w.getnframes())
        d = len(data) / 2 / SAMPLE_RATE
        bad = check(text, kana)
        fails += bool(bad)
        rows.append({"text": text, "kana": kana, "start": round(t, 3), "dur": round(d, 3), "phrases": phrases})
        report.append(f"{'NG' if bad else 'ok'} {i:>2} {t:6.1f}  {text}\n      {kana}" + (f"\n   FAIL: {bad}" if bad else ""))
        pause = TAIL if i == len(texts) - 1 else GAP
        pcm += [data, bytes(int(pause * SAMPLE_RATE) * 2)]
        t += d + pause
    dry = out / "voice_dry.wav"
    with wave.open(str(dry), "wb") as w:
        w.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        w.writeframes(b"".join(pcm))
    master(ffmpeg, dry, out / "voice.wav")
    dry.unlink()
    (out / "lines.json").write_text(
        json.dumps({"total": round(t, 3), "speaker": SPEAKER, "speed": SPEED, "lines": rows}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    (out / "kana.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"ch{int(chap):02d}: {t:6.1f} s, {len(texts)} lines, {fails} fail")
    print("\n".join(r for r in report if r.startswith("NG")), end="")
    return t, fails


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("chapters", nargs="*", type=int, help="合成し直す章の番号 (省くと全章)")
    a = ap.parse_args()
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    chapters: dict[str, list[str]] = {}
    for chap, text in lines_from_script((HERE.parent / "script.md").read_text(encoding="utf-8")):
        chapters.setdefault(chap, []).append(text)
    want = [str(n) for n in a.chapters] or list(chapters)
    if not chapters or any(c not in chapters for c in want):
        print(f"ERROR: chapters in script.md are {list(chapters)}, asked {want}", file=sys.stderr)
        return 1
    ffmpeg, total, fails = find_ffmpeg(), 0.0, 0
    for c in want:
        t, f = build_chapter(c, chapters[c], ffmpeg)
        total, fails = total + t, fails + f
    print(f"total {total:.1f} s ({total / 60:.2f} min), {fails} fail")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
