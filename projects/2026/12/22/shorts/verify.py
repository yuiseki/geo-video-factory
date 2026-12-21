from voices import stories

import numpy as np
from trial import order, features, estimate
from render import base
from pathlib import Path
import subprocess
import json
import re
from PIL import Image
import cv2

assert len(stories) == 10
for slug, (title, rows) in stories.items():
    assert len(rows) == 6 and all(len(row) == 3 for row in rows)
assert len(set(order)) == 10
X = np.array([list(map(int, features(s)["cell"])) for s in order])
assert (X.sum(0) == 5).all() and len(set(map(tuple, X))) == 8
assert (abs(np.arange(1, 11) @ X - 27.5) == 0.5).all()
assert np.linalg.matrix_rank(np.column_stack((np.ones(10), X))) == 4
assert estimate({})["history_hook"] is None
for k, key in enumerate(("history_hook", "transport", "terrain_opening")):
    dummy = {s: 3000 * int(features(s)[key]) for s in order}
    a = estimate(dummy)
    assert a[key]["mean"] > 0 and a[key]["probability_positive"] > 0.9
    assert all(
        v["raw_difference"] == 0 and v["interval90"][0] < 0 < v["interval90"][1]
        for name, v in a.items()
        if name != key
    )
sheet = Image.new("RGB", (960, 10 * 284))
for i, s in enumerate(order):
    p = base / s
    title, rows = stories[s]
    assert (p / "title.md").read_text().strip() == title
    assert "VOICEVOX:雀松朱司" in (p / "description.txt").read_text()
    if X[i, 0]:
        era = re.search("平安|江戸|昭和", title).group()
        assert era in rows[0][1]
    f = p / "video.mp4"
    assert f.read_bytes() == (Path("out") / s / "video.mp4").read_bytes()
    v, a = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", f]
        )
    )["streams"]
    assert (v["width"], v["height"], v["nb_frames"], v["r_frame_rate"]) == (
        1080,
        1920,
        "900",
        "30/1",
    )
    assert (a["codec_name"], a["sample_rate"], a["bit_rate"]) == (
        "mp3",
        "48000",
        "192000",
    )
    assert all(abs(float(w["duration"]) - 30) < 0.03 for w in [v, a])
    cap = cv2.VideoCapture(str(f), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 2])
    for n in range(900):
        assert cap.grab()
        if n in (0, 225, 375, 525, 675, 825):
            b = cap.retrieve()[1]
            sheet.paste(
                Image.fromarray(
                    cv2.resize(b, (160, 284), interpolation=cv2.INTER_AREA)[:, :, ::-1]
                ),
                (160 * (n // 150), 284 * i),
            )
    cap.release()
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", f, "-vn", "-f", "null", "-"],
        check=True,
    )
    print(s, "OK", flush=True)
sheet.save(base / "preview-2026-12-22.jpg", quality=94)
