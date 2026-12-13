"""Seconds each narration line takes in VOICEVOX, with the opening's narrator (speaker 52, speed 0.95), so a shot's
motion can be timed to its lines before the render: voice_times.seconds(["1つ目の理由は、銀座線です。", ...]).
Cached by text in out/voice-times.json."""
import io
import json
import urllib.parse
import urllib.request
import wave
from pathlib import Path

URL, SPEAKER, SPEED = "http://127.0.0.1:50021", 52, 0.95
CACHE = Path(__file__).parent / "out" / "voice-times.json"


def _one(text):
    q = urllib.request.urlopen(urllib.request.Request(
        f"{URL}/audio_query?speaker={SPEAKER}&text={urllib.parse.quote(text)}", method="POST")).read()
    query = json.loads(q); query["speedScale"] = SPEED
    wav = urllib.request.urlopen(urllib.request.Request(
        f"{URL}/synthesis?speaker={SPEAKER}", data=json.dumps(query).encode(), headers={"Content-Type": "application/json"})).read()
    w = wave.open(io.BytesIO(wav))
    return w.getnframes() / w.getframerate()


def seconds(texts):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    out = []
    for t in texts:
        if t not in cache:
            cache[t] = round(_one(t), 3)
        out.append(cache[t])
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    return out


def layout(lines, pad_start=0.3, pause=0.25):
    """Start and end of each line, as the renderer lays them: a line starts at its 'at' or after the one before."""
    secs = seconds([ln.get("speech", ln["text"]) for ln in lines])
    t, out = pad_start, []
    for ln, s in zip(lines, secs):
        start = max(t, ln.get("at", 0))
        out.append((start, start + s))
        t = start + s + pause
    return out
