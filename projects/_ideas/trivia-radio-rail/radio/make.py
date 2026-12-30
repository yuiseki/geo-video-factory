"""雑学の話を、ラジオのように聴ける音声にする。1 話 1 ファイルなので、並べ替えは ORDER を変えるだけ。

VOICEVOX の四国めたん「ノーマル」(ID 2) を使う。「ゆっくり」という声は無いので、話す速さと間の長さで作る。
使い方: python3 make.py kana (読みを見る) / python3 make.py (ふつうの速さで out/ に書き出す) / python3 make.py slow。組を選ぶなら python3 make.py normal opening
"""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import requests
from scipy.io import wavfile

HERE = Path(__file__).parent
API = os.getenv("VOICEVOX_URL", "http://localhost:50021")
RATE, SPEAKER = 24000, 2
SPEEDS = {"normal": (1.0, 1.0), "slow": (0.85, 1.4)}  # 話す速さ、間の倍率
GAP = 0.35  # セリフの間 (秒)
ALL = """
maibara hokuriku marunouchi kanmon ibaraki hottoyuda omagari nozoki aomori seikan
iwami goto nagoya9 yatomi ujiyamada shika-fumikiri kame shika-iron oshimizu nakayama
crossing birds shinjuku seibu chuo keisei joban hibiya yurikamome umishibaura
yokohama shinyoko sotetsu kosugi shinagawa omiya nozomi numazu hamamatsu hamanako
omori shiteguri incline sosui sakibashiri keihan yamazaki shinosaka ashiya inu
""".split()  # 本編の並び。となり合う話は、場所か言葉でつながる
ORDER = {"opening": ALL[:4], "all": ALL}  # 続けて聴く組


def load(text):
    out = {}
    for block in re.sub(r"^#.*\n", "", text, flags=re.M).strip().split("\n\n"):
        head, *rows = block.splitlines()
        slug, title = head.split(" ", 1)
        out[slug] = title, [float(r[1:-1]) if re.fullmatch(r"\([\d.]+\)", r) else r for r in rows]
    return out


def spoken(line):
    return re.sub(r"\{[^|{}]+\|([^{}]+)\}", r"\1", line)


def query(line):
    r = requests.post(f"{API}/audio_query", params=dict(speaker=SPEAKER, text=spoken(line)), timeout=45)
    r.raise_for_status()
    return r.json()


def silence(sec):
    return np.zeros(round(sec * RATE))


def voice(line, **settings):
    """1 行の声。同じ行と設定なら out/cache の声を使い、直した行だけを合成する。"""
    key = json.dumps([SPEAKER, spoken(line), settings], ensure_ascii=False, sort_keys=True)
    path = HERE / "out/cache" / (hashlib.sha256(key.encode()).hexdigest()[:16] + ".wav")
    if not path.exists():
        r = requests.post(f"{API}/synthesis", params=dict(speaker=SPEAKER), json=query(line) | settings, timeout=90)
        r.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        tmp.write_bytes(r.content)
        tmp.replace(path)
    rate, wav = wavfile.read(path)
    assert rate == RATE
    return wav / 32768


def story(rows, speed, stretch):
    parts = []
    for row in rows:
        if isinstance(row, float):
            parts.append(silence(row * stretch))
            continue
        wav = voice(row, speedScale=speed, pauseLengthScale=stretch ** 0.5, prePhonemeLength=0.05,
                    postPhonemeLength=0.1, outputSamplingRate=RATE, outputStereo=False)
        parts += [wav, silence(GAP * stretch)]
    return np.concatenate(parts)


def chime():
    """話の区切りの、小さく柔らかい 2 音。"""
    t = np.arange(round(1.6 * RATE)) / RATE
    tone = lambda f, at: np.where(t >= at, np.sin(2 * np.pi * f * (t - at)) * np.exp(-3.5 * (t - at)), 0) * np.clip((t - at) / 0.02, 0, 1)  # noqa: E731
    return np.concatenate([silence(0.7), 0.05 * (tone(523.25, 0) + tone(783.99, 0.25)), silence(0.4)])


def mp3(path, wav):
    pcm = (np.clip(wav, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "192k", str(path)],
                   input=pcm, check=True)


if __name__ == "__main__":
    stories = load((HERE / "stories.txt").read_text())
    if sys.argv[1:] == ["kana"]:
        for slug, (_, rows) in stories.items():
            print("##", slug)
            for r in rows:
                if isinstance(r, str):
                    print(query(r)["kana"])
        sys.exit()
    (HERE / "out").mkdir(exist_ok=True)
    name = (sys.argv[1:] or ["normal"])[0]
    speed, stretch = SPEEDS[name]
    for group in sys.argv[2:] or ORDER:
        order = ORDER[group]
        made = {s: story(stories[s][1], speed, stretch) for s in order}
        for i, s in enumerate(order, 1):
            mp3(HERE / f"out/{group}-{i}-{s}-{name}.mp3", made[s])
            print(name, s, f"{len(made[s]) / RATE:.1f} 秒", flush=True)
        joined = [x for s in order for x in (made[s], chime())][:-1]
        mp3(HERE / f"out/{group}-all-{name}.mp3", np.concatenate(joined))
