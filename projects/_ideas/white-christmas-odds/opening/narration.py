"""冒頭プロトタイプ用のナレーション合成 (VOICEVOX 四国めたん ノーマル・標準速度) と音声ミックス。

ローカルで起動中の VOICEVOX Engine (127.0.0.1:50021) を使い、四国めたん「ノーマル」(ID=2)
の標準設定 (speed=1.0, pauseLengthScale=1.0) で 7 セリフを合成する。
全セリフの /audio_query 読みカナを出力確認し、`voice/timing.json` と `narration_dry.wav`
を生成する。`--voice-only` を外すと微細 SE のみを合わせて（チャンネル方針により BGM なし）
-14 LUFS のマスター音声 (`audio_master.wav`) まで一気に生成する。

Usage:
    python3 projects/_ideas/white-christmas-odds/opening/narration.py
    python3 projects/_ideas/white-christmas-odds/opening/narration.py --voice-only
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
VOICE_DIR = HERE / "voice"
VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER = 2  # 四国めたん（ノーマル）
SPEED = 1.0  # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0  # VOICEVOX 標準の間
SAMPLE_RATE = 48000

# 漢字・数字の読み揺れ防止（字幕表記 → 読み）
# 注意: ひらがなの「は」は助詞「わ」と誤読されるため（例: ひゃくごじゅうわち）、漢数字・漢字表記を使う
RESPELL: list[tuple[str, str]] = [
    ("12月25日", "十二月二十五日"),
    ("日本地図", "日本地図"),
    ("115年", "百十五年"),
    ("136年間", "百三十六年間"),
    ("158地点", "百五十八地点"),
    ("65年間", "六十五年間"),
    ("聖夜", "せいや"),
    ("何パーセント", "なんパーセント"),
]

# (key, display_text, gap_after_sec) — VOICEVOX 標準速度で聞き取りやすい簡潔な 7 セリフ
LINES: list[tuple[str, str, float]] = [
    ("anomaly", "12月25日、クリスマスの日本地図に異変が起きます。", 0.38),
    ("flip", "ホワイトクリスマスの定義を一つ変えるだけで、列島の白さが消えます。", 0.45),
    ("fukuoka", "しかも雪が降る確率は、北の東京より南の福岡のほうが高いのです。", 0.42),
    ("tokyo_sapporo", "東京の積雪は115年でたった1回。いっぽう札幌は、136年間、毎年です。", 0.45),
    ("population", "気象庁158地点を人口に重ねると、日本人の大半は白い聖夜を見ません。", 0.42),
    ("trend", "さらに、温暖化が進んだはずの65年間で、聖夜の積雪は減っていません。", 0.45),
    ("promise", "あなたの街の確率は何パーセントか。クリスマスの異変を、データで確かめましょう。", 1.05),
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


def synth_voicevox(text: str, out_wav: Path) -> str:
    q_url = f"{VOICEVOX_URL}/audio_query?" + urllib.parse.urlencode(
        {"text": respell(text), "speaker": SPEAKER}
    )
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

    s_url = f"{VOICEVOX_URL}/synthesis?" + urllib.parse.urlencode({"speaker": SPEAKER})
    s_req = urllib.request.Request(
        s_url,
        data=json.dumps(query).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(s_req, timeout=60) as r:
        out_wav.write_bytes(r.read())
    return kana


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def trim_and_resample(ffmpeg: str, src: Path, dst: Path) -> float:
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error", "-i", str(src),
            "-af", "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB,areverse,aresample=48000",
            "-ac", "1", "-ar", str(SAMPLE_RATE), str(dst),
        ],
        check=True,
    )
    return wav_duration(dst)


def synthesize_se_track(out_wav: Path, total: float, by_k: dict[str, dict], cuts: dict[str, list[float]]) -> None:
    """画面変化に同期する控えめなテレメトリ SE トラックを合成する。"""
    import numpy as np

    n = int(round(total * SAMPLE_RATE))
    buf = np.zeros((n, 2), dtype=np.float32)

    def add_tone(t0: float, dur: float, f0: float, f1: float, amp: float, pan: float = 0.0) -> None:
        i0 = max(0, int(round(t0 * SAMPLE_RATE)))
        ln = int(round(dur * SAMPLE_RATE))
        i1 = min(n, i0 + ln)
        if i1 <= i0:
            return
        t = np.arange(i1 - i0, dtype=np.float32) / SAMPLE_RATE
        u = t / max(dur, 1e-6)
        phase = 2.0 * math.pi * (f0 * t + 0.5 * (f1 - f0) * t * u)
        env = np.sin(math.pi * np.clip(u, 0.0, 1.0)) ** 1.3 * np.exp(-3.2 * u)
        sig = np.sin(phase) * env * amp
        buf[i0:i1, 0] += sig * math.sqrt(0.5 * (1.0 - pan))
        buf[i0:i1, 1] += sig * math.sqrt(0.5 * (1.0 + pan))

    add_tone(by_k["anomaly"]["start"] + 1.85, 0.32, 130.0, 58.0, 0.24)
    sweep_t = by_k["flip"]["start"] + 1.55
    add_tone(sweep_t, 1.80, 260.0, 520.0, 0.08)
    add_tone(sweep_t + 1.85, 0.25, 493.88, 392.0, 0.14)
    add_tone(by_k["fukuoka"]["start"] + 2.05, 0.28, 740.0, 740.0, 0.12, pan=-0.25)
    add_tone(by_k["fukuoka"]["start"] + 3.15, 0.26, 987.77, 987.77, 0.10)
    add_tone(cuts["tokyo_vs_sapporo"][0] + 0.05, 0.25, 165.0, 110.0, 0.15, pan=-0.3)
    add_tone(by_k["tokyo_sapporo"]["start"] + 2.95, 0.35, 392.0, 587.33, 0.12, pan=0.3)
    add_tone(by_k["population"]["start"] + 3.25, 0.22, 220.0, 95.0, 0.18)
    add_tone(by_k["trend"]["start"] + 3.60, 0.35, 587.33, 740.0, 0.13, pan=0.15)
    c5_a = cuts["promise"][0]
    for idx in range(8):
        add_tone(c5_a + 0.20 + idx * 0.22, 0.14, 740.0 + idx * 45.0, 740.0 + idx * 45.0, 0.05)
    add_tone(by_k["promise"]["start"] + 2.35, 0.55, 196.0, 98.0, 0.20)

    pcm16 = (np.clip(buf, -0.95, 0.95) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm16.tobytes())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice-only", action="store_true", help="VOICEVOX 合成と timing.json / narration_dry.wav のみ生成")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    t_cur = 0.40
    records = []
    for idx, (key, text, gap) in enumerate(LINES, 1):
        raw = VOICE_DIR / f"{idx:02d}_{key}_raw.wav"
        clean = VOICE_DIR / f"{idx:02d}_{key}_48k.wav"
        kana = synth_voicevox(text, raw)
        dur = trim_and_resample(ffmpeg, raw, clean)
        print(f"[{idx:02d}_{key}] {dur:.2f}s | {text}")
        print(f"    kana: {kana}")
        records.append({
            "key": key,
            "text": text,
            "kana": kana,
            "wav": clean.name,
            "start": round(t_cur, 3),
            "dur": round(dur, 3),
        })
        t_cur += dur + gap

    total = round(t_cur, 3)
    by_k = {r["key"]: r for r in records}
    cuts = {
        "flip_map": [0.0, round(by_k["flip"]["start"] + by_k["flip"]["dur"] + 0.22, 3)],
        "fukuoka_inversion": [
            round(by_k["flip"]["start"] + by_k["flip"]["dur"] + 0.22, 3),
            round(by_k["fukuoka"]["start"] + by_k["fukuoka"]["dur"] + 0.20, 3),
        ],
        "tokyo_vs_sapporo": [
            round(by_k["fukuoka"]["start"] + by_k["fukuoka"]["dur"] + 0.20, 3),
            round(by_k["tokyo_sapporo"]["start"] + by_k["tokyo_sapporo"]["dur"] + 0.22, 3),
        ],
        "population_trend": [
            round(by_k["tokyo_sapporo"]["start"] + by_k["tokyo_sapporo"]["dur"] + 0.22, 3),
            round(by_k["trend"]["start"] + by_k["trend"]["dur"] + 0.22, 3),
        ],
        "promise": [
            round(by_k["trend"]["start"] + by_k["trend"]["dur"] + 0.22, 3),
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

    dry_wav = HERE / "narration_dry.wav"
    inputs, filters, labels = [], [], []
    for i, r in enumerate(records):
        inputs += ["-i", str(VOICE_DIR / r["wav"])]
        ms = int(round(r["start"] * 1000))
        filters.append(f"[{i}:a]adelay={ms}|{ms}[a{i}]")
        labels.append(f"[a{i}]")
    filters.append(f"{''.join(labels)}amix=inputs={len(records)}:normalize=0,apad=whole_dur={total}[out]")
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters),
         "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "1", str(dry_wav)],
        check=True,
    )
    print(f"DRY_DONE: {dry_wav} ({total:.2f}s, VOICEVOX speaker={SPEAKER}, speed={SPEED})")
    if args.voice_only:
        return

    se_wav = HERE / "se_track.wav"
    synthesize_se_track(se_wav, total, by_k, cuts)

    # チャンネル方針: BGM はつけない（ナレーション＋控えめな SE のみ）
    master_wav = HERE / "audio_master.wav"
    fc = (
        "[0:a]pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[v_main];"
        "[1:a]volume=-6dB[se_lvl];"
        "[v_main][se_lvl]amix=inputs=2:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[out]"
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(dry_wav), "-i", str(se_wav),
         "-filter_complex", fc, "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "2", str(master_wav)],
        check=True,
    )
    print(f"DONE (no BGM): {master_wav} ({total:.2f}s, VOICEVOX speaker={SPEAKER}, speed={SPEED})")


if __name__ == "__main__":
    main()
