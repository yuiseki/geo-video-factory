"""12/20と12/21のv5。各作品の本編用3Dレンダーと既存の地図投影を利用。"""

import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
DAY = ROOT / "projects/2026/12/16"
FLAT = DAY / "tokyo-flat-or-tall"
SKY = DAY / "skytree-shadow"
SIZE = (1280, 720)
INK = "#221f1a"
RED = "#b52219"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
SANS = SERIF.replace("Serif", "Sans")
LANCZOS = Image.Resampling.LANCZOS


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


stamp = module(
    ROOT / ".agents/skills/geo-video-thumbnail/assets/ihen_stamp.py"
).paste_direct_hanko


def text(im, x, y, s, size, fill=INK, font=SERIF, vertical=False):
    f = ImageFont.truetype(font, size)
    d = ImageDraw.Draw(im)
    if vertical:
        for i, c in enumerate(s):
            d.text((x, y + i * size), c, fill, f, anchor="mt")
    else:
        d.text((x, y), s, fill, f, anchor="lt")


def paper(first, second):
    noise = np.random.default_rng(20).normal(0, 4, (720, 1280, 1))
    im = Image.fromarray((noise + [239, 231, 211]).astype("uint8"))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, 1280, 54):
        d.line((i, 0, i, 720), (96, 74, 44, 24))
        d.line((0, i, 1280, i), (96, 74, 44, 24))
    d.rectangle((19, 19, 1260, 700), outline=INK, width=2)
    text(im, 50, 49, "地理異変探索室", 32, font=SANS)
    d.line((50, 97, 420, 97), INK, 2)
    text(im, 353, 128, first, 100, vertical=True)
    text(im, 215, 125, second, 129, RED, vertical=True)
    stamp(im, centre=(87, 593), size=102, color=(181, 37, 26))
    return im


def fade(im, dark=True):
    x = np.arange(1280)[None, :]
    y = np.arange(720)[:, None]
    opacity = (
        (x - 342 + y * 0.11) / 490
        if dark
        else np.broadcast_to((y - 151) / 134, (720, 1280))
    )
    mask = Image.fromarray((np.clip(opacity, 0.05, 1) * 255).astype("uint8"))
    bg = Image.new("RGB", SIZE, "#191918" if dark else "#fbfaf4")
    return Image.composite(im, bg, mask)


def bright(im, subject):
    im = fade(im, False)
    stamp(im, centre=(75, 51), size=68)
    text(im, 133, 36, "地理異変探索室　／　" + subject, 33, font=SANS)
    return im


def flat():
    maps = module(FLAT / "packaging/thumbs.py")
    a = paper("東京の街を", "平屋に")
    d = ImageDraw.Draw(a)
    for i, (idx, caption) in enumerate([(0, "西新宿"), (498, "１階建てに")]):
        frame = Image.open(FLAT / f"opening/out/sink/frames/{idx:05d}.jpg")
        y = 44 + 327 * i
        a.paste(
            ImageOps.fit(frame, (774, 304), LANCZOS, centering=(0.5, 0.65)), (458, y)
        )
        d.rectangle((458, y, 1231, y + 303), outline=INK, width=2)
        d.rectangle((458, y, 655, y + 53), fill=INK)
        text(a, 474, y + 10, caption, 32, "white", SANS)
    photo = maps.frame("kanto")
    wards = maps.wards_mask(maps.VIEWS["kanto"])
    photo.paste("#fffcf0", (0, 0), wards.point(lambda x: int(0.63 * x)))
    photo.paste(
        "white",
        (0, 0),
        wards.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(9)),
    )
    # 皇居からの波紋は方向を示す模式図。計算結果の半径は描かない。
    cx, cy = maps.to_px(maps.VIEWS["kanto"], *maps.PALACE)
    for r in (264, 358, 452, 546):
        ImageDraw.Draw(photo, "RGBA").ellipse(
            (cx - r, cy - r, cx + r, cy + r), outline=(240, 253, 255, 155), width=4
        )
    b = fade(photo.crop((0, 110, 1408, 902)).resize(SIZE, LANCZOS))
    text(b, 49, 48, "地理異変探索室　／　東京23区", 30, "white", SANS)
    text(b, 40, 169, "平屋の東京", 121, "white")
    text(b, 42, 329, "どこまで", 109, "white")
    text(b, 42, 450, "広がる？", 110, "#ff6550")
    stamp(b, centre=(96, 637), size=90, color=(243, 63, 47))
    c = bright(maps.finish(maps.frame("shinjuku")), "西新宿")
    text(c, 42, 99, "この街が", 124, font=SANS)
    text(c, 540, 93, "１階建て", 134, RED, SANS)
    text(c, 1080, 111, "に？", 99, font=SANS)
    return a, b, c


