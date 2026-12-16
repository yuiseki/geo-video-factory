"""Generate 6 Packaging thumbnail candidates (1280x720) + _small.png contact sheet
for height-cliffs from real PLATEAU Tokyo/Kyoto 100m grid + cross-section CSVs.

Usage:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas \
    --with matplotlib --with pillow python projects/_ideas/height-cliffs/packaging/thumbs.py
"""
from io import BytesIO
import math
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory")
CACHE = ROOT / "tmp/.cache/height-cliffs"
OUT_DIR = ROOT / "projects/_ideas/height-cliffs/thumbnails/candidates"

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
    rng = np.random.default_rng(25)
    noise = rng.integers(-intensity, intensity + 1, size=(H, W, 1), dtype=np.int16)
    arr = np.array(img.convert("RGB"), dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert("RGBA")


def left_gradient(img, width=610, color=(7, 10, 16), max_alpha=232):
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


# A: 夜間観測モニター型 — 実測断面「道1本で25倍」
def make_A(prof):
    # Focus on s0=950..1600 (real 183.1m tower dropping to 7.3m houses in 50m!)
    sub = prof[(prof["s0"] >= 900) & (prof["s0"] <= 1600)].copy()
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#070B12")
    ax = fig.add_axes([0.36, 0.08, 0.62, 0.84], facecolor="#070B12")

    # Subtle telemetry grid
    ax.grid(True, color="#1E293B", linestyle="--", linewidth=0.8, zorder=0)
    colors = ["#EF4444" if h >= 100 else "#38BDF8" if h >= 30 else "#475569" for h in sub["hw"]]
    ax.bar(sub["s0"], sub["hw"], width=42, color=colors, edgecolor="#0B111C", linewidth=1.2, zorder=3)
    # Dramatic red vertical cliff line at s0=1225 (between 1200 and 1250)
    ax.axvline(1225, color="#FF3B3B", linestyle="-", linewidth=3.5, zorder=4)
    ax.annotate("", xy=(1250, 18), xytext=(1250, 180),
                arrowprops=dict(arrowstyle="<->", color="#FACC15", lw=3.0), zorder=5)

    ax.set_xlim(870, 1630)
    ax.set_ylim(0, 215)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    img = fig_to_pil(fig)
    img = add_scanlines(img, alpha=16, step=4)
    img = add_vignette(img, strength=0.42)
    draw = ImageDraw.Draw(img)

    # Top badge
    draw.rectangle([52, 54, 372, 104], fill=(185, 28, 28, 240))
    draw.text((74, 61), "地理異変探索室 // 3D断面", font=font(FONT_SANS_BOLD, 24), fill="#FFF5F5")

    draw_text_shadow(draw, (52, 134), "道1本で", font=font(FONT_SANS_BLACK, 82), fill="#FFFFFF")
    draw_text_shadow(draw, (46, 232), "25倍", font=font(FONT_SANS_BLACK, 182), fill="#FACC15")

    draw.rounded_rectangle([54, 458, 520, 558], radius=10, fill=(24, 14, 18, 235), outline="#EF4444", width=4)
    draw.text((76, 476), "高さが激変する東京の崖", font=font(FONT_SANS_BOLD, 37), fill="#FECACA")

    draw_text_shadow(draw, (56, 594), "全196万棟の3Dデータ実測", font=font(FONT_SANS_BOLD, 29), fill="#CBD5E1")

    # Callout on cliff drop
    draw.rounded_rectangle([915, 260, 1180, 355], radius=10, fill=(28, 12, 16, 230), outline="#FACC15", width=3)
    draw.text((938, 274), "183m → 7m", font=font(FONT_SANS_BLACK, 38), fill="#FACC15")
    draw.text((942, 318), "わずか50mで急落", font=font(FONT_SANS_BOLD, 22), fill="#FFE4E6")

    out = OUT_DIR / "A-monitor-profile25x.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# B: 夜間観測モニター型 — 東京23区「高さの崖860か所」マップ
def make_B(t_cells, t_edges):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#070B12")
    ax = fig.add_axes([0.30, -0.02, 0.72, 1.04], facecolor="#070B12")

    # Base Tokyo 23 wards built cells colored by height
    h_clip = np.clip(t_cells["hw"].values, 0, 80)
    ax.scatter(t_cells["lon"], t_cells["lat"], s=2.2, c=h_clip, cmap="Blues", vmin=-15, vmax=95,
               marker="s", alpha=0.72, linewidths=0, zorder=1)

    # 860 cliff edges glowing crimson
    mx = (t_edges["lon"] + t_edges["lon_2"]) / 2.0
    my = (t_edges["lat"] + t_edges["lat_2"]) / 2.0
    ax.scatter(mx, my, s=48, c="#EF4444", alpha=0.28, linewidths=0, zorder=2)
    ax.scatter(mx, my, s=11, c="#FF3B3B", alpha=0.95, linewidths=0, zorder=3)
    ax.scatter(mx, my, s=2.5, c="#FEF08A", alpha=0.95, linewidths=0, zorder=4)

    ax.set_xlim(139.56, 139.93)
    ax.set_ylim(35.53, 35.82)
    ax.set_aspect(1.0 / math.cos(math.radians(35.68)))
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_scanlines(img, alpha=16, step=4)
    img = add_vignette(img, strength=0.44)
    img = left_gradient(img, width=620, color=(6, 10, 17), max_alpha=232)
    draw = ImageDraw.Draw(img)

    # Red radar reticle over central Tokyo
    cx, cy = 830, 390
    draw.ellipse([cx - 115, cy - 115, cx + 115, cy + 115], outline=(239, 68, 68, 190), width=3)
    draw.line([(cx - 140, cy), (cx - 90, cy)], fill="#EF4444", width=3)
    draw.line([(cx + 90, cy), (cx + 140, cy)], fill="#EF4444", width=3)
    draw.line([(cx, cy - 140), (cx, cy - 90)], fill="#EF4444", width=3)
    draw.line([(cx, cy + 90), (cx, cy + 140)], fill="#EF4444", width=3)

    draw.rectangle([52, 56, 365, 106], fill=(185, 28, 28, 240))
    draw.text((74, 63), "地理異変探索室 // 東京", font=font(FONT_SANS_BOLD, 25), fill="#FFF5F5")

    draw_text_shadow(draw, (48, 134), "860", font=font(FONT_SANS_BLACK, 152), fill="#FACC15")
    draw_text_shadow(draw, (376, 212), "か所", font=font(FONT_SANS_BLACK, 64), fill="#FFFFFF")

    draw.rectangle([52, 326, 588, 444], fill=(220, 38, 38, 240))
    draw.text((74, 338), "東京「高さの崖」", font=font(FONT_SANS_BLACK, 64), fill="#FFFFFF")

    draw_text_shadow(draw, (54, 488), "196万棟の3Dデータで発見", font=font(FONT_SANS_BOLD, 36), fill="#E2E8F0")
    draw_text_shadow(draw, (54, 542), "街を切り裂く見えない境界", font=font(FONT_SANS_BOLD, 36), fill="#FCA5A5")

    out = OUT_DIR / "B-monitor-860cliffs.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# C: 公的調査ファイル型 — 「法律の線」打ち消し × 調査票
def make_C(t_cells, t_edges):
    bg = "#EDE6D6"
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=bg)
    ax = fig.add_axes([0.44, 0.02, 0.54, 0.96], facecolor=bg)

    ax.scatter(t_cells["lon"], t_cells["lat"], s=2.0, c="#B8AF9C", marker="s", alpha=0.85, linewidths=0, zorder=1)
    mx = (t_edges["lon"] + t_edges["lon_2"]) / 2.0
    my = (t_edges["lat"] + t_edges["lat_2"]) / 2.0
    ax.scatter(mx, my, s=12, c="#B91C1C", alpha=0.92, linewidths=0, zorder=3)

    ax.set_xlim(139.56, 139.93)
    ax.set_ylim(35.53, 35.82)
    ax.set_aspect(1.0 / math.cos(math.radians(35.68)))
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_paper_grain(img, intensity=8)
    draw = ImageDraw.Draw(img)

    draw.rectangle([22, 22, W - 22, H - 22], outline="#6B5E4A", width=2)
    draw.text((54, 46), "都市高度境界 調査票 // 地理異変探索室", font=font(FONT_SERIF_BOLD, 24), fill="#574C3A")
    draw.line([(54, 86), (620, 86)], fill="#574C3A", width=2)

    draw.text((52, 112), "東京の高さの崖", font=font(FONT_SERIF_BLACK, 74), fill="#1C1917")

    # Crossed out "法律の線"
    draw.text((62, 232), "「法律の線」", font=font(FONT_SERIF_BLACK, 58), fill="#57534E")
    draw.line([(56, 278), (425, 278)], fill="#B91C1C", width=8)
    draw.text((440, 244), "× 違った", font=font(FONT_SANS_BLACK, 42), fill="#B91C1C")

    # Redacted cause
    draw.rectangle([54, 356, 608, 486], fill="#F7F3E9", outline="#1C1917", width=4)
    draw.text((76, 384), "真因", font=font(FONT_SERIF_BLACK, 58), fill="#B91C1C")
    draw.rectangle([220, 374, 578, 468], fill="#141414")
    draw.text((295, 386), "非 公 開", font=font(FONT_SANS_BLACK, 52), fill="#F5F5F4")

    draw.text((56, 514), "容積率は同じなのに誰が線を引いた？", font=font(FONT_SERIF_BOLD, 31), fill="#292524")

    draw.rectangle([54, 586, 608, 652], fill="#1C1917")
    draw.text((78, 598), "東京23区 196万棟×都市計画GIS解析", font=font(FONT_SANS_BOLD, 29), fill="#FACC15")

    out = OUT_DIR / "C-archive-not-law.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# D: 静かな違和感型 — 霧の中の25倍断面
