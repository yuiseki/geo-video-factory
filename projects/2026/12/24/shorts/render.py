"""共通の枠と書き出し。場面の絵は christmas.py、railways.py、atlas.py、shinkansen.py の scene() が返す。"""

from functools import lru_cache
from pathlib import Path
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw
import narrator
from design import BG, ICE, MINT, WHITE, label
from voices import every as stories, stock

base = Path("../../../../_release/_shorts")
FPS = 30
LINE = 5 * FPS
TOTAL = 6 * LINE


def name(slug):
    return slug.split("/")[1]


AGAIN = ("snow-tunnel", "turn-north")
SHINKANSEN = ("kanmon", "longest-gap", "shortest-gap", "tokaido-gap", "tokyo-nagoya")


def module(slug):
    if slug in stock:
        import stock_scenes as m
    elif slug.split("/")[0] in ("old-roads", "rails", "borders"):
        import history as m
    elif name(slug) in AGAIN:
        import again as m
    elif name(slug) in SHINKANSEN:
        import shinkansen as m
    elif slug.split("/")[0] in ("white-christmas-odds", "santa-delivers-japan", "christmas-timezone"):
        import christmas as m
    elif slug.split("/")[0] in ("roads-to-the-moon", "east-west-lines", "centre-of-japan"):
        import atlas as m
    else:
        import railways as m
    return m


@lru_cache(10)
def card(slug, j):
    meta = module(slug).META[name(slug)]
    im = Image.new("RGB", (1080, 1920), BG)
    d = ImageDraw.Draw(im)
    label(d, 505, 106, meta["sub"], 45, MINT, 880)
    label(d, 510, 216, meta["head"], 81, WHITE, 930)
    for i, line in enumerate(stories[slug][1][j][1].split("|")):
        label(d, 500, 1465 + 109 * i, line, 75, WHITE if i == 0 else MINT, 894)
    label(d, 503, 1692, meta["credits"][j], 32, "#ceced5")
    label(d, 504, 1767, "地 理 動 画 工 場", 28, ICE)
    return im


def frame(slug, n):
    j, f = divmod(n, LINE)
    u = f / (LINE - 1)
    im = card(slug, j).copy()
    pic = module(slug).scene(name(slug), j, u)
    assert pic.size == (1080, 1080) and pic.mode == "RGB"
    im.paste(pic, (0, 296))
    ImageDraw.Draw(im).rectangle((0, 1376, 1080 * (n + 1) / TOTAL, 1383), MINT)
    return im


def render(slug):
    p = Path("out") / slug
    cmd = (
        "ffmpeg -loglevel error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24"
        f" -r {FPS} -i - -i {p}/mix.mp3 -vf format=yuv420p -c:v h264_nvenc -gpu 1"
        f" -preset p4 -cq 18 -b:v 0 -c:a copy -movflags +faststart {p}/video.mp4"
    ).split()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(TOTAL):
            proc.stdin.write(frame(slug, n).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    target = base / slug
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p / "video.mp4", target / "video.mp4")
    (target / "title.md").write_text(stories[slug][0] + "\n")
    (target / "description.txt").write_text(
        module(slug).META[name(slug)]["description"].strip()
        + f"\n{narrator.credit(p)}\n#地理 #Shorts\n"
    )
    print(slug, flush=True)


if __name__ == "__main__":
    for s in stories:
        if not sys.argv[1:] or name(s) in sys.argv[1:]:
            render(s)
