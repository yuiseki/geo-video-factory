"""Generate 6 Packaging thumbnail candidates (1280x720) + _small.png contact sheet
for commonest-place-names from real ABR data (oaza.parquet) and prefectures.parquet.

Usage:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas \
    --with matplotlib --with shapely --with pyarrow --with pillow \
    python projects/_ideas/commonest-place-names/packaging/thumbs.py
"""
from io import BytesIO
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
import shapely
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path("/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory")
OAZA = ROOT / "tmp/.cache/commonest-place-names/oaza.parquet"
PREFS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet")
OUT_DIR = ROOT / "projects/_ideas/commonest-place-names/thumbnails/candidates"

FONT_SANS_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_SANS_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_SERIF_BLACK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FONT_SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

W, H = 1280, 720


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def draw_text_shadow(draw, xy, text, font, fill, shadow_color=(0, 0, 0, 210), offset=(4, 4), stroke_width=0, stroke_fill=None):
    x, y = xy
    if shadow_color:
        draw.text((x + offset[0], y + offset[1]), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)


def add_vignette(img, strength=0.45):
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.5) / (W * 0.55)
    ny = (yy - H * 0.5) / (H * 0.55)
    r = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.4)
    alpha = np.clip((r - 0.55) / 0.85, 0.0, 1.0) ** 1.8 * strength
    overlay = np.zeros((H, W, 4), dtype=np.uint8)
    overlay[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(overlay))


def add_scanlines(img, alpha=20, step=4):
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[::step, :, 3] = alpha
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(arr))