def make_D(prof):
    sub = prof[(prof["s0"] >= 850) & (prof["s0"] <= 1650)].copy()
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#141921")
    ax = fig.add_axes([0.04, 0.0, 0.92, 0.62], facecolor="#141921")

    # Eerie monochrome silhouette of buildings
    colors = ["#2A3444" if h < 100 else "#3B475C" for h in sub["hw"]]
    ax.bar(sub["s0"], sub["hw"], width=46, color=colors, edgecolor="#0E131A", linewidth=1.0, zorder=2)
    ax.axvline(1225, color="#DC2626", linestyle="-", linewidth=3.5, alpha=0.92, zorder=4)

    ax.set_xlim(840, 1660)
    ax.set_ylim(0, 210)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (64, 58), "道一本で、", font=font(FONT_SERIF_BOLD, 56), fill="#CBD5E1")
    draw_text_shadow(draw, (60, 144), "街の高さが", font=font(FONT_SERIF_BLACK, 82), fill="#F8FAFC")
    draw_text_shadow(draw, (60, 250), "25倍変わる。", font=font(FONT_SERIF_BLACK, 96), fill="#F87171")

    draw.text((66, 386), "地理異変探索室  //  東京196万棟の3D断面", font=font(FONT_SANS_BOLD, 24), fill="#94A3B8")

    out = OUT_DIR / "D-uncanny-cliff.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# E: 対比型 — 東京 (860か所) vs 京都 (ほぼゼロ)
