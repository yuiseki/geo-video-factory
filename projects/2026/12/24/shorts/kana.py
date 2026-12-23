"""全行の読みと、速さの補正の前の長さ (秒) を出す。4.8 秒を超えた分だけ早口になる。引数で stories.txt を替えられる。"""

from concurrent.futures import ThreadPoolExecutor
import os
import requests
from voices import every as stories

API = os.getenv("VOICEVOX_URL", "http://localhost:50021")


def ask(text):
    q = requests.post(API + "/audio_query", params=dict(speaker=52, text=text), timeout=45).json()
    n = 0
    for p in q["accent_phrases"]:
        for m in p["moras"] + ([p["pause_mora"]] if p["pause_mora"] else []):
            n += (m["consonant_length"] or 0) + m["vowel_length"]
    return q["kana"], n / 1.06 + 0.16


if __name__ == "__main__":
    rows = [(s, i, r[0]) for s, (_, rs) in stories.items() for i, r in enumerate(rs)]
    with ThreadPoolExecutor(4) as ex:
        for (s, i, _), (k, sec) in zip(rows, ex.map(ask, [r[2] for r in rows])):
            print(f"{s.split('/')[1]} {i} {sec:.1f}{' 早口' if sec > 5.4 else ''} {k}")