def add_paper_grain(img, intensity=10):
    rng = np.random.default_rng(42)
    noise = rng.integers(-intensity, intensity + 1, size=(H, W, 1), dtype=np.int16)
    arr = np.array(img.convert("RGB"), dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert("RGBA")


def geom_to_patches(geom):
    patches = []
    if geom is None or geom.is_empty:
        return patches
    if geom.geom_type == "Polygon":
        patches.append(MplPolygon(np.asarray(geom.exterior.coords), closed=True))
    elif geom.geom_type == "MultiPolygon":
        for p in geom.geoms:
            patches.append(MplPolygon(np.asarray(p.exterior.coords), closed=True))
    return patches


def load_pref_geoms(con, tol=0.015, pref_codes=None):
    where = ""
    if pref_codes:
        codes = ",".join(f"'{c}'" for c in pref_codes)
        where = f"WHERE pref_code IN ({codes})"
    rows = con.execute(
        f"SELECT pref_code, ST_AsWKB(ST_SimplifyPreserveTopology(geometry, {tol})) "
        f"FROM read_parquet('{PREFS}') {where}"
    ).fetchall()
    return [(r[0], shapely.from_wkb(bytes(r[1]))) for r in rows if r[1] is not None]


def draw_pref_layer(ax, pref_geoms, facecolor, edgecolor, lw=0.7, zorder=1):
    patches = []
    for _, g in pref_geoms:
        patches.extend(geom_to_patches(g))
    pc = PatchCollection(patches, facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, zorder=zorder)
    ax.add_collection(pc)


def fig_to_pil(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


# ---------------------------------------------------------------------------
# Candidate A: 全国1位地名の点群 × ダーク夜間観測
# ---------------------------------------------------------------------------
def make_A(u, pref_main):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#080D16")
    ax = fig.add_axes([0.30, -0.02, 0.72, 1.04], facecolor="#080D16")
    draw_pref_layer(ax, pref_main, facecolor="#121C2B", edgecolor="#283A52", lw=0.7, zorder=1)

    # All oaza faint dust
    ax.scatter(u.lon, u.lat, s=0.4, c="#233349", alpha=0.35, linewidths=0, zorder=2)

    # #1 place name (実データ 303点, 名前は伏せる)
    top1 = u[u.name == "本町"]
    ax.scatter(top1.lon, top1.lat, s=115, c="#EF4444", alpha=0.22, linewidths=0, zorder=3)
    ax.scatter(top1.lon, top1.lat, s=36, c="#FF3B3B", alpha=0.92, linewidths=0, zorder=4)
    ax.scatter(top1.lon, top1.lat, s=7, c="#FFE4E6", alpha=0.95, linewidths=0, zorder=5)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_scanlines(img, alpha=16, step=4)
    img = add_vignette(img, strength=0.48)
    draw = ImageDraw.Draw(img)

    # Subtle left dark gradient panel for crisp typography
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, 620):
        a = int(215 * (1.0 - x / 620.0) ** 1.3)
        gd.line([(x, 0), (x, H)], fill=(6, 10, 18, a))
    img = Image.alpha_composite(img, grad)
    draw = ImageDraw.Draw(img)

    # Top tag
    draw.rectangle([58, 62, 412, 110], fill=(185, 28, 28, 230))
    draw.text((76, 68), "全国12万7832地名を全集計", font=font(FONT_SANS_BOLD, 26), fill="#FFF5F5")

    # Main headline
    draw_text_shadow(draw, (54, 140), "日本一", font=font(FONT_SANS_BLACK, 118), fill="#FFFFFF", offset=(5, 6))
    draw_text_shadow(draw, (54, 265), "多い地名", font=font(FONT_SANS_BLACK, 112), fill="#FACC15", offset=(5, 6))

    # Redacted mystery box 「■■」
    draw.rounded_rectangle([58, 415, 515, 558], radius=10, fill=(20, 26, 38, 240), outline="#EF4444", width=5)
    draw.text((88, 434), "「", font=font(FONT_SANS_BLACK, 88), fill="#F8FAFC")
    draw.rectangle([182, 442, 392, 532], fill="#EF4444")
    draw.text((228, 446), "？ ？", font=font(FONT_SANS_BLACK, 64), fill="#0B0F17")
    draw.text((406, 434), "」", font=font(FONT_SANS_BLACK, 88), fill="#F8FAFC")

    draw_text_shadow(draw, (62, 595), "北海道から九州まで埋め尽くす正体", font=font(FONT_SANS_BOLD, 31), fill="#CBD5E1", offset=(2, 2))

    out = OUT_DIR / "A-top-dots-dark.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate B: 石川 vs 福井 県境で「町」の読みが真っ二つ
# ---------------------------------------------------------------------------
def make_B(u, pref_hokuriku):
    machi = u[u.name.str.endswith("町") & (u.name.str.len() > 1)]
    m_ma = machi[machi.kana.str.endswith("マチ")]
    m_ch = machi[machi.kana.str.endswith("チヨウ")]

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#0A0F1A")
    ax = fig.add_axes([0.16, -0.02, 0.86, 1.04], facecolor="#0A0F1A")

    draw_pref_layer(ax, pref_hokuriku, facecolor="#141E2E", edgecolor="#475569", lw=1.2, zorder=1)
    # Highlight Ishikawa (17) and Fukui (18) borders cleanly
    ishikawa = [p for p in pref_hokuriku if p[0] == "17"]
    fukui = [p for p in pref_hokuriku if p[0] == "18"]
    draw_pref_layer(ax, ishikawa, facecolor="#24141B", edgecolor="#FCA5A5", lw=1.8, zorder=2)
    draw_pref_layer(ax, fukui, facecolor="#102033", edgecolor="#7DD3FC", lw=1.8, zorder=2)

    ax.scatter(m_ch.lon, m_ch.lat, s=70, c="#38BDF8", alpha=0.22, linewidths=0, zorder=3)
    ax.scatter(m_ch.lon, m_ch.lat, s=24, c="#38BDF8", alpha=0.92, linewidths=0, zorder=4)

    ax.scatter(m_ma.lon, m_ma.lat, s=70, c="#F43F5E", alpha=0.22, linewidths=0, zorder=5)
    ax.scatter(m_ma.lon, m_ma.lat, s=24, c="#FB7185", alpha=0.92, linewidths=0, zorder=6)

    ax.set_xlim(135.25, 137.95)
    ax.set_ylim(35.38, 37.55)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.40)

    # Left gradient mask
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, 580):
        a = int(225 * (1.0 - x / 580.0) ** 1.3)
        gd.line([(x, 0), (x, H)], fill=(8, 12, 22, a))
    img = Image.alpha_composite(img, grad)
    draw = ImageDraw.Draw(img)

    # Left bold copy
    draw.rectangle([52, 54, 420, 106], fill=(250, 204, 21, 240))
    draw.text((70, 61), "「〜町」の読みを地図に塗ると", font=font(FONT_SANS_BLACK, 25), fill="#0B0F17")

    draw_text_shadow(draw, (48, 130), "県境で", font=font(FONT_SANS_BLACK, 108), fill="#FFFFFF", offset=(5, 6))
    draw_text_shadow(draw, (48, 250), "真っ二つ", font=font(FONT_SANS_BLACK, 108), fill="#FACC15", offset=(5, 6))

    # Big color-coded Ishikawa / Fukui badges on map
    # Ishikawa label (to the right of Ishikawa)
    draw.rounded_rectangle([885, 190, 1130, 326], radius=12, fill=(35, 10, 18, 232), outline="#FB7185", width=4)
    draw.text((915, 202), "石川＝", font=font(FONT_SANS_BOLD, 34), fill="#FFE4E6")
    draw.text((912, 246), "マチ", font=font(FONT_SANS_BLACK, 54), fill="#FB7185")

    # Fukui label (lower-center over Fukui, away from bottom-right badge)
    draw.rounded_rectangle([620, 500, 895, 636], radius=12, fill=(10, 24, 42, 232), outline="#38BDF8", width=4)
    draw.text((648, 512), "福井＝", font=font(FONT_SANS_BOLD, 34), fill="#E0F2FE")
    draw.text((645, 556), "チョウ", font=font(FONT_SANS_BLACK, 54), fill="#38BDF8")

    draw_text_shadow(draw, (54, 410), "なぜここで完全に", font=font(FONT_SANS_BOLD, 42), fill="#E2E8F0", offset=(3, 3))
    draw_text_shadow(draw, (54, 468), "反転するのか？", font=font(FONT_SANS_BLACK, 52), fill="#F8FAFC", offset=(3, 3))

    out = OUT_DIR / "B-hokuriku-border.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate C: 東日本「沢」vs 西日本「谷」の列島二分
