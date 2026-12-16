"""Generate 6 Packaging thumbnail candidates (1280x720) + _small.png contact sheet
for joya-no-kane from real 250m census mesh + GSI 66,285 temples acoustic cache.

Usage:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with matplotlib \
    --with pillow python projects/_ideas/joya-no-kane/packaging/thumbs.py
"""
from io import BytesIO
import math
from pathlib import Path
import duckdb
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory")
MESH = ROOT / "tmp/.cache/joya-no-kane/gsi_mesh.parquet"
OUT_DIR = ROOT / "projects/_ideas/joya-no-kane/thumbnails/candidates"

FONT_SANS_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_SANS_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_SERIF_BLACK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FONT_SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

W, H = 1280, 720


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def draw_text_shadow(draw, xy, text, font, fill, shadow_color=(0, 0, 0, 220), offset=(4, 5)):
    x, y = xy
    if shadow_color:
        draw.text((x + offset[0], y + offset[1]), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill)


def add_vignette(img, strength=0.45):
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.5) / (W * 0.55)
    ny = (yy - H * 0.5) / (H * 0.55)
    r = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.4)
    alpha = np.clip((r - 0.55) / 0.85, 0.0, 1.0) ** 1.8 * strength
    overlay = np.zeros((H, W, 4), dtype=np.uint8)
    overlay[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(overlay))


def add_scanlines(img, alpha=16, step=4):
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[::step, :, 3] = alpha
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(arr))


def add_paper_grain(img, intensity=8):
    rng = np.random.default_rng(108)
    noise = rng.integers(-intensity, intensity + 1, size=(H, W, 1), dtype=np.int16)
    arr = np.array(img.convert("RGB"), dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert("RGBA")


def left_gradient(img, width=620, color=(5, 7, 13), max_alpha=230):
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, width):
        a = int(max_alpha * (1.0 - x / float(width)) ** 1.3)
        gd.line([(x, 0), (x, H)], fill=(color[0], color[1], color[2], a))
    return Image.alpha_composite(img, grad)