def sky():
    opening = module(SKY / "opening/compose.py")
    layers = opening.Layers3D
    base = SKY / "opening/out"
    day = layers(base / "sun3d_day", base / "work/sun_day.json")
    morning = layers(base / "sun3d_b", base / "work/sun.json")
    a = paper("冬至の影は", "どこまで")
    scene = day.at(9 * 60).crop((178, 28, 1260, 905)).resize((774, 627), LANCZOS)
    a.paste(scene, (458, 46))
    d = ImageDraw.Draw(a)
    d.rectangle((458, 46, 1231, 672), outline=INK, width=2)
    d.rectangle((458, 46, 936, 108), fill=INK)
    text(a, 474, 58, "東京スカイツリー　朝９時", 35, "white", SANS)
    b = fade(morning.at(458).crop((89, 300, 1369, 1020)))
    text(b, 50, 53, "地理異変探索室　／　冬至", 32, "white", SANS)
    text(b, 43, 163, "スカイツリーの", 83, "white")
    text(b, 43, 271, "影が途中で", 113, "white")
    text(b, 40, 400, "消える？", 132, "#ff6550")
    stamp(b, centre=(105, 625), size=108, color=(243, 63, 47))
    # 黒い影の実測範囲とは区別し、計算上の先端位置を示す。
    kanto = opening.Kanto()
    bg, project, _ = kanto.view((139.66, 35.855), 68)
    c = bright(bg.resize(SIZE, LANCZOS), "スカイツリー　計算上の影")
    start, end, tower = [
        np.array(project(*p)) * 2 / 3
        for p in (kanto.tip(415), kanto.tip(421), opening.SKYTREE)
    ]
    d = ImageDraw.Draw(c)
    d.line([tuple(start), tuple(tower)], fill="white", width=5)
    unit = (end - start) / np.linalg.norm(end - start)
    normal = np.array([-unit[1], unit[0]])
    for color, width in (("white", 28), ("#e72e21", 18)):
        d.line([tuple(start), tuple(end - 30 * unit)], fill=color, width=width)
        d.polygon(
            [
                tuple(end + unit * (width - 18)),
                tuple(end - 64 * unit + normal * (width + 11)),
                tuple(end - 64 * unit - normal * (width + 11)),
            ],
            fill=color,
        )
    for pt, clock in [(start, "6:55"), (end, "7:01")]:
        x, y = pt
        d.text(
            (x - 12, y + 22),
            clock,
            anchor="mt",
            font=ImageFont.truetype(SANS, 59),
            fill="white",
            stroke_width=5,
            stroke_fill=INK,
        )
    x, y = tower
    model = Image.open(SKY / "body/data/model_turntable/frame_0000.png").convert("RGBA")
    model = model.crop(model.getbbox())
    model.thumbnail((230, 369), LANCZOS)
    pos = (int(x - model.width / 2), int(y - model.height))
    halo = model.getchannel("A").filter(ImageFilter.MaxFilter(9))
    c.paste("white", (*pos, pos[0] + model.width, pos[1] + model.height), halo)
    c.paste(model, pos, model)
    text(c, 36, 108, "影の先が", 110, font=SANS)
    text(c, 486, 94, "新幹線", 135, RED, SANS)
    text(c, 895, 106, "並み？", 117, font=SANS)
    return a, b, c


def render(root):
    for date, episode, make in ((20, FLAT, flat), (21, SKY, sky)):
        out = root / f"2026-12-{date}-{episode.name}/thumbnails/v5"
        out.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGB", (1152, 216))
        for i, (name, im) in enumerate(
            zip(("1-archive", "2-observation", "3-mystery"), make(), strict=True)
        ):
            path = out / (name + ".jpg")
            im.save(path, quality=94, subsampling=0)
            with Image.open(path) as saved:
                sheet.paste(saved.resize((384, 216), LANCZOS), (384 * i, 0))
        sheet.save(out / "preview.png")


if __name__ == "__main__":
    render(ROOT / "projects/_release/2026-12")