# ---------------------------------------------------------------------------
def make_C(u, pref_main):
    sawa = u[u.name.str.endswith("沢") | u.name.str.endswith("澤")]
    tani = u[u.name.str.endswith("谷")]

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#0B111C")
    ax = fig.add_axes([0.24, -0.02, 0.78, 1.04], facecolor="#0B111C")
    draw_pref_layer(ax, pref_main, facecolor="#151F2E", edgecolor="#2C3D55", lw=0.65, zorder=1)

    ax.scatter(tani.lon, tani.lat, s=26, c="#3B82F6", alpha=0.25, linewidths=0, zorder=2)
    ax.scatter(tani.lon, tani.lat, s=11, c="#60A5FA", alpha=0.88, linewidths=0, zorder=3)

    ax.scatter(sawa.lon, sawa.lat, s=26, c="#EF4444", alpha=0.25, linewidths=0, zorder=4)
    ax.scatter(sawa.lon, sawa.lat, s=11, c="#FB7185", alpha=0.90, linewidths=0, zorder=5)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, 560):
        a = int(215 * (1.0 - x / 560.0) ** 1.35)
        gd.line([(x, 0), (x, H)], fill=(8, 12, 22, a))
    img = Image.alpha_composite(img, grad)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (52, 68), "東は", font=font(FONT_SANS_BLACK, 82), fill="#F8FAFC", offset=(4, 5))
    draw_text_shadow(draw, (226, 46), "「沢」", font=font(FONT_SANS_BLACK, 118), fill="#FB7185", offset=(5, 6))

    draw_text_shadow(draw, (52, 212), "西は", font=font(FONT_SANS_BLACK, 82), fill="#F8FAFC", offset=(4, 5))
    draw_text_shadow(draw, (226, 190), "「谷」", font=font(FONT_SANS_BLACK, 118), fill="#60A5FA", offset=(5, 6))

    draw.line([(56, 368), (500, 368)], fill="#475569", width=3)

    draw_text_shadow(draw, (54, 396), "日本列島を真っ二つに", font=font(FONT_SANS_BOLD, 42), fill="#E2E8F0", offset=(3, 3))
    draw_text_shadow(draw, (54, 456), "分ける地名の境界線", font=font(FONT_SANS_BLACK, 48), fill="#FACC15", offset=(3, 4))

    draw.rectangle([56, 550, 445, 598], fill=(30, 41, 59, 230), outline="#64748B", width=2)
    draw.text((74, 558), "全国12万地名・公式データ集計", font=font(FONT_SANS_BOLD, 24), fill="#CBD5E1")

    out = OUT_DIR / "C-sawa-vs-tani.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate D: 公的調査ファイル型 — 俗説の打ち消し × 1位黒塗り