def fig_to_pil(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def render_mesh_box(lon, lat, ok_out, ok_in, bbox, s, ax_rect, bg="#05070d",
                    c_silent="#243859", c_out="#d9a441", c_in="#fff1b8"):
    x0, x1, y0, y1 = bbox
    m = (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=bg)
    ax = fig.add_axes(ax_rect, facecolor=bg)
    ax.scatter(lon[m & ~ok_out], lat[m & ~ok_out], s=s, c=c_silent, marker="s", linewidths=0)
    ax.scatter(lon[m & ok_out & ~ok_in], lat[m & ok_out & ~ok_in], s=s, c=c_out, marker="s", linewidths=0)
    ax.scatter(lon[m & ok_in], lat[m & ok_in], s=s, c=c_in, marker="s", linewidths=0)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect(1.0 / math.cos(math.radians((y0 + y1) / 2.0)))
    ax.axis("off")
    return fig_to_pil(fig)


# A: 夜間観測モニター型 — 東京のど真ん中だけ暗いドーナツ
def make_A(lon, lat, ok_out, ok_in):
    img = render_mesh_box(lon, lat, ok_out, ok_in, (139.05, 140.45, 35.22, 36.15), s=4.5, ax_rect=[0.30, -0.02, 0.72, 1.04])
    img = add_scanlines(img, alpha=16, step=4)
    img = add_vignette(img, strength=0.45)
    img = left_gradient(img, width=620, color=(5, 7, 13), max_alpha=232)
    draw = ImageDraw.Draw(img)

    # Red crosshair over central Tokyo silent core
    cx, cy = 835, 388
    draw.ellipse([cx - 105, cy - 105, cx + 105, cy + 105], outline="#EF4444", width=4)
    draw.ellipse([cx - 65, cy - 65, cx + 65, cy + 65], outline=(239, 68, 68, 160), width=2)
    draw.line([(cx - 130, cy), (cx - 75, cy)], fill="#EF4444", width=3)
    draw.line([(cx + 75, cy), (cx + 130, cy)], fill="#EF4444", width=3)
    draw.line([(cx, cy - 130), (cx, cy - 75)], fill="#EF4444", width=3)
    draw.line([(cx, cy + 75), (cx, cy + 130)], fill="#EF4444", width=3)

    draw.rectangle([52, 56, 365, 108], fill=(185, 28, 28, 240))
    draw.text((74, 62), "地理異変探索室 // 観測", font=font(FONT_SANS_BOLD, 25), fill="#FFF5F5")

    draw_text_shadow(draw, (48, 142), "東京だけ", font=font(FONT_SANS_BLACK, 118), fill="#FFFFFF")
    draw_text_shadow(draw, (48, 276), "聞こえない", font=font(FONT_SANS_BLACK, 108), fill="#FACC15")

    draw.rounded_rectangle([54, 424, 540, 526], radius=10, fill=(24, 14, 18, 232), outline="#EF4444", width=4)
    draw.text((76, 442), "除夜の鐘が消えたドーナツ", font=font(FONT_SANS_BOLD, 37), fill="#FECACA")

    draw_text_shadow(draw, (56, 568), "全国6万6千寺 × 250m音響実測", font=font(FONT_SANS_BOLD, 30), fill="#CBD5E1")

    out = OUT_DIR / "A-kanto-donut-monitor.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# B: 全国夜間音響マップ — 日本列島に光る鐘と暗い空白
def make_B(lon, lat, ok_out, ok_in):
    img = render_mesh_box(lon, lat, ok_out, ok_in, (128.4, 146.2, 30.4, 45.7), s=0.9, ax_rect=[0.28, -0.02, 0.74, 1.04])
    img = add_vignette(img, strength=0.45)
    img = left_gradient(img, width=630, color=(5, 7, 13), max_alpha=230)
    draw = ImageDraw.Draw(img)

    draw.rectangle([54, 60, 468, 110], fill=(217, 164, 65, 240))
    draw.text((74, 67), "全国6万6千寺を音響実測", font=font(FONT_SANS_BLACK, 26), fill="#090D16")

    draw_text_shadow(draw, (48, 142), "除夜の鐘は", font=font(FONT_SANS_BLACK, 108), fill="#FFF7D6")
    draw_text_shadow(draw, (48, 276), "何割に届く？", font=font(FONT_SANS_BLACK, 104), fill="#FACC15")

    draw.line([(54, 426), (555, 426)], fill="#D9A441", width=3)
    draw_text_shadow(draw, (54, 456), "大みそかの日本地図に浮かぶ", font=font(FONT_SANS_BOLD, 36), fill="#E2E8F0")
    draw_text_shadow(draw, (54, 512), "光る街と「沈黙の空白」", font=font(FONT_SANS_BLACK, 42), fill="#FDE68A")

    out = OUT_DIR / "B-japan-gold-dark.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# C: 公的調査ファイル型 — 寺は近いのに鐘が聞こえない
def make_C(lon, lat, ok_out, ok_in):
    bg = "#EDE6D6"
    img = render_mesh_box(lon, lat, ok_out, ok_in, (139.05, 140.45, 35.22, 36.15), s=4.0,
                          ax_rect=[0.42, 0.02, 0.56, 0.96], bg=bg,
                          c_silent="#1E3A5F", c_out="#B48332", c_in="#D97706")
    img = add_paper_grain(img, intensity=8)
    draw = ImageDraw.Draw(img)

    draw.rectangle([22, 22, W - 22, H - 22], outline="#6B5E4A", width=2)
    draw.text((54, 46), "大みそか音響調査票 // 地理異変探索室", font=font(FONT_SERIF_BOLD, 24), fill="#574C3A")
    draw.line([(54, 86), (620, 86)], fill="#574C3A", width=2)

    draw.text((52, 114), "寺は近いのに", font=font(FONT_SERIF_BLACK, 78), fill="#1C1917")
    draw.text((52, 214), "鐘が聞こえない", font=font(FONT_SERIF_BLACK, 78), fill="#B91C1C")

    draw.rectangle([54, 344, 608, 474], fill="#F7F3E9", outline="#1C1917", width=4)
    draw.text((76, 372), "東京", font=font(FONT_SERIF_BLACK, 60), fill="#1C1917")
    draw.rectangle([220, 362, 578, 456], fill="#141414")
    draw.text((295, 374), "非 公 開", font=font(FONT_SANS_BLACK, 52), fill="#F5F5F4")

    draw.text((56, 510), "騒音とビルが音をかき消す夜", font=font(FONT_SERIF_BOLD, 34), fill="#292524")

    draw.rectangle([54, 586, 608, 652], fill="#1C1917")
    draw.text((78, 598), "全国6万6千寺 × 250mメッシュ解析", font=font(FONT_SANS_BOLD, 30), fill="#FACC15")

    out = OUT_DIR / "C-archive-tokyo-silent.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# D: 静かな違和感型 — 今夜、あなたの家に聞こえますか？
def make_D(lon, lat, ok_out, ok_in):
    img = render_mesh_box(lon, lat, ok_out, ok_in, (128.4, 146.2, 30.4, 45.7), s=0.9,
                          ax_rect=[0.28, -0.02, 0.74, 1.04], bg="#0E141D",
                          c_silent="#253449", c_out="#D9A441", c_in="#FFF3C4")
    img = add_vignette(img, strength=0.40)
    img = left_gradient(img, width=640, color=(14, 20, 29), max_alpha=230)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (56, 98), "今夜、あなたの家に", font=font(FONT_SERIF_BOLD, 48), fill="#CBD5E1")
    draw_text_shadow(draw, (52, 186), "除夜の鐘は", font=font(FONT_SERIF_BLACK, 96), fill="#FFF7D6")
    draw_text_shadow(draw, (52, 314), "聞こえますか？", font=font(FONT_SERIF_BLACK, 88), fill="#FACC15")

    draw.line([(58, 464), (540, 464)], fill="#475569", width=2)
    draw.text((58, 496), "全国1億2600万人の「音の地図」", font=font(FONT_SANS_BOLD, 32), fill="#E2E8F0")

    out = OUT_DIR / "D-uncanny-your-home.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# E: 東京湾岸ズーム — 埋立地では鐘が鳴らない
