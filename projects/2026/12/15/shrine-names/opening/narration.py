"""冒頭プロトタイプ用のナレーション合成 (VOICEVOX 四国めたん ノーマル・標準速度) と音声マスタリング。

ローカルで起動中の VOICEVOX Engine (127.0.0.1:50021) を使い、四国めたん「ノーマル」(ID=2)
の標準設定 (speed=1.0, pauseLengthScale=1.0) で 7 セリフを合成する。
全セリフの /audio_query 読みカナとフレーズ開始時刻を出力・保存し、`voice/timing.json`、
`narration_dry.wav`、および -14 LUFS マスター音声 (`audio_master.wav`, BGM・SE なし) を生成する。

Usage:
    python3 projects/2026/12/15/shrine-names/opening/narration.py
    python3 projects/2026/12/15/shrine-names/opening/narration.py --voice-only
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
    ("日本一", "にっぽんいち"),
    ("八幡", "はちまん"),
    ("1位", "いちい"),
    ("3万社", "さんまんしゃ"),
    ("社の大きさ", "やしろのおおきさ"),
    ("神明", "しんめい"),
    ("祀られる", "まつられる"),
    ("初詣", "はつもうで"),
    ("何系", "なにけい"),
    ("8万", "はちまん"),
]

# (key, display_text, gap_after_sec)
# 結論の具体数字（30m2未満で4倍、150m2以上で2倍、7,817社、氷川95%等）は本編へ残す。
LINES: list[tuple[str, str, float]] = [
    ("anomaly", "日本の神社に、奇妙な異変があります。街角に並ぶ、お稲荷さんです。", 0.36),
    ("contradiction", "日本一多いのは、稲荷か、八幡か。実は公式の資料どうしで、1位が食い違っています。", 0.36),
    ("size_flip", "全国3万社の地図を、社の大きさで分けると、ある境目で1位が逆転します。", 0.42),
    ("territory", "さらに名前で都道府県を塗ると、列島にくっきり、神様の勢力図が現れます。", 0.32),
    ("regions", "西日本は八幡、九州北部は天神、東海は神明、関東は稲荷。", 0.44),
    ("saitama", "埼玉と東京では、川を挟んだだけで、祀られる神様が切り替わります。", 0.44),
    ("promise", "初詣の前に、あなたの地元の神社は何系か。全国8万を超えるデータで確かめましょう。", 1.05),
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
    t_cur = 0.40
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
    t_c1_end = round(by_k["anomaly"]["start"] + by_k["anomaly"]["dur"] + 0.18, 3)
    t_c2_end = round(by_k["size_flip"]["start"] + by_k["size_flip"]["dur"] + 0.22, 3)
    t_c3_end = round(by_k["regions"]["start"] + by_k["regions"]["dur"] + 0.22, 3)
    t_c4_end = round(by_k["saitama"]["start"] + by_k["saitama"]["dur"] + 0.22, 3)

    cuts = {
        "inari_anomaly": [0.0, t_c1_end],
        "size_reversal": [t_c1_end, t_c2_end],
        "pref_territory": [t_c2_end, t_c3_end],
        "saitama_river": [t_c3_end, t_c4_end],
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
