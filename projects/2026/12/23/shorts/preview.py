"""引数の作品を、台詞ごとに頭・中・尻の 3 コマで 1 枚に並べる (out/preview-<名前>.jpg)。"""

import sys
from PIL import Image
from render import LINE, frame, name, stories

pick = [s for s in stories if name(s) in sys.argv[1:]]
sheet = Image.new("RGB", (18 * 108, 192 * len(pick)))
for i, s in enumerate(pick):
    for j in range(6):
        for k, f in enumerate((4, LINE // 2, LINE - 5)):
            im = frame(s, j * LINE + f).resize((108, 192), Image.Resampling.LANCZOS)
            sheet.paste(im, (108 * (3 * j + k), 192 * i))
sheet.save(f"out/preview-{'-'.join(sys.argv[1:])[:60]}.jpg", quality=92)