def make_E(t_cells, t_edges, k_cells, k_edges):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#070B12")

    # Left: Tokyo
    ax1 = fig.add_axes([0.0, 0.0, 0.5, 1.0], facecolor="#070B12")
    ax1.scatter(t_cells["lon"], t_cells["lat"], s=2.2, c="#1E3A5F", marker="s", alpha=0.75, linewidths=0, zorder=1)
    mx = (t_edges["lon"] + t_edges["lon_2"]) / 2.0
    my = (t_edges["lat"] + t_edges["lat_2"]) / 2.0
    ax1.scatter(mx, my, s=36, c="#EF4444", alpha=0.25, linewidths=0, zorder=2)
    ax1.scatter(mx, my, s=11, c="#FF3B3B", alpha=0.95, linewidths=0, zorder=3)
    ax1.set_xlim(139.58, 139.90); ax1.set_ylim(35.56, 35.80)
    ax1.set_aspect(1.0 / math.cos(math.radians(35.68))); ax1.axis("off")

    # Right: Kyoto
    ax2 = fig.add_axes([0.5, 0.0, 0.5, 1.0], facecolor="#070B12")
    ax2.scatter(k_cells["lon"], k_cells["lat"], s=3.2, c="#1E3A5F", marker="s", alpha=0.80, linewidths=0, zorder=1)
    kmx = (k_edges["lon"] + k_edges["lon_2"]) / 2.0
    kmy = (k_edges["lat"] + k_edges["lat_2"]) / 2.0
    ax2.scatter(kmx, kmy, s=36, c="#EF4444", alpha=0.30, linewidths=0, zorder=2)
    ax2.scatter(kmx, kmy, s=12, c="#FF3B3B", alpha=0.95, linewidths=0, zorder=3)
    ax2.set_xlim(135.65, 135.85); ax2.set_ylim(34.91, 35.09)
    ax2.set_aspect(1.0 / math.cos(math.radians(35.0))); ax2.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.36)
    draw = ImageDraw.Draw(img)

    draw.line([(W // 2, 0), (W // 2, H)], fill="#FACC15", width=5)

    draw.rounded_rectangle([340, 32, 940, 112], radius=10, fill=(10, 14, 24, 238), outline="#FACC15", width=3)
    draw.text((386, 44), "都市の「高さの崖」マップ", font=font(FONT_SANS_BLACK, 44), fill="#FACC15")

    draw.rounded_rectangle([42, 520, 470, 655], radius=12, fill=(32, 10, 14, 232), outline="#EF4444", width=4)
    draw.text((68, 532), "東京", font=font(FONT_SANS_BLACK, 64), fill="#FFFFFF")
    draw.text((216, 548), "860か所", font=font(FONT_SANS_BLACK, 52), fill="#FF4D4D")

    draw.rounded_rectangle([676, 520, 1110, 655], radius=12, fill=(10, 22, 38, 232), outline="#38BDF8", width=4)
    draw.text((702, 532), "京都", font=font(FONT_SANS_BLACK, 64), fill="#FFFFFF")
    draw.text((850, 548), "ほぼゼロ", font=font(FONT_SANS_BLACK, 52), fill="#38BDF8")

    out = OUT_DIR / "E-tokyo-vs-kyoto.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# F: 沿道の壁30m — 幹線道路の裏で街が急落する断面
def make_F():
    # Exact verified values from findings.md (17 non-central wards, >=20m building share)
    dist_labels = ["10-20m", "20-30m", "30-40m", "40-50m", "50-75m", "75-100m", "100m+"]
    shares = [19.1, 17.9, 6.7, 3.7, 2.8, 2.2, 1.7]
    x = np.arange(len(dist_labels))

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#080D16")
    ax = fig.add_axes([0.44, 0.14, 0.52, 0.72], facecolor="#080D16")
    ax.grid(True, axis="y", color="#1E293B", linestyle="--", linewidth=0.8, zorder=0)

    cols = ["#EF4444", "#EF4444", "#F59E0B", "#3B82F6", "#2563EB", "#1D4ED8", "#1E3A8A"]
    ax.bar(x, shares, width=0.68, color=cols, edgecolor="#0B111C", linewidth=1.2, zorder=3)
    ax.axvline(1.5, color="#FACC15", linestyle="--", linewidth=3.0, zorder=4)

    ax.set_xticks(x)
    ax.set_xticklabels(dist_labels, color="#CBD5E1", fontsize=11, fontweight="bold")
    ax.set_ylim(0, 23)
    ax.set_yticks([])
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#475569")

    img = fig_to_pil(fig)
    img = add_scanlines(img, alpha=14, step=4)
    img = add_vignette(img, strength=0.40)
    draw = ImageDraw.Draw(img)

    draw.rectangle([52, 56, 438, 106], fill=(250, 204, 21, 240))
    draw.text((74, 63), "幹線道路からの距離 × ビル率", font=font(FONT_SANS_BLACK, 24), fill="#080D16")

    draw_text_shadow(draw, (48, 138), "道の30m裏で", font=font(FONT_SANS_BLACK, 84), fill="#FFFFFF")
    draw_text_shadow(draw, (48, 250), "街が急落する", font=font(FONT_SANS_BLACK, 84), fill="#EF4444")

    draw.rounded_rectangle([54, 392, 505, 494], radius=10, fill=(24, 16, 18, 235), outline="#FACC15", width=4)
    draw.text((78, 412), "沿道だけ「壁」になる謎", font=font(FONT_SANS_BOLD, 37), fill="#FEF08A")

    draw_text_shadow(draw, (56, 542), "東京196万棟の3Dデータ実測", font=font(FONT_SANS_BOLD, 30), fill="#CBD5E1")

    # Callout at 30m line
    draw.rounded_rectangle([760, 145, 1140, 220], radius=8, fill=(28, 14, 16, 230), outline="#FACC15", width=3)
    draw.text((784, 160), "30mラインで一気に急落", font=font(FONT_SANS_BLACK, 30), fill="#FACC15")

    out = OUT_DIR / "F-road-wall-30m.jpg"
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
    con = duckdb.connect()
    t_cells = con.execute(f"SELECT lon, lat, hw FROM '{CACHE}/tokyo_g100_hw_cells.parquet' WHERE built").df()
    t_edges = con.execute(f"SELECT lon, lat, lon_2, lat_2, ratio FROM '{CACHE}/tokyo_g100_hw_edges.parquet'").df()
    k_cells = con.execute(f"SELECT lon, lat, hw FROM '{CACHE}/kyoto_g100_hw_cells.parquet' WHERE built").df()
    k_edges = con.execute(f"SELECT lon, lat, lon_2, lat_2, ratio FROM '{CACHE}/kyoto_g100_hw_edges.parquet'").df()
    prof = pd.read_csv(CACHE / "profiles/shinjuku_w_35694.csv")

    make_A(prof)
    make_B(t_cells, t_edges)
    make_C(t_cells, t_edges)
    make_D(prof)
    make_E(t_cells, t_edges, k_cells, k_edges)
    make_F()

    paths = sorted(p for p in OUT_DIR.glob("*.jpg"))
    make_contact_sheet(paths)


if __name__ == "__main__":
    main()
