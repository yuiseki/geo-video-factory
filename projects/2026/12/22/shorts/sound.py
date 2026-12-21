from pathlib import Path
import subprocess
import os

os.chdir(Path(__file__).parent)
out = Path("out")
out.mkdir(exist_ok=True)
rate = 24000


def mp3(path, samples, normalize=False):
    filters = ["-af", "loudnorm=I=-16:TP=-1.5:LRA=7"] if normalize else []
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "s16le",
            "-ar",
            str(rate),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            *filters,
            "-ar",
            "48000",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            path,
        ],
        input=samples.astype("<i2").tobytes(),
        check=True,
    )
