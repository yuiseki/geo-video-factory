"""冒頭の語りの合成 (VOICEVOX 四国めたん ノーマル、速度 1.0) と整音。

起動している VOICEVOX Engine (既定: http://127.0.0.1:50021) で LINES の全行を合成し、
全行の読みカナ (/audio_query の kana) と、アクセント句ごとの開始の秒、カットの区切りを
`out/voice/timing.json` に書く。compose.py はこの時刻で画を動かす。

BGM と効果音は付けない。語りだけを -14 LUFS、ピーク -1.5 dBTP のステレオ 48 kHz に整えて
`out/audio_master.wav` に書く。

Usage:
    python3 projects/2026/12/15/joya-no-kane/opening/narration.py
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

# 字幕の表記 → VOICEVOX に渡す表記 (/audio_query の kana を全行読んで決める)
RESPELL: list[tuple[str, str]] = [
    ("6万6千", "六万六千"),
    ("5人に1人", "五人に一人"),
]

# (key, 字幕, 次の声までの間の秒)
# 2026-12-23 の検品で作り直した。最初の一声に食い違いと数を 1 つ (東京都、屋外、5 m で 90 dB の計算で 19.4 %)。
# 東京都の順位 (46 位) と全国の割合は本編 8 章で明かすので、ここでは言わない。
# 計算の結果なので「聞こえません」「測った」とは言わない。地図に見えることだけを言う。
LINES: list[tuple[str, str, float]] = [
    ("gap", "東京は、寺が歩いて行ける所にあるのに、計算では、5人に1人にしか除夜の鐘が届きません。", 0.40),
    ("method", "全国6万6千の寺で、音の広がりを計算しました。", 0.40),
    ("kyoto_tokyo", "同じ縮尺で京都と並べると、東京の街には、鐘の届かない紫色が広く残ります。", 0.40),
    ("anomaly", "これが、大みそかの東京の異変です。", 0.35),
    ("question", "東京で鐘が届きにくいのは、なぜでしょうか。", 0.90),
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
    t_cur = 0.15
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

    def cut_end(key: str) -> float:
        return round(by_k[key]["start"] + by_k[key]["dur"] + 0.20, 3)

    c1_end, c2_end, c3_end = cut_end("gap"), cut_end("method"), cut_end("kyoto_tokyo")
    cuts = {
        "tokyo_gap": [0.0, c1_end],
        "japan_method": [c1_end, c2_end],
        "kyoto_vs_tokyo": [c2_end, c3_end],
        "question": [c3_end, total],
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
