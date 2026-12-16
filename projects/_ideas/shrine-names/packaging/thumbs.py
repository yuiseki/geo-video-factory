"""Generate 6 Packaging thumbnail candidates (1280x720) + _small.png contact sheet
for shrine-names from real OSM classified shrine data + prefectures.parquet.

Usage:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas \
    --with matplotlib --with shapely --with pyarrow --with pillow \
    python projects/_ideas/shrine-names/packaging/thumbs.py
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
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory")
SHRINES = ROOT / "tmp/.cache/shrine-names/shrines_classified.parquet"
PREFS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet")
OUT_DIR = ROOT / "projects/_ideas/shrine-names/thumbnails/candidates"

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


def add_vignette(img, strength=0.42):
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.5) / (W * 0.55)
    ny = (yy - H * 0.5) / (H * 0.55)
    r = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.4)
    alpha = np.clip((r - 0.55) / 0.85, 0.0, 1.0) ** 1.8 * strength
    overlay = np.zeros((H, W, 4), dtype=np.uint8)
    overlay[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(overlay))


def add_paper_grain(img, intensity=8):
    rng = np.random.default_rng(77)
    noise = rng.integers(-intensity, intensity + 1, size=(H, W, 1), dtype=np.int16)
    arr = np.array(img.convert("RGB"), dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert("RGBA")


def left_gradient(img, width=620, color=(8, 11, 18), max_alpha=228):
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, width):
        a = int(max_alpha * (1.0 - x / float(width)) ** 1.3)
        gd.line([(x, 0), (x, H)], fill=(color[0], color[1], color[2], a))
    return Image.alpha_composite(img, grad)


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


def draw_geoms(ax, geoms, facecolor, edgecolor, lw=0.65, alpha=1.0, zorder=1):
    patches = []
    for g in geoms:
        patches.extend(geom_to_patches(g))
    if not patches:
        return
    pc = PatchCollection(patches, facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, alpha=alpha, zorder=zorder)
    ax.add_collection(pc)


def fig_to_pil(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


# A: 稲荷 (朱) vs 八幡 (金青) の列島2色マップ
def make_A(df, pref_geoms):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#090D16")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#090D16")
    draw_geoms(ax, [g for _, g in pref_geoms], facecolor="#141C2B", edgecolor="#2A3A52", lw=0.65, zorder=1)

    hachi = df[df["kei"] == "八幡"]
    inari = df[df["kei"] == "稲荷"]
    ax.scatter(hachi.lon, hachi.lat, s=26, c="#38BDF8", alpha=0.20, linewidths=0, zorder=2)
    ax.scatter(hachi.lon, hachi.lat, s=8, c="#60A5FA", alpha=0.88, linewidths=0, zorder=3)
    ax.scatter(inari.lon, inari.lat, s=26, c="#EF4444", alpha=0.22, linewidths=0, zorder=4)
    ax.scatter(inari.lon, inari.lat, s=8, c="#FF4D4D", alpha=0.90, linewidths=0, zorder=5)

    ax.set_xlim(128.3, 146.5); ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22); ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)
    img = left_gradient(img, width=620, color=(8, 11, 18), max_alpha=230)
    draw = ImageDraw.Draw(img)

    draw.rectangle([52, 58, 438, 108], fill=(220, 38, 38, 235))
    draw.text((74, 65), "全国8万社の神社を地図に塗ると", font=font(FONT_SANS_BOLD, 24), fill="#FFF5F5")

    draw_text_shadow(draw, (48, 134), "稲荷", font=font(FONT_SANS_BLACK, 128), fill="#FF4D4D")
    draw_text_shadow(draw, (318, 188), "vs", font=font(FONT_SANS_BLACK, 64), fill="#FACC15")
    draw_text_shadow(draw, (48, 286), "八幡", font=font(FONT_SANS_BLACK, 128), fill="#60A5FA")

    draw.line([(54, 448), (540, 448)], fill="#475569", width=3)
    draw_text_shadow(draw, (52, 476), "日本一多い神社は", font=font(FONT_SANS_BOLD, 44), fill="#FFFFFF")
    draw_text_shadow(draw, (52, 534), "数え方で逆転する!?", font=font(FONT_SANS_BLACK, 48), fill="#FACC15")

    out = OUT_DIR / "A-inari-vs-hachiman.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# B: 都道府県「神様勢力図」塗り分けマップ
def make_B(df, pref_geoms):
    named = df[~df["kei"].isin(["その他", "名前なし"])]
    top_by_pref = (
        named.groupby(["pref_code", "kei"]).size()
        .reset_index(name="n")
        .sort_values(["pref_code", "n"], ascending=[True, False])
        .drop_duplicates("pref_code")
        .set_index("pref_code")["kei"]
        .to_dict()
    )
    palette = {
        "稲荷": "#EF4444",
        "八幡": "#3B82F6",
        "天神 (天満)": "#A855F7",
        "神明 (伊勢)": "#F59E0B",
        "諏訪": "#10B981",
        "鹿島・香取": "#F97316",
        "三島・大山祇": "#06B6D4",
    }

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#0B101A")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#0B101A")

    for pcode, geom in pref_geoms:
        fam = top_by_pref.get(pcode, "その他")
        col = palette.get(fam, "#64748B")
        draw_geoms(ax, [geom], facecolor=col, edgecolor="#0B101A", lw=0.75, alpha=0.92, zorder=2)

    ax.set_xlim(128.3, 146.5); ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22); ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.38)
    img = left_gradient(img, width=620, color=(9, 14, 24), max_alpha=230)
    draw = ImageDraw.Draw(img)

    draw.rectangle([52, 56, 396, 108], fill=(250, 204, 21, 240))
    draw.text((74, 63), "47都道府県 最多系統マップ", font=font(FONT_SANS_BLACK, 25), fill="#090D16")

    draw_text_shadow(draw, (48, 134), "神様の", font=font(FONT_SANS_BLACK, 118), fill="#FFFFFF")
    draw_text_shadow(draw, (48, 268), "勢力図", font=font(FONT_SANS_BLACK, 126), fill="#FACC15")

    # Compact color legend chips on left
    chips = [
        ("#EF4444", "稲荷"), ("#3B82F6", "八幡"), ("#A855F7", "天神"),
        ("#F59E0B", "神明"), ("#10B981", "諏訪"),
    ]
    cx, cy = 54, 444
    for col, lbl in chips:
        draw.rounded_rectangle([cx, cy, cx + 104, cy + 44], radius=6, fill=col)
        draw.text((cx + 22, cy + 6), lbl, font=font(FONT_SANS_BLACK, 26), fill="#FFFFFF")
        cx += 114
        if cx > 460:
            cx = 54
            cy += 56

    draw_text_shadow(draw, (54, 578), "全国8万社で日本列島が割れた", font=font(FONT_SANS_BOLD, 34), fill="#E2E8F0")

    out = OUT_DIR / "B-pref-territory-map.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# C: お稲荷さん主役 — 朱色に染まる日本列島
def make_C(df, pref_geoms):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#0B0709")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#0B0709")
    draw_geoms(ax, [g for _, g in pref_geoms], facecolor="#1A1215", edgecolor="#3A252A", lw=0.65, zorder=1)

    inari = df[df["kei"] == "稲荷"]
    ax.scatter(inari.lon, inari.lat, s=45, c="#DC2626", alpha=0.22, linewidths=0, zorder=2)
    ax.scatter(inari.lon, inari.lat, s=12, c="#FF3B30", alpha=0.92, linewidths=0, zorder=3)
    ax.scatter(inari.lon, inari.lat, s=3, c="#FFE4E6", alpha=0.95, linewidths=0, zorder=4)

    ax.set_xlim(128.3, 146.5); ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22); ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.45)
    img = left_gradient(img, width=630, color=(12, 6, 8), max_alpha=232)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (52, 74), "なぜ", font=font(FONT_SERIF_BLACK, 82), fill="#F8FAFC")
    draw_text_shadow(draw, (46, 174), "お稲荷さん", font=font(FONT_SERIF_BLACK, 108), fill="#FF453A")
    draw_text_shadow(draw, (52, 312), "はこんなに", font=font(FONT_SERIF_BLACK, 82), fill="#FFFFFF")
    draw_text_shadow(draw, (52, 412), "身近なのか？", font=font(FONT_SERIF_BLACK, 90), fill="#FACC15")

    draw.line([(56, 540), (540, 540)], fill="#DC2626", width=3)
    draw.text((56, 566), "全国8万社の神社データで徹底検証", font=font(FONT_SANS_BOLD, 30), fill="#E2E8F0")

    out = OUT_DIR / "C-why-inari-everywhere.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# D: 公的調査ファイル型 — 1位が食い違う謎
def make_D(df, pref_geoms):
    bg = "#EDE6D6"
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=bg)
    ax = fig.add_axes([0.42, -0.02, 0.58, 1.04], facecolor=bg)
    draw_geoms(ax, [g for _, g in pref_geoms], facecolor="#DFD5C0", edgecolor="#8C806A", lw=0.75, zorder=1)

    hachi = df[df["kei"] == "八幡"]
    inari = df[df["kei"] == "稲荷"]
    ax.scatter(hachi.lon, hachi.lat, s=8, c="#1D4ED8", alpha=0.65, linewidths=0, zorder=2)
    ax.scatter(inari.lon, inari.lat, s=8, c="#B91C1C", alpha=0.72, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5); ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22); ax.axis("off")

    img = fig_to_pil(fig)
    img = add_paper_grain(img, intensity=8)
    draw = ImageDraw.Draw(img)

    draw.rectangle([22, 22, W - 22, H - 22], outline="#6B5E4A", width=2)
    draw.text((54, 46), "全国神社系統 対照調査票  [総数 80,570社]", font=font(FONT_SERIF_BOLD, 24), fill="#574C3A")
    draw.line([(54, 86), (620, 86)], fill="#574C3A", width=2)

    draw.text((52, 112), "日本一多い神社", font=font(FONT_SERIF_BLACK, 74), fill="#1C1917")

    draw.rectangle([54, 228, 608, 338], fill="#F7F3E9", outline="#B91C1C", width=4)
    draw.text((76, 250), "宗教年鑑・地図", font=font(FONT_SANS_BOLD, 34), fill="#57534E")
    draw.text((352, 242), "→ 稲荷？", font=font(FONT_SERIF_BLACK, 54), fill="#B91C1C")

    draw.rectangle([54, 360, 608, 470], fill="#F7F3E9", outline="#1D4ED8", width=4)
    draw.text((76, 382), "神社本庁調査", font=font(FONT_SANS_BOLD, 34), fill="#57534E")
    draw.text((352, 374), "→ 八幡？", font=font(FONT_SERIF_BLACK, 54), fill="#1D4ED8")

    draw.text((56, 502), "なぜ公式データで1位が食い違う？", font=font(FONT_SERIF_BOLD, 33), fill="#1C1917")

    draw.rectangle([54, 582, 608, 650], fill="#1C1917")
    draw.text((88, 594), "鍵は「神社の大きさ」にあった", font=font(FONT_SANS_BOLD, 32), fill="#FACC15")

    out = OUT_DIR / "D-archive-mismatch.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# E: 埼玉・東京ズーム — 川を境にすみ分ける神々
def make_E(df, kanto_prefs):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#080D16")
    ax = fig.add_axes([0.32, -0.02, 0.70, 1.04], facecolor="#080D16")
    draw_geoms(ax, [g for _, g in kanto_prefs], facecolor="#121B28", edgecolor="#334155", lw=1.0, zorder=1)

    hikawa = df[df["name"].fillna("").str.contains("氷川")]
    katori = df[df["name"].fillna("").str.contains("香取")]
    hisaizu = df[df["name"].fillna("").str.contains("久伊豆")]

    ax.scatter(hikawa.lon, hikawa.lat, s=110, c="#38BDF8", alpha=0.25, linewidths=0, zorder=2)
    ax.scatter(hikawa.lon, hikawa.lat, s=36, c="#38BDF8", alpha=0.95, linewidths=0, zorder=3)
    ax.scatter(katori.lon, katori.lat, s=110, c="#F59E0B", alpha=0.25, linewidths=0, zorder=4)
    ax.scatter(katori.lon, katori.lat, s=36, c="#FBBF24", alpha=0.95, linewidths=0, zorder=5)
    ax.scatter(hisaizu.lon, hisaizu.lat, s=48, c="#F43F5E", alpha=0.95, linewidths=0, zorder=6)

    ax.set_xlim(139.25, 140.20); ax.set_ylim(35.55, 36.22)
    ax.set_aspect(1.22); ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)
    img = left_gradient(img, width=600, color=(7, 11, 19), max_alpha=232)
    draw = ImageDraw.Draw(img)

    draw.rectangle([52, 56, 396, 106], fill=(56, 189, 248, 235))
    draw.text((74, 63), "埼玉・東京 神社分布ズーム", font=font(FONT_SANS_BLACK, 25), fill="#08121E")

    draw_text_shadow(draw, (48, 134), "川を境に", font=font(FONT_SANS_BLACK, 108), fill="#FFFFFF")
    draw_text_shadow(draw, (48, 260), "神様が分かれる", font=font(FONT_SANS_BLACK, 82), fill="#FACC15")

    draw.rounded_rectangle([54, 400, 270, 488], radius=10, fill=(10, 28, 46, 235), outline="#38BDF8", width=4)
    draw.text((88, 412), "西＝氷川", font=font(FONT_SANS_BLACK, 42), fill="#38BDF8")

    draw.rounded_rectangle([292, 400, 508, 488], radius=10, fill=(36, 24, 8, 235), outline="#FBBF24", width=4)
    draw.text((326, 412), "東＝香取", font=font(FONT_SANS_BLACK, 42), fill="#FBBF24")

    draw_text_shadow(draw, (56, 536), "全国8万社の地図に隠れた境界線", font=font(FONT_SANS_BOLD, 32), fill="#CBD5E1")

    out = OUT_DIR / "E-hikawa-saitama.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# F: 静かな違和感型 — あなたの地元の神社は何系？
def make_F(df, pref_geoms):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#111620")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#111620")
    draw_geoms(ax, [g for _, g in pref_geoms], facecolor="#1B2331", edgecolor="#36465C", lw=0.65, zorder=1)

    layers = [
        ("諏訪", "#10B981"), ("神明 (伊勢)", "#F59E0B"),
        ("天神 (天満)", "#A855F7"), ("八幡", "#60A5FA"), ("稲荷", "#F87171"),
    ]
    for fam, col in layers:
        sub = df[df["kei"] == fam]
        ax.scatter(sub.lon, sub.lat, s=6.5, c=col, alpha=0.80, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5); ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22); ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.40)
    img = left_gradient(img, width=630, color=(15, 20, 30), max_alpha=228)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (56, 98), "初詣の前に知りたい", font=font(FONT_SERIF_BOLD, 44), fill="#CBD5E1")
    draw_text_shadow(draw, (52, 184), "あなたの地元の", font=font(FONT_SERIF_BLACK, 74), fill="#F8FAFC")
    draw_text_shadow(draw, (52, 294), "神社は何系？", font=font(FONT_SERIF_BLACK, 96), fill="#FACC15")

    draw.line([(58, 448), (520, 448)], fill="#475569", width=2)
    draw.text((58, 480), "全国8万社の名前を地図に塗ってみた", font=font(FONT_SANS_BOLD, 30), fill="#E2E8F0")

    out = OUT_DIR / "F-your-shrine.jpg"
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
    df = pd.read_parquet(SHRINES)
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")

    pref_geoms = [
        (r[0], shapely.from_wkb(bytes(r[1])))
        for r in con.execute(
            f"SELECT pref_code, ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.015)) FROM read_parquet('{PREFS}')"
        ).fetchall()
        if r[1] is not None
    ]
    kanto_prefs = [
        (r[0], shapely.from_wkb(bytes(r[1])))
        for r in con.execute(
            f"SELECT pref_code, ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.002)) "
            f"FROM read_parquet('{PREFS}') WHERE pref_code IN ('08','11','12','13','14')"
        ).fetchall()
        if r[1] is not None
    ]

    make_A(df, pref_geoms)
    make_B(df, pref_geoms)
    make_C(df, pref_geoms)
    make_D(df, pref_geoms)
    make_E(df, kanto_prefs)
    make_F(df, pref_geoms)

    paths = sorted(p for p in OUT_DIR.glob("*.jpg"))
    make_contact_sheet(paths)


if __name__ == "__main__":
    main()
