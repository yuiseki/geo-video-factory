"""compare_asr.py <fragments.json> <asr.jsonl> <out.json>

Compares what each fragment was meant to say with what the transcription heard. Both are turned into kana with
VOICEVOX's own reader (audio_query's `kana`), so that 1020年 and 一〇二〇年, or 一本 and 1本, compare equal. Fragments
whose kana differ are listed with both texts and the differing spans; a person decides which are misreadings.
"""
import difflib
import json
import os
import re
import sys
import urllib.parse
import urllib.request

URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")


def kana(text: str) -> str:
    q = urllib.request.urlopen(urllib.request.Request(
        f"{URL}/audio_query?speaker=52&text={urllib.parse.quote(text)}", method="POST"), timeout=60)
    k = json.load(q).get("kana", "")
    return re.sub(r"[^ァ-ヴー]", "", k)


def main(argv):
    frags = {f["id"]: f for f in json.load(open(argv[0], encoding="utf-8"))}
    heard = {}
    for line in open(argv[1], encoding="utf-8"):
        line = line.strip()
        if line.startswith("{"):
            d = json.loads(line)
            heard[re.search(r"frag_(\d+)", d["file"]).group(1)] = d.get("text", "")
    out = []
    for fid, f in sorted(frags.items()):
        if fid not in heard:
            continue
        a, b = kana(f["synth"]), kana(heard[fid])
        ratio = difflib.SequenceMatcher(None, a, b).ratio()
        diffs = [(a[i1:i2], b[j1:j2]) for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if op != "equal"]
        out.append({"id": fid, "ratio": round(ratio, 3), "text": f["text"], "synth": f["synth"], "heard": heard[fid], "diffs": diffs})
    json.dump(out, open(argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = [o for o in out if o["diffs"]]
    print(f"{len(out)} compared, {len(bad)} with kana differences")
    for o in bad:
        print(f"{o['id']} {o['ratio']} | {o['text']}\n    heard: {o['heard']}\n    diff: {o['diffs']}")


if __name__ == "__main__":
    main(sys.argv[1:])
