"""冒頭プロトタイプ用のナレーション合成 (VOICEVOX 四国めたん ノーマル・標準速度) と音声マスタリング。

ローカル起動中の VOICEVOX Engine (127.0.0.1:50021) を使い、四国めたん「ノーマル」(ID=2)
の標準設定 (speed=1.0, pauseLengthScale=1.0) で全セリフを合成する。
全セリフの /audio_query 読みカナを出力確認し、`voice/timing.json`、`narration_dry.wav`、
およびチャンネル方針に沿った純粋ナレーションのみ・-14.0 LUFS の `audio_master.wav` を生成する。

Usage:
    python3 projects/_ideas/farthest-from-station/opening/narration.py
    python3 projects/_ideas/farthest-from-station/opening/narration.py --voice-only
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE_DIR = HERE / "voice"
VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER = 2  # 四国めたん（ノーマル）
SPEED = 1.0  # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0  # VOICEVOX 標準の間
SAMPLE_RATE = 48000

# 漢字・数字の読み揺れ防止（字幕表記 → VOICEVOX 入力）
RESPELL: list[tuple[str, str]] = [
    ("日本地図", "日本地図"),
    ("1キロ以内", "一キロ以内"),
    ("一つも無い", "ひとつもない"),
    ("494", "四百九十四"),
    ("10万人", "十万人"),
    ("何キロ", "なんキロ"),
    ("1万駅", "一万駅"),
    ("一番遠い", "いちばん遠い"),
]

# (key, display_text, gap_after_sec) — 全 10 セリフ（約 42 秒構成）
LINES: list[tuple[str, str, float]] = [
    ("anomaly", "日本の鉄道網に、異変があります。", 0.36),
    ("half", "日本人の半分は、駅から1キロ以内に住んでいます。", 0.34),
    ("red_void", "なのに、日本地図は真っ赤な空白だらけなのです。", 0.44),
    ("kanto_a", "山奥だけではありません。", 0.24),
    ("kanto_b", "東京のすぐ隣にも、駅がゼロの市がぽっかり空いています。", 0.46),
    ("cities_494", "駅が一つも無い市町村は、全国で494。", 0.36),
    ("over_100k", "人口10万人を超える都市まで、駅がゼロなのです。", 0.46),
    ("two_reasons", "かつての路線が消えた町、一度も鉄道が来なかった町。", 0.34),
    ("extreme", "そして、最寄り駅まで途方もなく遠い場所。", 0.48),
    ("promise", "あなたの家から最寄り駅まで何キロか。全国1万駅のデータで探ります。", 1.05),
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
    c1_end = round(by_k["red_void"]["start"] + by_k["red_void"]["dur"] + 0.22, 3)
    c2_end = round(by_k["kanto_b"]["start"] + by_k["kanto_b"]["dur"] + 0.22, 3)
    c3_end = round(by_k["over_100k"]["start"] + by_k["over_100k"]["dur"] + 0.22, 3)
    c4_end = round(by_k["extreme"]["start"] + by_k["extreme"]["dur"] + 0.24, 3)
    cuts = {
        "japan_scan": [0.0, c1_end],
        "kanto_voids": [c1_end, c2_end],
        "no_station_494": [c2_end, c3_end],
        "two_histories": [c3_end, c4_end],
        "promise": [c4_end, total],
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

    # チャンネル方針: 純粋ナレーションのみ（BGM・効果音なし）、-14.0 LUFS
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