def make_E(lon, lat, ok_out, ok_in):
    img = render_mesh_box(lon, lat, ok_out, ok_in, (139.62, 140.16, 35.53, 35.78), s=18.0,
                          ax_rect=[0.26, -0.02, 0.76, 1.04], bg="#05080F",
                          c_silent="#1F3454", c_out="#D9A441", c_in="#FFF3C4")
    img = add_vignette(img, strength=0.45)
    img = left_gradient(img, width=620, color=(5, 8, 15), max_alpha=232)
    draw = ImageDraw.Draw(img)

    draw.rectangle([52, 58, 412, 108], fill=(37, 99, 235, 235))
    draw.text((74, 65), "東京湾岸 250m 拡大地図", font=font(FONT_SANS_BOLD, 26), fill="#EFF6FF")

    draw_text_shadow(draw, (48, 144), "埋立地では", font=font(FONT_SANS_BLACK, 104), fill="#FFFFFF")
    draw_text_shadow(draw, (48, 272), "鐘が鳴らない", font=font(FONT_SANS_BLACK, 96), fill="#60A5FA")

    draw.rounded_rectangle([54, 418, 540, 520], radius=10, fill=(12, 22, 38, 230), outline="#60A5FA", width=4)
    draw.text((78, 436), "新しい街に寺は移らなかった", font=font(FONT_SANS_BOLD, 34), fill="#DBEAFE")

    draw_text_shadow(draw, (56, 566), "江東湾岸・浦安・幕張の静かな空白", font=font(FONT_SANS_BOLD, 29), fill="#CBD5E1")

    out = OUT_DIR / "E-bay-landfill-void.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# F: 対比型 — 京都 (黄金) vs 東京 (沈黙)
