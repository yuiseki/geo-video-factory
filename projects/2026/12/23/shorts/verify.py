"""公開準備先の動画を検査する。引数で作品を限定できる。"""

import json
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
from render import base, name, stories, module, uses_3d

LIMIT = 40  # 全角の題の上限


def check(s):
    p = base / s
    f = p / "video.mp4"
    assert (p / "title.md").read_text().strip() == stories[s][0]
    assert len(stories[s][0]) <= LIMIT
    text = (p / "description.txt").read_text()
    assert "VOICEVOX:雀松朱司" in text
    if any(uses_3d(s, j) for j in range(6)):
        assert "PLATEAU" in text and "推定" in text, s
    assert len(module(s).META[name(s)]["credits"]) == 6
    v, a = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", f]
        )
    )["streams"]
    assert (v["codec_name"], v["width"], v["height"]) == ("h264", 1080, 1920)
    assert (v["nb_frames"], v["r_frame_rate"]) == ("900", "30/1")
    assert (a["codec_name"], a["sample_rate"], a["bit_rate"]) == (
        "mp3",
        "48000",
        "192000",
    )
    assert all(abs(float(w["duration"]) - 30) < 0.03 for w in (v, a))
    cap = cv2.VideoCapture(str(f))
    prev, still, diffs = None, 0, []
    for n in range(900):
        ok, b = cap.read()
        assert ok, (s, n)
        g = cv2.resize(b[296:1376], (135, 135), interpolation=cv2.INTER_AREA)
        assert g.std() > 4, (s, n, "画が真っ暗か単色")
        if prev is not None:
            diffs.append(np.abs(g.astype(int) - prev).mean())
        prev = g.astype(int)
    d = np.array(diffs)
    run = best = 0
    for x in d < 0.004:
        run = run + 1 if x else 0
        best = max(best, run)
    assert best < 45, (s, best, "1.5 秒以上止まっている")
    print(s, "OK", "動きの平均", round(float(d.mean()), 2), flush=True)


if __name__ == "__main__":
    for s in stories:
        if not sys.argv[1:] or name(s) in sys.argv[1:]:
            check(s)
