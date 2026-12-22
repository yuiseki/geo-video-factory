"""書き出した動画から 2.5 秒おきに 12 コマを取り、作品ごとに 1 行の一覧を作る。引数: 出力先 作品..."""

import subprocess
import sys
from PIL import Image
from render import base, name, stories

out, *pick = sys.argv[1:]
rows = [s for s in stories if name(s) in pick]
W, H = 200, 356
sheet = Image.new("RGB", (12 * W, len(rows) * H))
for i, s in enumerate(rows):
    raw = subprocess.check_output([
        *("ffmpeg", "-v", "error", "-i", str(base / s / "video.mp4"), "-an"),
        *("-vf", f"select=not(mod(n-60\\,75)),scale={W}:{H}", "-fps_mode", "passthrough"),
        *("-f", "rawvideo", "-pix_fmt", "rgb24", "-")])
    one = W * H * 3
    for j in range(len(raw) // one):
        sheet.paste(Image.frombytes("RGB", (W, H), raw[j * one : (j + 1) * one]), (W * j, H * i))
sheet.save(out, quality=92)
