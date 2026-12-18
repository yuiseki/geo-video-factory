"""冒頭プロトタイプ用の語り合成 (VOICEVOX 四国めたん ノーマル・ID 2・標準速度 1.0)。

Usage:
    python3 projects/_ideas/height-cliffs/opening/narration.py

出力:
    out/voice/<key>.wav       各セリフの音声 (48 kHz mono)
    out/voice/timing.json     全行の開始時刻・実尺・アクセント句タイミング・読みカナ
    out/narration_dry.wav     全行を並べたドライ音声
    out/audio_master.wav      ステレオ 48 kHz・-14.0 LUFS マスター音声 (BGM・SE なし)
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE_DIR = HERE / "out" / "voice"
VOICEVOX_URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPEAKER = 2              # 四国めたん（ノーマル）
SPEED = 1.0              # 標準速度
PAUSE_LENGTH_SCALE = 1.0
SAMPLE_RATE = 48000

# (key, 字幕テキスト, 行のあとの間[秒])
LINES: list[tuple[str, str, float]] = [
    ("anomaly",   "東京の街に、異変があります。", 0.35),
    ("ratio25",   "道1本をはさんで、建物の高さが25倍違います。", 0.45),
    ("cliff_cut", "超高層ビルのすぐ隣に、低い住宅街。見えない崖が、街を切り裂いています。", 0.48),
    ("map860",    "東京23区の196万棟をすべて調べると、高さの崖は860か所もありました。", 0.48),
    ("myth",      "法律で決まった、容積率の境目だと思うかもしれません。", 0.38),
    ("twist",     "ところが、崖の8割以上は、両側とも同じ容積率の中にありました。", 0.48),
    ("kyoto",     "しかも京都を同じ条件で測ると、崖の割合は東京の8分の1だけです。", 0.45),
    ("question",  "いったい何が、東京にこれだけの崖を引いたのでしょうか。", 1.40),
]

# 読み揺れ防止（字幕表記は変えず、VOICEVOX に渡すテキストのみ置き換える）
RESPELL: list[tuple[str, str]] = [
    ("東京23区", "東京にじゅうさんく"),
    ("196万棟", "百九十六万とう"),
    ("860か所", "はっぴゃくろくじっかしょ"),
    ("道1本", "道いっぽん"),
    ("25倍", "にじゅうごばい"),
    ("8割以上", "はちわりいじょう"),
    ("8分の1", "はちぶんのいち"),
]


def find_ffmpeg() -> str:
    for cand in (shutil.which("ffmpeg"), "/usr/bin/ffmpeg", "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


def spoken(text: str) -> str:
    out = text
    for k, v in RESPELL:
        out = out.replace(k, v)
    return out


def post(path: str, body: bytes | None = None) -> bytes:
    headers = {"Content-Type": "application/json"} if body else {}
    req = urllib.request.Request(f"{VOICEVOX_URL}{path}", data=body, method="POST", headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def phrase_starts(query: dict) -> list[list]:
    """アクセント句ごとの [カナ, 先頭からの秒] を返す。"""
    t = float(query.get("prePhonemeLength", 0.1))
    out = []
    for ap in query["accent_phrases"]:
        kana = "".join(m["text"] for m in ap["moras"])
        out.append([kana, round(t / SPEED, 3)])
        for m in ap["moras"]:
            t += float(m.get("consonant_length") or 0.0) + float(m["vowel_length"])
        if ap.get("pause_mora"):
            t += float(ap["pause_mora"]["vowel_length"])
    return out


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def synth_line(ffmpeg: str, key: str, text: str) -> tuple[Path, str, list, float]:
    s = spoken(text)
    h = hashlib.sha1(f"{SPEAKER}|{SPEED}|{PAUSE_LENGTH_SCALE}|{s}".encode()).hexdigest()[:12]
    raw = VOICE_DIR / f"{key}_{h}_raw.wav"
    clean = VOICE_DIR / f"{key}_{h}_48k.wav"

    q_bytes = post(f"/audio_query?{urllib.parse.urlencode({'text': s, 'speaker': SPEAKER})}")
    query = json.loads(q_bytes.decode("utf-8"))
    query["speedScale"] = SPEED
    query["pauseLengthScale"] = PAUSE_LENGTH_SCALE
    query["outputSamplingRate"] = SAMPLE_RATE

    kana = query.get("kana", "")
    phrases = phrase_starts(query)

    if not raw.exists():
        raw.write_bytes(post(f"/synthesis?speaker={SPEAKER}", json.dumps(query).encode("utf-8")))

    # 先頭/末尾の余白を整えつつ 48 kHz mono に統一
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error", "-i", str(raw),
            "-af", "silenceremove=start_periods=1:start_silence=0.03:start_threshold=-48dB,"
                   "areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-48dB,areverse,"
                   f"aresample={SAMPLE_RATE}",
            "-ac", "1", "-ar", str(SAMPLE_RATE), str(clean),
        ],
        check=True,
    )
    raw_dur = wav_seconds(raw)
    clean_dur = wav_seconds(clean)
    # 先頭トリム分のオフセットを近似補正
    lead_trim = max(0.0, min(0.09, raw_dur - clean_dur))
    adj_phrases = [[k, round(max(0.0, ts - lead_trim), 3)] for k, ts in phrases]
    return clean, kana, adj_phrases, clean_dur


def main() -> None:
    ffmpeg = find_ffmpeg()
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    t_cur = 0.50
    records = []

    for key, text, gap in LINES:
        wav, kana, phrases, dur = synth_line(ffmpeg, key, text)
        records.append({
            "key": key,
            "text": text,
            "kana": kana,
            "wav": str(wav.relative_to(HERE)),
            "start": round(t_cur, 3),
            "dur": round(dur, 3),
            "phrases": phrases,
        })
        print(f"{t_cur:6.2f}s  ({dur:4.2f}s)  [{key:9s}] {text}")
        print(f"                    kana: {kana}")
        t_cur += dur + gap

    total = round(t_cur, 3)
    by_k = {r["key"]: r for r in records}

    # 各カット境界を語りの実尺から確定
    cuts = {
        "azabudai_3d": [0.0, round(by_k["ratio25"]["start"] + by_k["ratio25"]["dur"] + 0.22, 3)],
        "shinjuku_3d": [
            round(by_k["ratio25"]["start"] + by_k["ratio25"]["dur"] + 0.22, 3),
            round(by_k["cliff_cut"]["start"] + by_k["cliff_cut"]["dur"] + 0.24, 3),
        ],
        "tokyo_map": [
            round(by_k["cliff_cut"]["start"] + by_k["cliff_cut"]["dur"] + 0.24, 3),
            round(by_k["twist"]["start"] + by_k["twist"]["dur"] + 0.24, 3),
        ],
        "kyoto_compare": [
            round(by_k["twist"]["start"] + by_k["twist"]["dur"] + 0.24, 3),
            round(by_k["kyoto"]["start"] + by_k["kyoto"]["dur"] + 0.22, 3),
        ],
        "finale": [
            round(by_k["kyoto"]["start"] + by_k["kyoto"]["dur"] + 0.22, 3),
            total,
        ],
    }

    timing = {
        "total": total,
        "engine": "VOICEVOX",
        "speaker": SPEAKER,
        "speaker_name": "四国めたん（ノーマル）",
        "speed": SPEED,
        "pause_length_scale": PAUSE_LENGTH_SCALE,
        "lines": records,
        "cuts": cuts,
    }
    (VOICE_DIR / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8")

    # 全セリフをタイムライン上に並べてドライ音声を生成
    dry_wav = HERE / "out" / "narration_dry.wav"
    inputs, filters, labels = [], [], []
    for i, r in enumerate(records):
        inputs += ["-i", str(HERE / r["wav"])]
        ms = int(round(r["start"] * 1000))
        filters.append(f"[{i}:a]adelay={ms}|{ms}[a{i}]")
        labels.append(f"[a{i}]")
    filters.append(f"{''.join(labels)}amix=inputs={len(records)}:normalize=0,apad=whole_dur={total}[out]")
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters),
         "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(dry_wav)],
        check=True,
    )

    # チャンネル方針: 純粋ナレーションのみ (BGM/SE なし), -14.0 LUFS ステレオマスタリング
    master_wav = HERE / "out" / "audio_master.wav"
    af = (
        "pan=stereo|c0=c0|c1=c0,"
        "highpass=f=80,"
        "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
        "loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(dry_wav),
         "-af", af, "-ar", str(SAMPLE_RATE), "-ac", "2", str(master_wav)],
        check=True,
    )
    print(f"\nDONE: {master_wav} (total={total:.2f}s)")
    print("CUTS:", json.dumps(cuts, indent=2))


if __name__ == "__main__":
    main()
