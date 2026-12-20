import json
import subprocess
from pathlib import Path

video = Path(__file__).parent / "out/fujimizaka.mp4"
streams = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", video]
    )
)["streams"]
v, a = streams
assert (v["width"], v["height"], v["r_frame_rate"], v["nb_frames"]) == (
    1080,
    1920,
    "30/1",
    "900",
)
assert v["codec_name"] == "h264" and a["codec_name"] == "mp3"
assert all(abs(float(s["duration"]) - 30) < 0.03 for s in streams)
assert abs(float(a["start_time"])) < 1 / 30
for name in ["fujimizaka", *range(9)]:
    path = video.with_name(f"{name}.mp3")
    assert (
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name",
                "-of",
                "csv=p=0",
                path,
            ]
        ).strip()
        == b"mp3"
    )