def make_F(lon, lat, ok_out, ok_in):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#05070d")
    # Left: Kyoto
    ax1 = fig.add_axes([0.0, 0.0, 0.5, 1.0], facecolor="#05070d")
    x0, x1, y0, y1 = 135.55, 136.05, 34.82, 35.18
    m1 = (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
    ax1.scatter(lon[m1 & ~ok_out], lat[m1 & ~ok_out], s=14, c="#243859", marker="s", linewidths=0)
    ax1.scatter(lon[m1 & ok_out & ~ok_in], lat[m1 & ok_out & ~ok_in], s=14, c="#d9a441", marker="s", linewidths=0)
    ax1.scatter(lon[m1 & ok_in], lat[m1 & ok_in], s=14, c="#fff1b8", marker="s", linewidths=0)
    ax1.set_xlim(x0, x1); ax1.set_ylim(y0, y1)
    ax1.set_aspect(1.0 / math.cos(math.radians(35.0))); ax1.axis("off")

    # Right: Tokyo
    ax2 = fig.add_axes([0.5, 0.0, 0.5, 1.0], facecolor="#05070d")
    x0, x1, y0, y1 = 139.42, 139.96, 35.50, 35.88
    m2 = (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
    ax2.scatter(lon[m2 & ~ok_out], lat[m2 & ~ok_out], s=14, c="#243859", marker="s", linewidths=0)
    ax2.scatter(lon[m2 & ok_out & ~ok_in], lat[m2 & ok_out & ~ok_in], s=14, c="#d9a441", marker="s", linewidths=0)
    ax2.scatter(lon[m2 & ok_in], lat[m2 & ok_in], s=14, c="#fff1b8", marker="s", linewidths=0)
    ax2.set_xlim(x0, x1); ax2.set_ylim(y0, y1)
    ax2.set_aspect(1.0 / math.cos(math.radians(35.7))); ax2.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.35)
    draw = ImageDraw.Draw(img)

    # Center split line
    draw.line([(W // 2, 0), (W // 2, H)], fill="#FACC15", width=5)

    # Top center banner
    draw.rounded_rectangle([350, 34, 930, 114], radius=10, fill=(10, 14, 24, 235), outline="#FACC15", width=3)
    draw.text((394, 46), "大みそか 除夜の鐘マップ", font=font(FONT_SANS_BLACK, 44), fill="#FACC15")

    # Left label: Kyoto
    draw.rounded_rectangle([42, 520, 415, 655], radius=12, fill=(24, 18, 8, 228), outline="#FACC15", width=4)
    draw.text((70, 532), "京都", font=font(FONT_SANS_BLACK, 64), fill="#FFF7D6")
    draw.text((224, 558), "一面の鐘", font=font(FONT_SANS_BOLD, 38), fill="#FACC15")

    # Right label: Tokyo (shifted up-left of bottom-right duration badge)
    draw.rounded_rectangle([676, 520, 1085, 655], radius=12, fill=(12, 18, 32, 228), outline="#60A5FA", width=4)
    draw.text((704, 532), "東京", font=font(FONT_SANS_BLACK, 64), fill="#FFFFFF")
    draw.text((854, 558), "沈黙の中心", font=font(FONT_SANS_BOLD, 38), fill="#60A5FA")

    out = OUT_DIR / "F-kyoto-vs-tokyo.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


def make_contact_sheet(paths):
    tw, th = 420, 236
    pad = 16
    sheet = Image.new("RGB", (tw * 3 + pad * 4, th * 2 + pad * 3 + 36), (15, 18, 24))
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        r, c = divmod(i, 3)
        im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
        x = pad + c * (tw + pad)
        y = pad + r * (th + pad + 18)
        sheet.paste(im, (x, y))
        draw.text((x + 4, y + th + 2), p.name, font=font(FONT_SANS_BOLD, 14), fill="#CBD5E1")
    out = OUT_DIR / "_small.png"
    sheet.save(out)
    print("Saved", out)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = duckdb.connect().execute(
        f"SELECT lon, lat, ok_out, ok_in FROM '{MESH}'"
    ).fetchall()
    lon = np.array([r[0] for r in rows], dtype=np.float64)
    lat = np.array([r[1] for r in rows], dtype=np.float64)
    ok_out = np.array([r[2] for r in rows], dtype=bool)
    ok_in = np.array([r[3] for r in rows], dtype=bool)

    make_A(lon, lat, ok_out, ok_in)
    make_B(lon, lat, ok_out, ok_in)
    make_C(lon, lat, ok_out, ok_in)
    make_D(lon, lat, ok_out, ok_in)
    make_E(lon, lat, ok_out, ok_in)
    make_F(lon, lat, ok_out, ok_in)

    paths = sorted(p for p in OUT_DIR.glob("*.jpg"))
    make_contact_sheet(paths)


if __name__ == "__main__":
    main()
