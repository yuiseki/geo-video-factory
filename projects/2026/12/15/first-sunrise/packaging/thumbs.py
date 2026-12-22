"""サムネイルの候補 6 案を thumbnails/candidates/ に描く (1280x720 の JPG と、並べた _small.png)。

  python3 packaging/thumbs.py        全部
  python3 packaging/thumbs.py A C    選んだ案だけ

案は 1 つずつ関数 (make_A など) に分けてある。言葉を替えるときは COPY、絵を替えるときはその関数だけを直す。
答え (南鳥島、富士山頂、犬吠埼) の名前、印、位置を目立たせる色は使わない。小さな注釈は書かない。
本編はこのファイルを読まない。素材は本編と同じ計算 (body/common.py) と NASA Blue Marble。
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
sys.path.insert(0, str(PROJ / 'body'))
import common as C  # noqa: E402

OUT = PROJ / 'thumbnails/candidates'
spec = importlib.util.spec_from_file_location('v5', C.ROOT / 'scripts/thumbnail_v5.py')
V5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V5)

COPY = {
    'A': ('初日の出は', 'どこが先'),
    'B': ('東の端が', '負ける朝'),
    'C': ('日本人の半分は', '何時に見る？'),
    'D': ('同じ元日', '２時間ちがう朝'),
    'E': ('この太陽', 'まだ昇ってない'),
    'F': ('この１分に', '何人が見る？'),
}
RED = (214, 40, 28)


def crop(im, box):
    return im.crop(box).resize((1280, 720), Image.LANCZOS)


def line(im, x, y, s, size, fill=(255, 255, 255), kind='serif', a='la'):
    """大きな言葉。輪郭ではなく、ぼかした影で背景から離す。"""
    f = C.font(size, kind)
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).text((x, y), s, font=f, fill=255, anchor=a, stroke_width=6)
    im.paste((14, 13, 18), (0, 0), sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.3))))
    ImageDraw.Draw(im).text((x, y), s, font=f, fill=fill, anchor=a)


def mark(im, x=88, y=632):
    V5.stamp(im, centre=(x, y), size=96)


def make_A():
    """調査記録: 紙の日本地図に、日の出の線を 10 分おきに引く。線が斜めなことだけを見せる。"""
    im = V5.paper(*COPY['A'])
    k, la, lo = 30.5, 35.6, 136.8
    m = C.SunMap(la, lo, k, 860, 372)
    land = m.land.crop((0, 0, 1280, 720))
    im.paste((92, 84, 74), (0, 0), land.point(lambda v: int(v * 0.85)))
    d = ImageDraw.Draw(im, 'RGBA')
    for i, t in enumerate(range(6 * 60 + 10, 7 * 60 + 41, 10)):
        p = [(x, y) for x, y in m.line(t, np.linspace(24.5, 46.5, 60)) if 470 < x < 1235 and 45 < y < 675]
        if len(p) > 1:
            d.line(p, fill=V5.RED, width=5)
    return im


def make_B():
    """異変観測: 斜めの日の出の線が日本に迫る地球。"""
    im = Image.new('RGB', (C.W, C.H), C.BG)
    g = C.Globe(33, 141, r=1500, cx=1330, cy=640)
    g.frame(im, C.subsolar(6 * 60 + 40), 1.35, 0.62)
    im = im.resize((1280, 720), Image.LANCZOS)
    line(im, 52, 150, COPY['B'][0], 128)
    line(im, 52, 306, COPY['B'][1], 128, (255, 96, 70))
    mark(im)
    return im


def make_C():
    """人の光: 夜明け前の日本に、人の住む場所だけが光る。日の出の線はまだ端にいる。"""
    m = C.SunMap(36.6, 135.4, 56, 1240, 520, people=True)
    im = m.frame(6 * 60 + 38).resize((1280, 720), Image.LANCZOS)
    line(im, 44, 60, COPY['C'][0], 104)
    line(im, 44, 188, COPY['C'][1], 128, (255, 96, 70))
    mark(im)
    return im


def make_D():
    """左右の比べ: 同じ時刻の海。片方は日が昇り、片方はまだ夜。場所の名前は書かない。"""
    im = Image.new('RGB', (1280, 720), C.BG)
    im.paste(C.sea(2.6, 640, 720, hz=0.66, r=104), (0, 0))
    im.paste(C.sea(-6.5, 640, 720, hz=0.66, r=104), (640, 0))
    ImageDraw.Draw(im).line((640, 0, 640, 720), fill=(247, 245, 242), width=8)
    line(im, 640, 40, COPY['D'][0], 104, a='ma')
    line(im, 640, 548, COPY['D'][1], 124, a='ma')
    return im


def make_E():
    """静かな違和感: 水平線に大きな太陽。言葉だけが、見えているものを否定する。"""
    im = C.sea(0.75, 1280, 720, hz=0.70, sx=0.66, r=210)
    line(im, 48, 48, COPY['E'][0], 118)
    line(im, 48, 190, COPY['E'][1], 126, (255, 255, 255))
    mark(im)
    return im


def make_F():
    """街の光が一斉に朱に変わる境目。関東の人口の点を大きく。"""
    m = C.SunMap(35.72, 139.55, 900, 1060, 560, people=True)
    im = m.frame(6 * 60 + 50.9).resize((1280, 720), Image.LANCZOS)
    line(im, 44, 60, COPY['F'][0], 124)
    line(im, 44, 212, COPY['F'][1], 124)
    mark(im)
    return im


NAMES = {'A': 'A-archive-slanted-lines', 'B': 'B-globe-slanted-dawn', 'C': 'C-half-of-japan', 'D': 'D-two-mornings', 'E': 'E-sun-not-risen', 'F': 'F-one-minute-crowd'}

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for k in sys.argv[1:] or NAMES:
        globals()[f'make_{k}']().convert('RGB').save(OUT / f'{NAMES[k]}.jpg', quality=93, subsampling=0)
    sheet = Image.new('RGB', (426 * 3, 240 * 2), C.BG)
    for i, n in enumerate(NAMES.values()):
        if (OUT / f'{n}.jpg').exists():
            sheet.paste(Image.open(OUT / f'{n}.jpg').resize((422, 237), Image.LANCZOS), (426 * (i % 3), 240 * (i // 3)))
    sheet.save(OUT / '_small.png')
