"""The body's narration: every 「…」 line under a chapter's 語り: heading in ../script.md is read by VOICEVOX
(四国めたん ノーマル, speed 0.95, as in the opening), its kana checked against RULES and WRONG, and the lines of each
chapter joined into out/chNN/voice.wav with out/chNN/lines.json, so each chapter can be rendered and retaken alone.

    python3 narration.py      # writes out/voice/<hash>.wav, out/chNN/voice.wav, out/chNN/lines.json, kana_all.txt; exit 1 on a rule failure

voice.wav starts with LEAD seconds of quiet and ends with TAIL; GAP follows each line. lines.json:
{"total", "lines": [{"text", "kana", "start", "dur"}]} with start in seconds from the start of voice.wav.
The kana of every line must still be read by a person: RULES only catch misreadings already seen.
東日本 is read ヒガシニホン through the engine's user dictionary (see ../opening.md); WRONG catches its loss.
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
VOICE, SPEED = 2, 0.95                     # 四国めたん ノーマル
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
LEAD, TAIL, GAP = 0.5, 1.0, 0.45

# what the narration says -> what VOICEVOX is sent (subtitles keep the written form)
RESPELL: dict[str, str] = {
    "NTT": "エヌティーティー",
    "11本": "ジュウイッポン",
    "日本の": "にほんの", "日本を": "にほんを", "日本列島": "にほんれっとう", "日本地図": "にほんちず",
    "不破関": "ふわのせき", "鈴鹿関": "すずかのせき", "愛発関": "あらちのせき", "三関": "さんげん",
    "関ケ原町": "せきがはらちょう", "どん兵衛": "ドンベー", "一関市": "いちのせき市", "3分の2": "さんぶんのに",
    "湖西市": "こさいし", "1都": "いっと", "かつおだし": "鰹だし", "通っている": "とおっている",
}

# (written, expected kana), compared without accent marks, ー read as the vowel
RULES = [
    ("東日本", "ヒガシニホン"), ("西日本", "ニシニホン"), ("糸魚川", "イトイガワ"),
    ("富士川", "フジカワ"), ("浜名湖", "ハマナコ"), ("湖西市", "コサイシ"), ("蹴上", "ケアゲ"), ("浅草", "アサクサ"),
    ("電燈", "デントオ"), ("諏訪湖", "スワコ"), ("不破関", "フワノセキ"), ("鈴鹿関", "スズカノセキ"), ("愛発関", "アラチノセキ"),
    ("三関", "サンゲン"), ("関ケ原町", "セキガハラチョウ"), ("関ヶ原", "セキガハラ"), ("逢坂", "オオサカ"), ("箱根", "ハコネ"),
    ("庄内", "ショオナイ"), ("一関市", "イチノセキシ"), ("角餅", "カクモチ"), ("丸餅", "マルモチ"), ("雑煮", "ゾオニ"),
    ("羽咋市", "ハクイシ"), ("射水", "イミズ"), ("高岡市", "タカオカシ"), ("辰野町", "タツノマチ"), ("南アルプス市", "ミナミアルプスシ"),
    ("熱海市", "アタミシ"), ("上越市", "ジョオエツシ"), ("上田市", "ウエダシ"), ("茅野市", "チノシ"), ("藤枝市", "フジエダシ"),
    ("焼津市", "ヤイズシ"), ("那覇市", "ナハシ"), ("松江市", "マツエシ"), ("鳥取市", "トットリシ"), ("区部", "クブ"),
    ("阪急", "ハンキュウ"), ("梅田", "ウメダ"), ("経済産業局", "ケエザイサンギョオキョク"), ("都道県", "トドオケン"),
    ("17", "ジュウナナ"), ("3分の2", "サンブンノニ"), ("国勢調査", "コクセエチョウサ"), ("ゲンジボタル", "ゲンジボタル"),
    ("高評価", "コオヒョオカ"), ("日本電信電話株式会社", "ニホンデンシンデンワカブシキガイシャ"), ("1都", "イット"),
    ("どん兵衛", "ドンベ"), ("138.24度", "ヒャクサンジュウハッテンニイヨンド"),
]
WRONG = ["ヒガシニッポン", "ニッポン", "ドンヒョ", "ジュップン", "ミギジョオ", "ヒガシニ/ホン", "ニシニ/ホン", "ツカノマ", "コノカン", "カヨッテ"]


KEEP = ["東日本", "西日本"]   # left to the engine (東日本 is in its user dictionary); "日本の" inside them must not be respelt


def spoken(text: str) -> str:
    for i, w in enumerate(KEEP):
        text = text.replace(w, f"\x00{i}\x00")
    for k in sorted(RESPELL, key=len, reverse=True):
        text = text.replace(k, RESPELL[k])
    for i, w in enumerate(KEEP):
        text = text.replace(f"\x00{i}\x00", w)
    return text


def post(path: str, body: bytes | None = None) -> bytes:
    req = urllib.request.Request(f"{VOICEVOX}{path}", data=body, method="POST",
                                 headers={"Content-Type": "application/json"} if body else {})
    return urllib.request.urlopen(req).read()


def synth(text: str) -> tuple[Path, str]:
    s = spoken(text)
    query = json.loads(post(f"/audio_query?{urllib.parse.urlencode({'text': s, 'speaker': VOICE})}"))
    kana = query.get("kana", "")
    # the key holds the kana too, so a change in the engine's dictionary makes a new wav
    key = hashlib.sha1(f"{VOICE}|{SPEED}|{s}|{kana}".encode()).hexdigest()[:12]
    wav = OUT / "voice" / f"{key}.wav"
    if not wav.exists():
        query["speedScale"] = SPEED
        wav.write_bytes(post(f"/synthesis?speaker={VOICE}", json.dumps(query).encode()))
    return wav, kana


def lines_from_script(md: str) -> list[tuple[str, str]]:
    """(chapter number, line) for each 「…」 bullet under a chapter's 語り: heading, in order."""
    out, chap, inside = [], None, False
    for raw in md.splitlines():
        if raw.startswith("## "):
            m = re.match(r"## (\d+)\. ", raw)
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
        if n and p.count(plain(want)) < n:
            bad.append(f"{w} -> {want}")
    raw = re.sub(r"[ '_、]", "", kana)
    bad += [f"wrong {w}" for w in WRONG if w in (raw if "/" in w else raw.replace("/", ""))]
    return bad


