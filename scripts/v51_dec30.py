"""12月30日 除夜の鐘の回の v5.1 サムネイル 3 案。地図の計算と投影は v5_dec30.py から借りる。

鐘が届く所は屋外の計算の値で、実測ではない。1 枚目は鐘が 5 m で 90 dB の場合 (真ん中の値)、
2 枚目は 95 dB の場合 (幅の広い側)。値は joya_stats.json の reach_m。
朱は冒頭の地図と同じく「届く所」。2 枚目の街は、先に v51_dec30_city.py (Blender) で描いておく。
"""

import json

import numpy as np
import thumbnail_v51 as v51
import v5_dec30 as v5
from PIL import Image, ImageColor, ImageDraw, ImageEnhance, ImageFilter

SLUG = "2026-12-30-joya-no-kane"


def land(view):
    """陸の形。水面調査区を除いた都道府県の輪郭 (trial/09_export_render_cache.py) から作る。"""
    mask = Image.new("L", view.size)
    d = ImageDraw.Draw(mask)
    for pref in json.loads((v5.CACHE / "joya_jp_hi.json").read_text(encoding="utf-8")):
        for poly in pref["geom"]["coordinates"]:
            ring = np.asarray(poly[0])
            d.polygon(list(zip(*(a.tolist() for a in view.xy(ring[:, 0], ring[:, 1])))), fill=255)
    return mask


