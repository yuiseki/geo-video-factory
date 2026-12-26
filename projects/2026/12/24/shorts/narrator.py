"""Shorts の声。決まりは docs/channels/geo-video-factory/README.md の「声」。

声は VOICEVOX の四国めたん「ノーマル」、速さは 1.0。5 秒の枠に入らない行は、早口にせずに止めて、台詞を縮めてもらう。
音声の隣に、台詞 (says.json) と声の名前 (voice.txt) を残す。voice.txt の無い音声は、2026-12-26 より前の雀松朱司。
"""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import os
import numpy as np
import requests
from scipy.io import wavfile

API = os.getenv("VOICEVOX_URL", "http://localhost:50021")
NAME, STYLE, SPEED = "四国めたん", 2, 1.0
BEFORE = "雀松朱司"
RATE = 24000
SLOT = 5  # 1 行の枠 (秒)
LIMIT = 4.88  # 1 行の音声の上限 (秒)。前後の無音を含む
SAFE = 4.7  # 読みの問い合わせから見積もる長さの上限。実際の音声は、見積もりより 0.15 秒ほど長いことがある
EDGE = 0.08  # 前後の無音 (秒)


def ask(text):
    """読みの問い合わせと、話す長さ (秒)。"""
    r = requests.post(API + "/audio_query", params=dict(speaker=STYLE, text=text), timeout=90)
    r.raise_for_status()
    q = r.json()
    q.update(speedScale=SPEED, prePhonemeLength=EDGE, postPhonemeLength=EDGE)
    n = sum((m["consonant_length"] or 0) + m["vowel_length"]
            for p in q["accent_phrases"] for m in p["moras"] + ([p["pause_mora"]] if p["pause_mora"] else []))
    return q, n / SPEED + 2 * EDGE


def speak(text):
    q, _ = ask(text)
    r = requests.post(API + "/synthesis", params=dict(speaker=STYLE), json=q, timeout=120)
    r.raise_for_status()
    rate, y = wavfile.read(BytesIO(r.content))
    assert rate == RATE
    return y


def speak_all(says):
    clips = [speak(s) for s in says]
    long = [f"{i} {len(y) / RATE:.2f} 秒: {s}" for i, (s, y) in enumerate(zip(says, clips)) if len(y) >= LIMIT * RATE]
    if long:
        raise ValueError(f"台詞が長い。{LIMIT} 秒より短くなるように台詞を縮める (速さは変えない)\n  " + "\n  ".join(long))
    return clips


def mix(clips):
    """行ごとの音声を 5 秒ずつに置き、各行の頭に小さな音を足す。"""
    out = np.zeros(len(clips) * SLOT * RATE)
    x = np.arange(RATE * 2) / RATE
    for i, (y, key) in enumerate(zip(clips, [0, 7, 5, 9, 7, 12])):
        s = i * SLOT * RATE
        out[s : s + len(y)] = y / 32768
        out[s : s + len(x)] += 0.022 * np.sin(2 * np.pi * 220 * 2 ** (key / 12) * x) * np.exp(-3 * x) * np.minimum(1, x * 80)
    return out * 29000 / max(abs(out))


def record(folder, says):
    (folder / "voice.txt").write_text(NAME + "\n")
    (folder / "says.json").write_text(json.dumps(says, ensure_ascii=False))


def used(folder):
    """その音声の声の名前と台詞。台詞の記録が無ければ None。"""
    v, s = folder / "voice.txt", folder / "says.json"
    return v.read_text().strip() if v.exists() else BEFORE, json.loads(s.read_text()) if s.exists() else None


def credit(folder):
    """概要欄に書く声の行。"""
    return "声　VOICEVOX:" + used(folder)[0]


def readings(rows):
    """(名前, 番号, 台詞) の全行の読みと長さ。枠に入らない行に印を付ける。"""
    with ThreadPoolExecutor(4) as ex:
        for (name, i, say), (q, sec) in zip(rows, ex.map(ask, [r[2] for r in rows])):
            print(f"{name} {i} {sec:.1f}{f' 長い ({SAFE} 秒より短くなるまで台詞を縮める)' if sec >= SAFE else ''}\n    {say}\n    {q['kana']}")