# ---------------------------------------------------------------------------
def make_D(u, pref_main):
    bg_hex = "#EDE6D6"
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=bg_hex)
    ax = fig.add_axes([0.42, -0.02, 0.58, 1.04], facecolor=bg_hex)
    draw_pref_layer(ax, pref_main, facecolor="#DFD5C0", edgecolor="#8C806A", lw=0.75, zorder=1)

    top1 = u[u.name == "本町"]
    ax.scatter(top1.lon, top1.lat, s=34, c="#B91C1C", alpha=0.88, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_paper_grain(img, intensity=8)
    draw = ImageDraw.Draw(img)

    # Subtle outer frame like an archival dossier
    draw.rectangle([22, 22, W - 22, H - 22], outline="#6B5E4A", width=2)

    # Header stamp line
    draw.text((54, 46), "全国大字・町名 集計調査票  [N=127,832]", font=font(FONT_SERIF_BOLD, 24), fill="#574C3A")
    draw.line([(54, 86), (620, 86)], fill="#574C3A", width=2)

    # Big title
    draw.text((52, 108), "日本一多い地名", font=font(FONT_SERIF_BLACK, 74), fill="#1C1917")

    # 1st place redacted bar
    draw.rectangle([54, 222, 608, 356], fill="#F7F3E9", outline="#1C1917", width=4)
    draw.text((78, 250), "1位", font=font(FONT_SERIF_BLACK, 64), fill="#B91C1C")
    draw.rectangle([206, 240, 578, 336], fill="#141414")
    draw.text((295, 252), "非 公 開", font=font(FONT_SANS_BLACK, 52), fill="#F5F5F4")

    # Crossed-out myths
    myths = [
        ("「中村」", 392),
        ("「山田」", 476),
    ]
    for label, yy in myths:
        draw.text((66, yy), label, font=font(FONT_SERIF_BLACK, 60), fill="#57534E")
        # Bold crimson strikethrough + X
        draw.line([(62, yy + 48), (336, yy + 48)], fill="#B91C1C", width=8)
        draw.text((352, yy + 10), "× 違った", font=font(FONT_SANS_BLACK, 44), fill="#B91C1C")

    # Bottom kicker
    draw.rectangle([54, 586, 608, 654], fill="#1C1917")
    draw.text((76, 598), "上位11位に山も川も入っていない", font=font(FONT_SANS_BOLD, 34), fill="#FACC15")

    out = OUT_DIR / "D-myth-redacted.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate E: 「〜新田」が東に偏る夜間地図
# ---------------------------------------------------------------------------
def make_E(u, pref_main):
    sh = u[u.name.str.endswith("新田")]

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#070B12")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#070B12")
    draw_pref_layer(ax, pref_main, facecolor="#101722", edgecolor="#233146", lw=0.65, zorder=1)

    ax.scatter(u.lon, u.lat, s=0.35, c="#334155", alpha=0.35, linewidths=0, zorder=2)
    ax.scatter(sh.lon, sh.lat, s=65, c="#10B981", alpha=0.22, linewidths=0, zorder=3)
    ax.scatter(sh.lon, sh.lat, s=18, c="#34D399", alpha=0.92, linewidths=0, zorder=4)
    ax.scatter(sh.lon, sh.lat, s=4, c="#FEF08A", alpha=0.95, linewidths=0, zorder=5)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.46)

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, 600):
        a = int(215 * (1.0 - x / 600.0) ** 1.35)
        gd.line([(x, 0), (x, H)], fill=(6, 10, 16, a))
    img = Image.alpha_composite(img, grad)
    draw = ImageDraw.Draw(img)

    draw.rectangle([54, 62, 415, 112], fill=(16, 185, 129, 235))
    draw.text((74, 69), "全国1,103か所を地図に塗ると", font=font(FONT_SANS_BLACK, 24), fill="#06120E")

    draw_text_shadow(draw, (48, 138), "西日本に", font=font(FONT_SANS_BLACK, 104), fill="#FFFFFF", offset=(5, 6))
    draw_text_shadow(draw, (48, 256), "ほぼ無い!?", font=font(FONT_SANS_BLACK, 102), fill="#FACC15", offset=(5, 6))

    draw.rounded_rectangle([54, 410, 550, 536], radius=10, fill=(10, 32, 26, 230), outline="#34D399", width=4)
    draw.text((74, 430), "「〜新田」の謎", font=font(FONT_SANS_BLACK, 58), fill="#6EE7B7")

    draw_text_shadow(draw, (58, 578), "なぜ東日本だけに集中したのか", font=font(FONT_SANS_BOLD, 34), fill="#CBD5E1", offset=(2, 2))

    out = OUT_DIR / "E-shinden-east.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate F: 静かな違和感型 — あなたの町はマチかチョウか
