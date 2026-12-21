from voices import stories
from experiment import order, check
from pathlib import Path
import subprocess
import json

base = Path(__file__).resolve().parents[4] / "_release/_shorts"

check()
for slug in order:
    p = base / slug
    for f in ["title.md", "description.txt", "video.mp4"]:
        assert (p / f).stat().st_size > 0
    v, a = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", p / "video.mp4"]
        )
    )["streams"]
    assert (
        v["width"],
        v["height"],
        v["nb_frames"],
        v["r_frame_rate"],
        a["codec_name"],
    ) == (1080, 1920, "900", "30/1", "mp3")
    assert all(
        abs(float(s["duration"]) - 30) < 0.03 and abs(float(s["start_time"])) < 0.03
        for s in [v, a]
    )
    assert a["sample_rate"] == "48000" and int(a["bit_rate"]) == 192000
    assert "VOICEVOX:雀松朱司" in (p / "description.txt").read_text()
    assert (p / "video.mp4").read_bytes() == (
        Path(__file__).parent / "out" / slug / "video.mp4"
    ).read_bytes()
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            p / "video.mp4",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    print(slug, "OK")

for slug in order[-2:]:
    assert len(stories[slug][1]) == 6
    assert "抜粋" not in (base / slug / "description.txt").read_text()
