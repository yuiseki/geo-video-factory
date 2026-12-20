"""冒頭の語り: VOICEVOX で 1 行ずつ合成し、長さと読みのカナを出す。

    python3 narration.py            # out/voice/<hash>.wav と out/voice/timing.json を書き、全行のカナを表示する

声は四国めたん (ノーマル、ID 2) (お嬢様、2026-12-15 からチャンネルの声)。行は文で鍵を作って使い回す。
全行のカナを人が読む (工場の決まり)。RESPELL は、VOICEVOX が読み違えた語だけを、語りの文の側で書き換える。字幕は変えない。

冒頭で約束すること、取っておくこと: 西新宿の超高層ビルを 1 階ずつ地面に下ろし、平屋の東京が 23 区からあふれ出す
ところまでを見せる。どこまで広がるか (半径、縁の町)、超高層を抜いても縮まないこと、日本人全員の階数は本編の答え。
異変の型 (地理異変探索室、起こしてみる異変): 冒頭で「こちらから異変を起こします」と正直に言う。
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "voice"
VOICE, SPEED = 2, 1.0                # 四国めたん ノーマル
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
GAP = 0.4
GAPS = {"floor": 0.9, "spill": 0.5, "where": 0.6, "towns": 0.9}

# (鍵, 字幕)。鍵は compose.py の区切りの名前
LINES = [
    ("anomaly", "今日は、こちらから東京に異変を起こします。"),
    ("flat", "東京23区の建物を、全部平屋にします。"),
    ("floor", "床の広さは、そのままです。高いビルの床を、1階ずつ、地面に下ろしていきます。"),
    ("spill", "道路や庭も今と同じ割合で残すと、平屋の東京は、23区からあふれ出します。"),
    ("where", "平屋になった東京は、関東平野のどこまで広がるでしょうか。"),
    ("towns", "さいたまでしょうか。八王子でしょうか。それとも、横浜や千葉まで行くでしょうか。"),
    ("source", "数えたのは、国の3D都市モデル、PLATEAUにある、23区の建物の床です。東京都の調査とも、突き合わせました。"),
]

RESPELL: dict[str, str] = {
    "東京23区": "東京にじゅうさんく",
    "23区": "にじゅうさんく",
    "1階ずつ": "いっかいずつ",
    "3D都市モデル": "スリーディー都市モデル",
    "PLATEAU": "プラトー",
}


def spoken(text: str) -> str:
    for k in sorted(RESPELL, key=len, reverse=True):
        text = text.replace(k, RESPELL[k])
    return text


def post(path: str, body: bytes | None = None) -> bytes:
    req = urllib.request.Request(f"{VOICEVOX}{path}", data=body, method="POST",
                                 headers={"Content-Type": "application/json"} if body else {})
    return urllib.request.urlopen(req).read()


def phrase_starts(query: dict) -> list[tuple[str, float]]:
    """アクセント句ごとの (カナ, wav の頭からの秒)。語に合わせて画を切り替えるため。"""
    t, out = query.get("prePhonemeLength", 0.1), []
    for ap in query["accent_phrases"]:
        out.append(("".join(m["text"] for m in ap["moras"]), round(t / SPEED, 3)))
        for m in ap["moras"]:
            t += (m.get("consonant_length") or 0) + m["vowel_length"]
        if ap.get("pause_mora"):
            t += ap["pause_mora"]["vowel_length"]
    return out


def synth(text: str) -> tuple[Path, str, list]:
    s = spoken(text)
    key = hashlib.sha1(f"{VOICE}|{SPEED}|{s}".encode()).hexdigest()[:12]
    wav = OUT / f"{key}.wav"
    query = json.loads(post(f"/audio_query?{urllib.parse.urlencode({'text': s, 'speaker': VOICE})}"))
    kana = query.get("kana", "")
    phrases = phrase_starts(query)
    if not wav.exists():
        query["speedScale"] = SPEED
        wav.write_bytes(post(f"/synthesis?speaker={VOICE}", json.dumps(query).encode()))
    return wav, kana, phrases


def seconds(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    timing, t = [], 0.8
    for key, text in LINES:
        wav, kana, phrases = synth(text)
        d = seconds(wav)
        timing.append({"key": key, "text": text, "wav": str(wav.relative_to(HERE)), "start": round(t, 3),
                       "dur": round(d, 3), "phrases": phrases})
        print(f"{t:6.2f} {d:5.2f}  {text}\n              {kana}")
        t += d + GAPS.get(key, GAP)
    (OUT / "timing.json").write_text(json.dumps({"total": round(t + 1.5, 3), "lines": timing},
                                                ensure_ascii=False, indent=1))
    print(f"total {t + 1.5:.2f} s")


if __name__ == "__main__":
    main()
