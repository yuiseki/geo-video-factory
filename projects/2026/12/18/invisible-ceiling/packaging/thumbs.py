"""サムネイルの 6 案 (../thumbs.md) を 1280x720 の JPG に合成する。下絵は scene.py の out/<view>.png (2560x1440)。

    python -I scene.py profile momochi net-west profile-flat core-fukuoka core-sendai plain   # 下絵 (GPU、1 枚 10～40 秒)
    python -I thumbs.py [A B ...]                                                            # ../thumbnails/candidates/<id>.jpg
実行: uv run --no-project --with pillow python -I thumbs.py   (ホストの規則: systemd-run で上限を掛ける)

守ること (thumbs.md):
- 答えの空港と航空法を出さない。滑走路と空港の建物は画面に入れない (scene.py の扇形と画角で外してある)。
- 色: 赤は天井の面と線、黄は天井に頭が触れた建物 (1 色 1 意味)。文字の強調の黄は「頭」にだけ使う。
- シリーズ「地理異変探索室」の印は、全案で右上の隅の札にそろえる (docs/plans/monetization.md の 20)。
- 主見出しは 2 行、大きな言葉だけ。小さな注釈を入れない。右下 (再生時間の札) を避ける。
"""
from __future__ import annotations
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
SRC = HERE / 'out'
OUT = HERE.parent / 'thumbnails' / 'candidates'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
W, H = 1280, 720
WHITE = (255, 255, 255)
YEL = (255, 214, 30)
RED = (238, 40, 40)


def base(name, crop=None):
    """下絵を読み、crop (左, 上, 右, 下; 2560x1440 の座標) で切って 1280x720 にする。"""
    im = Image.open(SRC / f'{name}.png').convert('RGB')
    if crop:
        im = im.crop(crop)
    return im.resize((W, H), Image.LANCZOS)


def shade(im, box, alpha=170, blur=50):
    g = Image.new('L', im.size, 0)
    ImageDraw.Draw(g).rectangle(box, fill=alpha)
    g = g.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), g)


def text(im, rows, size=96, x=44, y=40, dark=True):
    """rows = [[(文字, 色), ...], ...]。黒い太い縁取り。"""
    f = ImageFont.truetype(FONT, size, index=0)
    d = ImageDraw.Draw(im)
    widths = [sum(d.textlength(s, font=f) for s, _ in r) for r in rows]
    if dark:
        shade(im, (x - 30, y - 20, x + max(widths) + 30, y + len(rows) * size * 1.22 + 10), alpha=150, blur=40)
        d = ImageDraw.Draw(im)
    for row in rows:
        cx = x
        for s, col in row:
            d.text((cx, y), s, font=f, fill=col, stroke_width=max(6, size // 11), stroke_fill=(0, 0, 0))
            cx += d.textlength(s, font=f)
        y += int(size * 1.2)


def tag(im, s='地理異変探索室', size=34):
    """シリーズの札。右上の隅。"""
    f = ImageFont.truetype(FONT, size, index=0)
    d = ImageDraw.Draw(im)
    w = d.textlength(s, font=f)
    x1, y0 = W - 18, 18
    d.rectangle((x1 - w - 28, y0, x1, y0 + size + 22), fill=(16, 16, 20), outline=RED, width=4)
    d.text((x1 - w - 14, y0 + 6), s, font=f, fill=WHITE)


def label(im, s, cx, cy, size=64, col=WHITE):
    f = ImageFont.truetype(FONT, size, index=0)
    d = ImageDraw.Draw(im)
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, cy), s, font=f, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f'{name}.jpg'
    im.save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, 'KB')


def A():
    """断面: 西の扇形を距離で並べ直した街の頭と、赤い天井の線。"""
    im = base('profile', (0, 150, 2560, 1590))
    text(im, [[('ビルの', WHITE), ('頭', YEL), ('が', WHITE)], [('見えない線にそろう？', WHITE)]], size=92, y=420, x=40)
    tag(im)
    save(im, 'A-heads-on-a-line')


def B():
    """百道のタワー: 天井の下から見上げる。"""
    im = base('momochi', (160, 0, 2560, 1350))
    text(im, [[('タワーの', WHITE), ('頭', YEL), ('の上に', WHITE)], [('何がある？', WHITE)]], size=100, y=34)
    tag(im)
    save(im, 'B-above-the-towers')


def C():
    """西の半分の天井の網 (輪と放射の線)。"""
    im = base('net-west', (300, 260, 2560, 1531))
    text(im, [[('街の空に', WHITE)], [('見えない', WHITE), ('天井', RED), ('？', WHITE)]], size=112, y=40)
    tag(im)
    save(im, 'C-invisible-net')


def D():
    """博多駅の方位の断面: 平らな天井の下で止まる頭。"""
    im = base('profile-flat', (0, 100, 2560, 1540))
    text(im, [[('海抜54mで', WHITE)], [('ビルが止まる？', WHITE)]], size=104, y=40)
    tag(im)
    save(im, 'D-stop-at-54m')


def E():
    """同じ縮尺の福岡と仙台の都心 (中心から半径 2.6 km、地面からの高さ、5 倍)。上が福岡、下が仙台。"""
    im = Image.new('RGB', (W, H), (14, 22, 40))
    g = Image.new('RGB', (W, H))
    for y in range(H):   # 空のグラデーション (scene.py の背景と同じ色)
        t = y / H
        ImageDraw.Draw(g).line((0, y, W, y), fill=tuple(int(a * (1 - t) + b * t) for a, b in zip((42, 63, 102), (11, 20, 36))))
    im.paste(g)
    rows = (('core-fukuoka', '福岡', 236), ('core-sendai', '仙台', 478))
    for n, name, y in rows:
        src = Image.open(SRC / f'{n}.png').convert('RGB').crop((0, 812, 2560, 1308))   # 地面 (z=0) が下端
        src = src.resize((W, 248), Image.LANCZOS)
        mask = src.convert('L').point(lambda v: 255 if v > 70 else 0)                 # 建物だけを貼る
        im.paste(src, (0, y), mask)
        ImageDraw.Draw(im).line((0, y + 247, W, y + 247), fill=(120, 130, 160), width=3)
        label(im, name, 1150, y + 40, size=64)
    text(im, [[('同じ大都市なのに', WHITE)], [('ビルの', WHITE), ('頭', YEL), ('が違う？', WHITE)]], size=86, y=18, dark=False)
    tag(im)
    save(im, 'E-fukuoka-sendai')


def F():
    """何も足さない街。異変を探す案。"""
    im = base('plain', (0, 200, 2560, 1640))
    text(im, [[('この街の異変', WHITE)], [('わかる？', WHITE)]], size=118, y=40)
    tag(im)
    save(im, 'F-spot-the-anomaly')


ALL = dict(A=A, B=B, C=C, D=D, E=E, F=F)

if __name__ == '__main__':
    for k in (sys.argv[1:] or list(ALL)):
        ALL[k]()