def archive():
    """関東で、計算で鐘が届く所の割合が高いほど朱を濃くする。見せたい物は、東京のまわりの色の抜けた所。"""
    view = v5.View((800, 668), 139.72, 35.74, 1.5)
    grid = view.reach()
    share = np.clip((view.share(grid, 2.2) - 0.25) / 0.6, 0, 1)[..., None]
    pale, red = np.array([252, 249, 238]), np.array([214, 62, 38])
    shade = Image.fromarray((pale + (red - pale) * share).astype("uint8"))
    # 人の住むマスがまわりの 4 割より少ない山や林は、届く、届かないのどちらの色も塗らない。
    settled = Image.fromarray(((grid > 0) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(22))
    ground = Image.new("RGB", view.size, "#a9bda0")
    ground.paste(shade, (0, 0), settled.point(lambda v: min(255, max(0, (v - 90) * 8))))
    figure = Image.new("RGB", view.size, "#8fb3ba")
    figure.paste(ground, (0, 0), land(view))
    im = v51.paper("除夜の鐘", "届く街は", view.shrink(figure), seal=(532, 512))
    x, y = view.xy(139.767, 35.681)
    v51.label(im, 454 + float(x) / v5.SCALE - 40, 26 + float(y) / v5.SCALE - 20, "東京", 92)
    return im


# 2 枚目の街。v51_dec30_city.py が、下の指定で建物を描いて層に分けて保存した物を使う。
CITY = v5.CACHE / "joya_night_city.npz"
TEMPLE = (139.77781, 35.69054)  # 円の中心。joya_gsi_temples.npz の寺の 1 つ。人口密度は 1 km2 に約 13,600 人
CAMERA = (71, 31, 2520)  # 円の中心から見たカメラの方位 (度)、見下ろす角度 (度)、距離 (m)
SPOT = (1050, 490)  # 円の中心を置く画面の位置 (px)
# 都心のビル街 (1 km2 に 10,000 人以上) の屋外で、鐘が 5 m で 95 dB のときに届く距離 (m)。
# 真ん中の 90 dB なら 154 m、85 dB なら 88 m。広い側を使い、範囲の狭さを誇張しない。
RADIUS = 268
RIM, LIGHT = "#ff3b1f", (1.0, 0.82, 0.55)  # 円の縁は 1 枚目の「届く所」とそろう朱、中は灯りの暖かい白
RIM_WIDTH = 20  # px


def eye(camera):
    """円の中心 (地面) を原点とする、カメラの東、北、上の m。"""
    azimuth, elevation = np.radians(camera[:2])
    flat = np.cos(elevation)
    return np.array([np.sin(azimuth) * flat, np.cos(azimuth) * flat, np.sin(elevation)]) * camera[2]


def project(points, camera=CAMERA, spot=SPOT):
    """東、北、上の m を画面の px にする。レンズは v51_dec30_city.py と同じ 50 mm (幅 36 mm)。"""
    at = eye(camera)
    ahead = -at / np.linalg.norm(at)
    right = np.cross(ahead, [0, 0, 1])
    right /= np.linalg.norm(right)
    q = np.asarray(points, float) - at
    scale = 50 / 36 * 1280 / (q @ ahead)
    return np.stack([q @ right * scale + spot[0], -(q @ np.cross(right, ahead)) * scale + spot[1]], -1)


def circle(radius):
    """地面に描いた半径 radius (m) の円の、画面の上の点の並び。"""
    t = np.linspace(0, 2 * np.pi, 1441)
    return project(np.stack([radius * np.cos(t), radius * np.sin(t), 0 * t], -1))


def scatter(*cells):
    """整数の組から決まる 0〜1 の数。どの窓が明るいかを、描くたびに同じにする。"""
    h = np.zeros(cells[0].shape, np.uint64)
    for c, k in zip(cells, (73856093, 19349663, 83492791)):
        h = (h ^ (c.astype(np.int64).astype(np.uint64) * np.uint64(k))) * np.uint64(1099511628211)
    return ((h ^ (h >> np.uint64(31))) % np.uint64(100003)).astype(np.float32) / 100003


def built_up(p, building):
    """建物の近くを 1、広い空き地や川や建物のデータの外を 0 にした、街灯の明るさの重み。"""
    ix, iy = (((p[..., k] + 6000) / 25).astype(int) for k in (0, 1))
    ok = (ix >= 0) & (iy >= 0) & (ix < 480) & (iy < 480)
    grid = np.zeros((480, 480), np.uint8)
    grid[iy[building & ok], ix[building & ok]] = 255
    grid = np.asarray(Image.fromarray(grid).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    near = np.where(ok, grid[iy.clip(0, 479), ix.clip(0, 479)], 0)
    return np.clip((near - 0.25) / 0.35, 0, 1) * np.clip((3000 - np.hypot(p[..., 0], p[..., 1])) / 600, 0, 1)


def night_city(layers, radius):
    """夜の街。円の外は青い夜と窓の明かり、円の中は中心の上の灯りで照らす。窓の明かりは描き足した物。"""
    p, n, hit = layers["pos"], layers["normal"], layers["hit"]
    building = hit == 1
    paint = layers["albedo"]
    grey = paint.mean(-1, keepdims=True)
    paint = np.clip(grey + (paint - grey) * 0.4, 0, 0.67)
    wall = (np.abs(n[..., 2]) < 0.35) & building
    r, up = np.hypot(p[..., 0], p[..., 1]), np.clip(p[..., 2], 0, None)

    moon = np.radians(CAMERA[0] + 55)
    side = np.abs(n[..., 0] * np.sin(moon) + n[..., 1] * np.cos(moon))
    im = paint * np.array([0.113, 0.186, 0.359]) * np.where(wall, 0.25 + 0.75 * side, 0.62)[..., None]
    im += paint * np.array([0.605, 0.375, 0.182]) * (np.exp(-up / 7) * wall)[..., None]
    street = np.array([0.127, 0.105, 0.094]) * built_up(p, building)[..., None] + [0.006, 0.010, 0.022]
    im = np.where(building[..., None], im, street)

    # 壁を横 5 m、縦 4 m の升に分け、28 % の升に明かりをともす。
    along = np.where(np.abs(n[..., 0]) > np.abs(n[..., 1]), p[..., 1], p[..., 0])
    along = along / np.maximum(np.maximum(np.abs(n[..., 0]), np.abs(n[..., 1])), 0.3)
    c, f = along / 5, p[..., 2] / 4
    face = np.floor((p[..., 0] * n[..., 0] + p[..., 1] * n[..., 1]) / 3)
    col, row = np.floor(c), np.floor(f)
    lit = (scatter(col, row, face) < 0.28) & wall & (up > 4) & (c % 1 < 0.8) & (f % 1 > 0.25)
    tone = np.where(scatter(row, face, col)[..., None] < 0.6, [1, 0.80, 0.52], [0.80, 0.9, 1])
    window = tone * (lit * (0.3 + 0.7 * scatter(face, col, row)))[..., None]
    im += window

    haze = np.clip((np.linalg.norm(p - eye(CAMERA), axis=-1) - 3300) / 2200, 0, 1)[..., None] * 0.92
    im = im * (1 - haze) + np.array([0.012, 0.02, 0.045]) * haze

    lamp = np.array([0, 0, 90]) - p
    facing = n * np.sign((n * (eye(CAMERA) - p)).sum(-1, keepdims=True))
    facing = np.clip((facing * lamp).sum(-1) / np.linalg.norm(lamp, axis=-1), 0, 1)
    glow = np.where(building[..., None], paint * 2.84 * (0.35 + 1.4 * facing)[..., None], 1.28) * LIGHT
    spill = 0.3 * np.exp(-np.clip(r - radius, 0, None) / 45)[..., None]
    im = np.where((r < radius)[..., None], glow + window * 0.3, im + glow * spill)
    return np.clip((1 - np.exp(-np.clip(im, 0, None) * 1.35)) * 1.12, 0, 1) ** (1 / 2.2)


def observation():
    """夜の都心を斜め上から見る。鐘が届く範囲の円を 1 つだけ、地図の縮尺どおりに灯す。"""
    layers = dict(np.load(CITY))
    if not np.allclose(layers["camera"], CAMERA + SPOT) or not np.allclose(layers["origin"], TEMPLE):
        raise ValueError(f"{CITY.name} の指定が違う。v51_dec30_city.py で描き直す")
    im = night_city(layers, RADIUS)
    w = RIM_WIDTH * v5.SCALE / 2
    rim = Image.new("L", im.shape[1::-1])
    d = ImageDraw.Draw(rim)
    for x, y in circle(RADIUS) * v5.SCALE:
        d.ellipse((x - w, y - w, x + w, y + w), fill=255)
    halo = np.asarray(rim.filter(ImageFilter.GaussianBlur(26)), np.float32)[..., None] / 255 * 0.4
    im = 1 - (1 - im) * (1 - halo * np.array(ImageColor.getrgb(RIM)) / 255)
    # 見出しの下敷きは街を暗くするので、先に少し持ち上げ、左にも街が続くことを残す。
    x, y = np.meshgrid(np.arange(im.shape[1]) / v5.SCALE, np.arange(im.shape[0]) / v5.SCALE)
    shade = np.clip((x - 342 + y * 0.11) / 490, 0.05, 1)
    im = im * np.clip(shade**-0.6, 1, 2.2)[..., None]
    picture = Image.fromarray((im.clip(0, 1) * 255).astype("uint8"))
    picture.paste(RIM, (0, 0), rim)
    return v51.observe(picture, "除夜の鐘", "ここまで？")


def mystery():
    """知恩院の大鐘の胴、縁、綱。下に並ぶ人の顔は入れない。"""
    with Image.open(v5.PHOTO) as source:
        photo = source.convert("RGB")
    photo = photo.resize((1280, round(photo.height * 1280 / photo.width)), v51.LANCZOS)
    photo = photo.crop((0, v5.PHOTO_TOP - 175, 1280, v5.PHOTO_TOP + 545))
    photo = ImageEnhance.Brightness(photo).enhance(1.35)
    # 電球の照明の黄色かぶりを抜き、青銅の灰緑に戻す。
    balance = np.asarray(photo, np.float32) * [0.96, 0.97, 1.32]
    photo = Image.fromarray(np.clip(balance, 0, 255).astype("uint8"))
    photo = ImageEnhance.Color(photo).enhance(0.7)
    # 左下の植え込みを暗くし、印を B と同じ明るい朱で重ねて押して読めるようにする。
    x, y = np.meshgrid(np.arange(1280), np.arange(720))
    shadow = 1 - 0.8 * np.clip(1.6 - np.hypot(x - 95, y - 630) / 110, 0, 1)
    photo = Image.fromarray((np.asarray(photo) * shadow[..., None]).astype("uint8"))
    im = v51.ask(photo, ("鐘は", v51.INK), ("何割", v51.RED), ("に届く？", v51.INK))
    v51.stamp(im, centre=(95, 630), size=125, color=(243, 63, 47))
    return im


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2026-12")
