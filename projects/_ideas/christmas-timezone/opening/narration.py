"""冒頭プロトタイプ用のナレーション合成 (VOICEVOX 四国めたん ノーマル・標準速度) と整音。

ローカル起動中の VOICEVOX Engine (既定: http://127.0.0.1:50021) を使い、
四国めたん「ノーマル」(speaker ID=2) の標準設定 (speedScale=1.0, pauseLengthScale=1.0)
で全セリフを合成し、全行の /audio_query 読みカナとアクセント句ごとの開始時刻を
`out/voice/timing.json` に書き出す。

チャンネル方針 (地理異変探索室) に従い、BGM・効果音は付けずナレーションのみで
Integrated -14.0 LUFS / True Peak -1.5 dBTP のステレオ 48kHz マスター音声
(`out/audio_master.wav`) を生成する。

Usage:
    python3 projects/_ideas/christmas-timezone/opening/narration.py
"""
from __future__ import annotations

import argparse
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
OUT_DIR = HERE / "out"
VOICE_DIR = OUT_DIR / "voice"

VOICEVOX_URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPEAKER = 2  # 四国めたん（ノーマル）
SPEED = 1.0  # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0  # VOICEVOX 標準の間
SAMPLE_RATE = 48000

# 字幕表記 → VOICEVOX 読み補正（/audio_query の kana を全行検品して調整）
RESPELL: list[tuple[str, str]] = [
    ("12月25日", "十二月二十五日"),
    ("夜7時", "夜七時"),
    ("26日", "二十六日"),
    ("1日は", "一日は"),
    ("24時間", "二十四時間"),
    ("48時間", "四十八時間"),
    ("丸一日", "まるいちにち"),
    ("1日進めた", "いちにち進めた"),
]

# (key, display_text, gap_after_sec)
# 1 セリフは全角 40 字以内。本編の核心（15分・チャタム諸島・UTC+12:45・夏時間）は伏せる。
LINES: list[tuple[str, str, float]] = [
    ("anomaly_1", "12月25日の夜7時、地球の時計に異変が起きます。", 0.35),
    ("anomaly_2", "日本の食卓がクリスマスのとき、まだイブの島と、もう26日の島が並びます。", 0.48),
    ("math_1", "1日は24時間、地球を一周する時差も24時間。", 0.25),
    ("math_2", "足して48時間だと思うかもしれませんが、実測すると違います。", 0.48),
    ("shift_1", "さらに昔、ある国が日付変更線を動かし、暦を丸一日進めました。", 0.35),
    ("shift_2", "ところが、世界のクリスマスが延びたのは、丸一日ではありませんでした。", 0.50),
    ("question_1", "1日進めたのに、なぜそれしか延びなかったのか。", 0.35),
    ("question_2", "地球のクリスマスは全部で何時間か、世界の時計で確かめます。", 1.25),
]


def find_ffmpeg() -> str:
    for cand in (shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found in PATH or standard locations")


def respell(text: str) -> str:
    out = text
    for src, dst in RESPELL:
        out = out.replace(src, dst)
    return out


def phrase_starts(query: dict) -> list[tuple[str, float]]:
    """アクセント句ごとの (カナ, 開始秒) を算出する。"""
    t = float(query.get("prePhonemeLength", 0.1))
    out: list[tuple[str, float]] = []
    for ap in query.get("accent_phrases", []):
        kana = "".join(m.get("text", "") for m in ap.get("moras", []))
        out.append((kana, round(t / SPEED, 3)))
        for m in ap.get("moras", []):
            t += float(m.get("consonant_length") or 0.0) + float(m.get("vowel_length") or 0.0)
        pm = ap.get("pause_mora")
        if pm:
            t += float(pm.get("vowel_length") or 0.0) * PAUSE_LENGTH_SCALE
    return out


def synth_voicevox(text: str, out_wav: Path) -> tuple[str, list[tuple[str, float]]]:
    spoken = respell(text)
    q_url = f"{VOICEVOX_URL}/audio_query?" + urllib.parse.urlencode({"text": spoken, "speaker": SPEAKER})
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
    phrases = phrase_starts(query)

    cache_sig = hashlib.sha1(f"{SPEAKER}|{SPEED}|{PAUSE_LENGTH_SCALE}|{SAMPLE_RATE}|{spoken}".encode("utf-8")).hexdigest()[:12]
    sig_file = out_wav.with_suffix(".sig")
    if not (out_wav.exists() and sig_file.exists() and sig_file.read_text().strip() == cache_sig):
        s_url = f"{VOICEVOX_URL}/synthesis?" + urllib.parse.urlencode({"speaker": SPEAKER})
        s_req = urllib.request.Request(
            s_url,
            data=json.dumps(query).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(s_req, timeout=60) as r:
            out_wav.write_bytes(r.read())
        sig_file.write_text(cache_sig)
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
                "areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB,"
                "areverse,aresample=48000"
            ),
            "-ac", "1", "-ar", str(SAMPLE_RATE), str(dst),
        ],
        check=True,
    )
    return wav_duration(dst)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice-only", action="store_true")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    t_cur = 0.45
    records: list[dict] = []

    for idx, (key, text, gap) in enumerate(LINES, 1):
        raw = VOICE_DIR / f"{idx:02d}_{key}_raw.wav"
        clean = VOICE_DIR / f"{idx:02d}_{key}_48k.wav"
        kana, phrases = synth_voicevox(text, raw)
        dur = trim_and_resample(ffmpeg, raw, clean)
        print(f"[{idx:02d}_{key}] start={t_cur:5.2f}s dur={dur:4.2f}s | {text}")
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
    by_k = {r["key"]: r for r in records}

    c1_end = round(by_k["anomaly_2"]["start"] + by_k["anomaly_2"]["dur"] + 0.24, 3)
    c2_end = round(by_k["math_2"]["start"] + by_k["math_2"]["dur"] + 0.24, 3)
    c3_end = round(by_k["shift_1"]["start"] + by_k["shift_1"]["dur"] + 0.22, 3)
    c4_end = round(by_k["shift_2"]["start"] + by_k["shift_2"]["dur"] + 0.26, 3)

    cuts = {
        "three_dates": [0.0, c1_end],
        "forty_eight_myth": [c1_end, c2_end],
        "idl_shift": [c2_end, c3_end],
        "spoiler_gap": [c3_end, c4_end],
        "closing_question": [c4_end, total],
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

    dry_wav = OUT_DIR / "narration_dry.wav"
    inputs: list[str] = []
    filters: list[str] = []
    labels: list[str] = []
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
    print(f"DRY_DONE: {dry_wav} ({total:.2f}s)")
    if args.voice_only:
        return

    # チャンネル方針: BGM・効果音なし（ナレーションのみで -14.0 LUFS 整音）
    master_wav = OUT_DIR / "audio_master.wav"
    af = (
        "pan=stereo|c0=c0|c1=c0,"
        "highpass=f=80,"
        "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
        "loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(dry_wav), "-af", af, "-ar", str(SAMPLE_RATE), "-ac", "2", str(master_wav)],
        check=True,
    )
    print(f"MASTER_DONE: {master_wav} ({total:.2f}s, narration only)")


if __name__ == "__main__":
    main()