def main(only: set[str] | None = None) -> int:
    """only: chapter numbers whose voice.wav and lines.json are rewritten (all when None)."""
    (OUT / "voice").mkdir(parents=True, exist_ok=True)
    chapters: dict[str, list] = {}
    report, fails = [], 0
    for chap, text in lines_from_script((HERE.parent / "script.md").read_text()):
        wav, kana = synth(text)
        bad = check(text, kana)
        fails += bool(bad)
        chapters.setdefault(chap, []).append((text, kana, wav))
        report.append(f"{'NG' if bad else 'ok'} {chap}  {text}\n   {kana}" + (f"\n   {bad}" if bad else ""))
    summary, total = [], 0.0
    for chap, ls in chapters.items():
        out = OUT / f"ch{int(chap):02d}"
        if only and chap not in only:
            total += json.loads((out / "lines.json").read_text())["total"]
            continue
        out.mkdir(parents=True, exist_ok=True)
        frames, meta, t, params = [], [], LEAD, None
        for text, kana, wav in ls:
            with wave.open(str(wav)) as w:
                params = params or w.getparams()
                rate, width, ch = w.getframerate(), w.getsampwidth(), w.getnchannels()
                if not frames:
                    frames.append(b"\0" * int(LEAD * rate) * width * ch)
                data = w.readframes(w.getnframes())
            d = len(data) / rate / width / ch
            meta.append({"text": text, "kana": kana, "start": round(t, 3), "dur": round(d, 3)})
            frames += [data, b"\0" * int(GAP * rate) * width * ch]
            t += d + GAP
        frames[-1] = b"\0" * int(TAIL * rate) * width * ch
        t += TAIL - GAP
        with wave.open(str(out / "voice.wav"), "wb") as w:
            w.setparams(params)
            w.writeframes(b"".join(frames))
        (out / "lines.json").write_text(json.dumps({"total": round(t, 3), "lines": meta}, ensure_ascii=False, indent=1))
        total += t
        summary.append(f"chapter {chap}: {t:6.1f} s, {len(meta)} lines, {sum(len(x[0]) for x in ls)} chars")
    summary.append(f"body total {total:.1f} s ({total / 60:.1f} min), {fails} fail")
    (HERE / "kana_all.txt").write_text("\n".join(report + [""] + summary) + "\n")
    print("\n".join([r for r in report if r.startswith("NG")] + summary))
    return 1 if fails else 0


if __name__ == "__main__":
    # python3 narration.py 5 7   # rewrite only chapters 5 and 7 (others may be rendering)
    sys.exit(main(set(sys.argv[1:]) or None))
