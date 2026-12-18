"""冒頭プロトタイプ用のナレーション合成 (VOICEVOX 四国めたん ノーマル・標準速度) と音声マスタリング。

ローカルで起動中の VOICEVOX Engine (127.0.0.1:50021) を使い、四国めたん「ノーマル」(ID=2)
の標準設定 (speedScale=1.0, pauseLengthScale=1.0) で全 7 セリフを合成する。
全セリフの /audio_query 読みカナを出力して検品し、`voice/timing.json`、
`narration_dry.wav`、およびチャンネル方針 (BGM・効果音なし、-14.0 LUFS) の
`audio_master.wav` を生成する。

Usage:
    python3 projects/_ideas/commonest-place-names/opening/narration.py
    python3 projects/_ideas/commonest-place-names/opening/narration.py --voice-only
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE_DIR = HERE / "voice"
VOICEVOX_URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPEAKER = 2               # 四国めたん（ノーマル）
SPEED = 1.0               # VOICEVOX 標準速度
PAUSE_LENGTH_SCALE = 1.0  # VOICEVOX 標準の間
SAMPLE_RATE = 48000

# 漢字・数字・地名の読み揺れ防止 (字幕表記 -> VOICEVOX 読み用表記)
RESPELL: list[tuple[str, str]] = [
    ("12万7832", "十二万七千八百三十二"),
    ("上位11位", "上位十一位"),
    ("「町」の読み", "「まち」の読み"),
    ("県境で", "けんざかいで"),
    ("「沢」", "「さわ」"),
    ("「谷」", "「たに」"),
    ("「新田」", "「しんでん」"),
    ("日本じゅう", "にほんじゅう"),
]

# (key, display_text, gap_after_sec) — 1 セリフ 42 字以内、標準速度 1.0 で約 42 秒
LINES: list[tuple[str, str, float]] = [
    ("anomaly", "日本の地図に、奇妙な異変があります。", 0.36),
    (
        "top_dots",
        "全国12万7832の住所を数えると、まったく同じ地名が日本じゅうに散らばっています。",
        0.46,
    ),
    (
        "myth_break",
        "日本一は「中村」でも「山田」でもなく、上位11位に山も川も一つもありません。",
        0.48,
    ),
    (
        "hokuriku",
        "さらに「町」の読みを地図に塗ると、石川は「マチ」、隣の福井は「チョウ」と県境で反転します。",
        0.46,
    ),
    (
        "sawa_tani",
        "東日本は「沢」、西日本は「谷」にくっきり分かれ、",
        0.20,
    ),
    (
        "shinden",
        "「新田」の付く地名は、西日本からほぼ消えてしまいます。",
        0.48,
    ),
    (
        "promise",
        "日本一多い地名は何か。あなたの町はマチかチョウか。全国のデータで確かめましょう。",
        1.10,
    ),
]


def find_ffmpeg() -> str:
    for cand in [
        shutil.which("ffmpeg"),
        "/opt/homebrew/bin/ffmpeg",
        "/usr/local/bin/ffmpeg",
        "/usr/bin/ffmpeg",
    ]:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found in PATH or /opt/homebrew/bin")


def respell(text: str) -> str:
    out = text
    for k, v in RESPELL:
        out = out.replace(k, v)
    return out


def phrase_starts(query: dict) -> list[list]:
    """Return [kana, sec] pairs for each accent phrase to sync visuals to words."""
    t = float(query.get("prePhonemeLength", 0.1))
    out: list[list] = []
    for ap in query.get("accent_phrases", []):
        kana_chunk = "".join(m.get("text", "") for m in ap.get("moras", []))
        out.append([kana_chunk, round(t / SPEED, 3)])
        for m in ap.get("moras", []):
            t += float(m.get("consonant_length") or 0.0) + float(m.get("vowel_length") or 0.0)
        if ap.get("pause_mora"):
            t += float(ap["pause_mora"].get("vowel_length") or 0.0) * PAUSE_LENGTH_SCALE
    return out


def synth_voicevox(text: str, out_wav: Path) -> tuple[str, list[list]]:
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
    phrases = phrase_starts(query)

    s_url = f"{VOICEVOX_URL}/synthesis?" + urllib.parse.urlencode({"speaker": SPEAKER})
    s_req = urllib.request.Request(
        s_url,
        data=json.dumps(query).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(s_req, timeout=60) as r:
        out_wav.write_bytes(r.read())
    return kana, phrases


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def trim_and_resample(ffmpeg: str, src: Path, dst: Path) -> float:
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error", "-i", str(src),
            "-af",
            "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
            "areverse,"
            "silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB,"
            "areverse,"
            f"aresample={SAMPLE_RATE}",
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
    t_cur = 0.35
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
    by_k = {r["key"]: r for r in records}
    t_c1_end = round(by_k["top_dots"]["start"] + by_k["top_dots"]["dur"] + 0.24, 3)
    t_c2_end = round(by_k["myth_break"]["start"] + by_k["myth_break"]["dur"] + 0.24, 3)
    t_c3_end = round(by_k["hokuriku"]["start"] + by_k["hokuriku"]["dur"] + 0.24, 3)
    t_c4_end = round(by_k["shinden"]["start"] + by_k["shinden"]["dur"] + 0.24, 3)
    cuts = {
        "top_dots": [0.0, t_c1_end],
        "myth_dossier": [t_c1_end, t_c2_end],
        "hokuriku_border": [t_c2_end, t_c3_end],
        "east_west_split": [t_c3_end, t_c4_end],
        "promise": [t_c4_end, total],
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
    (VOICE_DIR / "timing.json").write_text(
        json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    dry_wav = HERE / "narration_dry.wav"
    inputs, filters, labels = [], [], []
    for i, r in enumerate(records):
        inputs += ["-i", str(VOICE_DIR / r["wav"])]
        ms = int(round(r["start"] * 1000))
        filters.append(f"[{i}:a]adelay={ms}|{ms}[a{i}]")
        labels.append(f"[a{i}]")
    filters.append(
        f"{''.join(labels)}amix=inputs={len(records)}:normalize=0,apad=whole_dur={total}[out]"
    )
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

    # チャンネル方針: BGM・効果音なし（ナレーションのみ -14.0 LUFS マスタリング）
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
    print(f"MASTER_DONE (narration only): {master_wav} ({total:.2f}s)")


if __name__ == "__main__":
    main()