# ---------------------------------------------------------------------------
def make_F(u, pref_main):
    machi = u[u.name.str.endswith("町") & (u.name.str.len() > 1)]
    m_ma = machi[machi.kana.str.endswith("マチ")]
    m_ch = machi[machi.kana.str.endswith("チヨウ")]

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#141A22")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#141A22")
    draw_pref_layer(ax, pref_main, facecolor="#1E2733", edgecolor="#3A495E", lw=0.65, zorder=1)

    ax.scatter(m_ch.lon, m_ch.lat, s=7, c="#60A5FA", alpha=0.82, linewidths=0, zorder=2)
    ax.scatter(m_ma.lon, m_ma.lat, s=7, c="#F87171", alpha=0.86, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.38)

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, 620):
        a = int(220 * (1.0 - x / 620.0) ** 1.35)
        gd.line([(x, 0), (x, H)], fill=(18, 24, 32, a))
    img = Image.alpha_composite(img, grad)
    draw = ImageDraw.Draw(img)

    draw.text((58, 74), "あなたの町は、どっち？", font=font(FONT_SERIF_BOLD, 38), fill="#CBD5E1")

    draw_text_shadow(draw, (52, 152), "マチ", font=font(FONT_SERIF_BLACK, 134), fill="#F87171", offset=(4, 5))
    draw.text((356, 212), "か", font=font(FONT_SERIF_BOLD, 56), fill="#94A3B8")
    draw_text_shadow(draw, (52, 314), "チョウ", font=font(FONT_SERIF_BLACK, 134), fill="#60A5FA", offset=(4, 5))
    draw.text((488, 374), "か。", font=font(FONT_SERIF_BOLD, 56), fill="#94A3B8")

    draw.line([(58, 500), (500, 500)], fill="#475569", width=2)
    draw.text((58, 526), "日本一多い地名と全国12万件の地図", font=font(FONT_SANS_BOLD, 30), fill="#E2E8F0")

    out = OUT_DIR / "F-your-town-machi.jpg"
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
    u = pd.read_parquet(OAZA)
    u["kana"] = u["kana"].fillna("")
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")

    pref_main = load_pref_geoms(con, tol=0.015)
    pref_hokuriku = load_pref_geoms(con, tol=0.004, pref_codes=["15", "16", "17", "18", "20", "21", "25", "26"])

    make_A(u, pref_main)
    make_B(u, pref_hokuriku)
    make_C(u, pref_main)
    make_D(u, pref_main)
    make_E(u, pref_main)
    make_F(u, pref_main)

    paths = sorted(p for p in OUT_DIR.glob("*.jpg"))
    make_contact_sheet(paths)


if __name__ == "__main__":
    main()
