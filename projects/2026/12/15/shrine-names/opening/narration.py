"""冒頭のナレーションの合成 (VOICEVOX 四国めたん ノーマル、速度 1.0) と音声の仕上げ。

VOICEVOX Engine (127.0.0.1:50021) で LINES を 1 行ずつ合成し、次の 3 つを書く。
    voice/timing.json     行ごとの文、カナ、開始と長さ、アクセント句ごとの開始
    narration_dry.wav     行を並べただけの音声
    audio_master.wav      -14 LUFS のステレオ (BGM と効果音なし)。compose.py が動画に入れる

使い方:
    python3 opening/narration.py
    python3 opening/narration.py --voice-only
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import shutil
import subprocess
import urllib.parse
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE_DIR = HERE / "voice"
VOICEVOX_HOST = os.environ.get("VOICEVOX_HOST", "127.0.0.1")
VOICEVOX_PORT = int(os.environ.get("VOICEVOX_PORT", "50021"))
SPEAKER = 2  # 四国めたん（ノーマル）
SPEED = 1.0  # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0  # VOICEVOX 標準の間
SAMPLE_RATE = 48000

# 漢字・数字の読み揺れ防止（字幕表記 → VOICEVOX 入力テキスト）
RESPELL: list[tuple[str, str]] = [
    ("日本で", "ニホンで"),
    ("八幡", "はちまん"),
    ("何の神様", "なんの神様"),
    ("1位", "いちい"),
    ("3万社", "さんまんしゃ"),
]

LEAD = 0.25  # 最初の一声の前の無音 (秒)

# (key, 字幕の文, 次の行までの無音の秒)
# 2 つの資料の数 (約 3 万 2000 社、7817 社) と、大きさで 1 位が入れ替わる話は本編の 2 章で明かす。
LINES: list[tuple[str, str, float]] = [
    ("your_pref", "あなたの県でいちばん多い神社は、何の神様でしょうか。", 0.30),
    ("regions", "九州の北は天神、西日本は八幡が多く、関東はほとんど稲荷です。", 0.34),
    ("count", "1位の数は、八幡が17県、稲荷が15都道府県。", 0.34),
    ("contradiction", "では、日本でいちばん多い神社は、稲荷か、八幡か。文化庁と神社本庁の資料で、答えが食い違っています。", 0.34),
    ("promise", "およそ3万社の名前を地図で数えて、確かめます。", 0.80),
]


def find_ffmpeg() -> str:
    for cand in [shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"]:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found in PATH or /opt/homebrew/bin")


def respell(text: str) -> str:
    out = text
    for k, v in RESPELL:
        out = out.replace(k, v)
    return out


def vv_post(path: str, body: bytes | None = None) -> bytes:
    conn = http.client.HTTPConnection(VOICEVOX_HOST, VOICEVOX_PORT, timeout=60)
    headers = {"Content-Type": "application/json"} if body is not None else {}
    conn.request("POST", path, body=body, headers=headers)
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    if resp.status != 200:
        raise RuntimeError(f"VOICEVOX {path} failed with {resp.status}: {data[:200]!r}")
    return data


def phrase_starts(query: dict) -> list[list]:
    """Return [kana_phrase, start_sec] for each accent phrase in the VOICEVOX query."""
    t = float(query.get("prePhonemeLength", 0.1))
    out: list[list] = []
    for ap in query.get("accent_phrases", []):
        kana = "".join(m.get("text", "") for m in ap.get("moras", []))
        out.append([kana, round(t / SPEED, 3)])
        for m in ap.get("moras", []):
            t += float(m.get("consonant_length") or 0.0) + float(m.get("vowel_length") or 0.0)
        if ap.get("pause_mora"):
            t += float(ap["pause_mora"].get("vowel_length") or 0.0)
    return out


def synth_voicevox(text: str, out_wav: Path) -> tuple[str, list[list]]:
    q_path = "/audio_query?" + urllib.parse.urlencode({"text": respell(text), "speaker": SPEAKER})
    query = json.loads(vv_post(q_path).decode("utf-8"))
    query["speedScale"] = SPEED
    query["pauseLengthScale"] = PAUSE_LENGTH_SCALE
    query["outputSamplingRate"] = SAMPLE_RATE

    kana = query.get("kana") or "".join(
        m.get("text", "")
        for ap in query.get("accent_phrases", [])
        for m in ap.get("moras", [])
    )
    phrases = phrase_starts(query)

    s_path = "/synthesis?" + urllib.parse.urlencode({"speaker": SPEAKER})
    wav_bytes = vv_post(s_path, json.dumps(query).encode("utf-8"))
    out_wav.write_bytes(wav_bytes)
    return kana, phrases


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def trim_and_resample(ffmpeg: str, src: Path, dst: Path) -> float:
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error", "-i", str(src),
            "-af", (
                "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
                "areverse,"
                "silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB,"
                "areverse,"
                f"aresample={SAMPLE_RATE}"
            ),
            "-ac", "1", "-ar", str(SAMPLE_RATE), str(dst),
        ],
        check=True,
    )
    return wav_duration(dst)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice-only", action="store_true", help="VOICEVOX 合成と timing.json / narration_dry.wav のみ生成")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    t_cur = LEAD
    records = []
    for idx, (key, text, gap) in enumerate(LINES, 1):
        raw = VOICE_DIR / f"{idx:02d}_{key}_raw.wav"
        clean = VOICE_DIR / f"{idx:02d}_{key}_48k.wav"
        kana, phrases = synth_voicevox(text, raw)
        dur = trim_and_resample(ffmpeg, raw, clean)
        print(f"[{idx:02d}_{key}] start={t_cur:5.2f}s dur={dur:5.2f}s | {text}")
        print(f"    kana: {kana}")
        records.append({
            "key": key,
            "text": text,
            "kana": kana,
            "phrases": phrases,
            "wav": clean.name,
            "start": round(t_cur, 3),
            "dur": round(dur, 3),
        })
        t_cur += dur + gap

    total = round(t_cur, 3)
    timing = {
        "total": total,
        "engine": "VOICEVOX",
        "speaker": SPEAKER,
        "speaker_name": "四国めたん（ノーマル）",
        "speed": SPEED,
        "pause_length_scale": PAUSE_LENGTH_SCALE,
        "lines": records,
    }
    (VOICE_DIR / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8")

    dry_wav = HERE / "narration_dry.wav"
    inputs, filters, labels = [], [], []
    for i, r in enumerate(records):
        inputs += ["-i", str(VOICE_DIR / r["wav"])]
        ms = int(round(r["start"] * 1000))
        filters.append(f"[{i}:a]adelay={ms}|{ms}[a{i}]")
        labels.append(f"[a{i}]")
    filters.append(f"{''.join(labels)}amix=inputs={len(records)}:normalize=0,apad=whole_dur={total}[out]")
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error", *inputs,
            "-filter_complex", ";".join(filters),
            "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(dry_wav),
        ],
        check=True,
    )
    print(f"DRY_DONE: {dry_wav} ({total:.2f}s, VOICEVOX speaker={SPEAKER}, speed={SPEED})")
    if args.voice_only:
        return

    # チャンネル方針: 純粋なナレーションのみ（BGM・効果音なし、-14.0 LUFS）
    master_wav = HERE / "audio_master.wav"
    af = (
        "pan=stereo|c0=c0|c1=c0,"
        "highpass=f=80,"
        "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
        "loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error", "-i", str(dry_wav),
            "-af", af, "-ar", str(SAMPLE_RATE), "-ac", "2", str(master_wav),
        ],
        check=True,
    )
    print(f"DONE (narration only): {master_wav} ({total:.2f}s, VOICEVOX speaker={SPEAKER}, speed={SPEED})")


if __name__ == "__main__":
    main()
