"""確認用の図を作る。01_list.py と 02_population.py の後に実行する。

再現の手順 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/expo-sites-today/trial/03_figures.py
県の形は tmp/.cache/former-rail-yards/pref.parquet (令和2年国勢調査の境界データを加工した物、作り方は former-rail-yards の 04_figures.py) を読むだけに使う。
出る物: out/map.png、years.png、sizes.png、use.png、population.png、photo_*.png (各 1 MB 以下)
"""
import csv, math, sys
from collections import Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont
from tiles import crop
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
BG, LAND, INK, SUB = "#10141c", "#2b3342", "#e8ebf0", "#aab4c4"
COL = {"公園": "#6fd66f", "会議場や展示場": "#4fc3f7", "店": "#ff9f43", "工場や物流": "#ba8cff", "新しい街": "#ff6b8b", "港や空き地": "#f4e06a", "そのほか": "#b9c2d0"}
LAB = {"公園": "公園や城や競技場", "新しい街": "新しい街 (混ざる)", "そのほか": "そのほか (役所、住宅など)"}
R = list(csv.DictReader(open(HERE.parent / "research/expos.csv")))
CR = "一覧は乃村工藝社「博覧会資料COLLECTION」などから作成 (30日以上、30万人以上、1970〜2005年。同じ会場を2回使った4件を含む)"
cls = lambda r: r["now_class"] if r["now_class"] in COL else "そのほか"

def shrink(p):
    im = Image.open(p).convert("RGB")
    if p.stat().st_size > 1_000_000:
        im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(p, optimize=True)
    while p.stat().st_size > 1_000_000:
        im = im.resize((int(im.width * .9), int(im.height * .9)), Image.LANCZOS)
        im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(p, optimize=True)
    print(p.name, Image.open(p).size, p.stat().st_size)

def save(fig, n):
    fig.savefig(OUT / n, facecolor=BG); plt.close(fig); shrink(OUT / n)

def draw_map():
    import geopandas as gpd
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    ax = fig.add_axes([.24, 0, .76, 1], facecolor=BG)
    gpd.read_parquet(HERE.parents[3] / "tmp/.cache/former-rail-yards/pref.parquet").plot(ax=ax, color=LAND, edgecolor="#3b465a", linewidth=.5)
    ox, oy = 14.5, 9.5  # 沖縄は枠に入れる
    for r in sorted(R, key=lambda r: -float(r["visitors"])):
        lo, la = float(r["lon"]), float(r["lat"])
        if la < 28: lo, la = 131.5, 42.6
        ax.plot(lo, la, "o", ms=6 + math.sqrt(float(r["visitors"]) / 1e4) * .62, color=COL[cls(r)], mec=BG, mew=1.2, alpha=.9)
    ax.text(131.5, 41.7, "沖縄 (海洋博)", color=INK, fontsize=18, ha="center")
    ax.plot([129.6, 133.4, 133.4, 129.6, 129.6], [41.3, 41.3, 43.6, 43.6, 41.3], color="#5b677c", lw=1)
    ax.set(xlim=(128.6, 145.9), ylim=(31, 45.6), aspect=1.24); ax.axis("off")
    fig.text(.025, .92, "72の博覧会の会場は、いま何になっている？", fontsize=38, color=INK)
    c = Counter(map(cls, R)); y = .80
    for k in COL:
        fig.text(.025, y, "●", fontsize=28, color=COL[k], va="center"); fig.text(.05, y, f"{LAB.get(k, k)}  {c[k]}", fontsize=23, color=INK, va="center"); y -= .056
    fig.text(.025, y - .01, "丸が大きいほど、入場者が多い", fontsize=18, color=SUB)
    fig.text(.025, .035, CR.replace(" (30日", "\n(30日") + "\n使い道は施設と自治体の資料、OpenStreetMap、空中写真で確認\n© OpenStreetMap contributors (ODbL)\n海岸線は令和2年国勢調査の境界データを加工", fontsize=14, color=SUB)
    save(fig, "map.png")

def draw_years():
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100, facecolor=BG); fig.subplots_adjust(.05, .13, .97, .84); ax.set_facecolor(BG)
    c = Counter(int(r["year"]) for r in R); i = Counter(int(r["year"]) for r in R if r["kind"] == "国際")
    for y in range(1970, 2006):
        for k in range(c[y]):
            ax.add_patch(plt.Rectangle((y - .4, k + .05), .8, .9, color="#ff9f43" if k < i[y] else "#4fc3f7"))
        if c[y]: ax.text(y, c[y] + .15, str(c[y]), ha="center", color=INK, fontsize=22)
    ax.annotate("1981年 神戸\nポートピア'81\n1610万人", (1981, 1.7), (1978.2, 5.2), fontsize=24, color=INK, ha="center", arrowprops=dict(arrowstyle="-", color=SUB))
    ax.text(1989.6, 11.1, "1988年 いちばん多い", fontsize=26, color=INK)
    ax.text(1998, 7.2, "■ 地方の博覧会", fontsize=26, color="#4fc3f7"); ax.text(1998, 6.4, "■ 国際博覧会", fontsize=26, color="#ff9f43")
    ax.set(xlim=(1969.2, 2005.8), ylim=(0, 13)); ax.set_yticks([]); ax.set_xticks(range(1970, 2006, 5)); ax.tick_params(colors=INK, labelsize=24)
    for s in ax.spines.values(): s.set_visible(False)
    fig.text(.05, .9, "博覧会は、1986年からの5年に33 (72のうち)", fontsize=40, color=INK); fig.text(.05, .03, CR + "。海をはさむ2つの会場は別々に数えた", fontsize=16, color=SUB)
    save(fig, "years.png")

def draw_sizes():
    pick = ["600", "166", "459", "321", "160", "341", "422", "424"]
    D = {r["code"]: r for r in R}
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG); ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
    x = 60
    names = {"600": "大阪 1970", "166": "大阪の花博 1990", "459": "つくば 1985", "321": "横浜 1989", "160": "福岡 1989", "422": "岐阜 1988", "341": "富山 1992", "424": "高山 1988"}
    k = 21.5  # 1ha の一辺 100m を何 px にするか
    for c in pick:
        ha = float(D[c]["ha"]); w = math.sqrt(ha) * k
        ax.add_patch(plt.Rectangle((x, 300), w, w, color=COL[cls(D[c])])); cx = x + w / 2
        ax.text(cx, 270, names[c].replace(" ", "\n"), ha="center", va="top", color=INK, fontsize=20); ax.text(cx, 300 + w + 14, f"{ha:g} ha", ha="center", color=INK, fontsize=20)
        x += max(w, 130) + 42
    ax.plot([60, 60 + 10 * k], [130, 130], color=INK, lw=4); ax.text(60, 95, "1 km", color=INK, fontsize=20, va="top")
    ax.set(xlim=(0, 1920), ylim=(0, 1080)); ax.axis("off")
    fig.text(.03, .9, "会場の広さを、同じ縮尺の四角でくらべる", fontsize=38, color=INK)
    fig.text(.03, .855, "四角の形は本当の形ではなく、広さだけを合わせた", fontsize=18, color=SUB)
    fig.text(.2, .055, CR.split(" (30日")[0] + "。高山は岐阜新聞 (2023年12月25日)", fontsize=15, color=SUB)
    save(fig, "sizes.png")

def draw_use():
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100, facecolor=BG); fig.subplots_adjust(.25, .1, .95, .82); ax.set_facecolor(BG)
    for n, (k, _) in enumerate(sorted(Counter(map(cls, R)).items(), key=lambda t: (t[0] == "そのほか", -t[1]))):
        x = 0
        for st, al in (("強", 1), ("中", .6), ("弱", .28)):
            v = sum(cls(r) == k and r["strength"] == st for r in R); ax.barh(-n, v, left=x, color=COL[k], alpha=al, height=.72); x += v
        ax.text(x + .4, -n, f"{x}", va="center", fontsize=28, color=INK); ax.text(-.5, -n, LAB.get(k, k), ha="right", va="center", fontsize=25, color=INK)
    ax.set(xlim=(0, 45)); ax.axis("off")
    fig.text(.04, .9, "72の博覧会の会場のいま。いちばん多いのは公園", fontsize=40, color=INK)
    fig.text(.5, .22, "色が濃い = 施設や自治体の資料で確認\n中くらい = 二次の資料と空中写真が合う\nうすい = 場所か使い道がはっきりしない", fontsize=22, color=SUB); fig.text(.04, .04, CR, fontsize=16, color=SUB)
    save(fig, "use.png")

def draw_population():
    q = list(csv.DictReader(open(HERE.parent / "research/population.csv"))); Y = [1970, 1975, 1980, 1985, 1990, 1995, 2000, 2010, 2020]
    fig, axs = plt.subplots(1, 3, figsize=(19.2, 10.8), dpi=100, facecolor=BG); fig.subplots_adjust(.05, .13, .97, .76, wspace=.18)
    for ax, (g, ey) in zip(axs, (("つくば市", 1985), ("三田市", 1988), ("伊勢市", 1994))):
        ax.set_facecolor(BG)
        for r in q:
            if r["group"] == g:
                me = r["role"] == "会場"; v = [float(r[f"p{y}"]) / float(r["pop_base"]) * 100 for y in Y]
                ax.plot(Y, v, color="#ff9f43" if me else "#7c8aa3", lw=6 if me else 2.5, zorder=3 if me else 2)
        ax.axvline(ey, color="#4fc3f7", lw=2, ls="--"); ax.set_ylim(35, 290); ax.set_xticks([1970, 1990, 2020]); ax.tick_params(colors=INK, labelsize=20)
        ax.set_title(f"{g} (博覧会は{ey}年)", color=INK, fontsize=26, pad=16)
        for s in ax.spines.values(): s.set_color("#3b465a")
    fig.text(.05, .92, "会場の街の人口は、似た街より増えた？", fontsize=40, color=INK)
    fig.text(.05, .86, "オレンジ = 会場の街。灰色 = 同じ県で、前の国勢調査の人口が近い5つの市。前の国勢調査を100とした", fontsize=20, color=SUB)
    fig.text(.05, .035, "国勢調査 (2020年の区域に組み替え、uub.jp の集計)。つくばと三田は、博覧会の前から街の開発が決まっていた", fontsize=16, color=SUB)
    save(fig, "population.png")

PH = {"fukuoka": ("福岡 シーサイドももち (アジア太平洋博覧会、1989年)", 33.5930, 130.3520, 1500, 17),
      "yokohama": ("横浜 みなとみらい21 (横浜博覧会、1989年)", 35.4580, 139.6340, 1900, 16),
      "gifu": ("岐阜メモリアルセンター (ぎふ中部未来博覧会、1988年)", 35.4414, 136.7638, 800, 17),
      "okazaki": ("岡崎 (葵博・岡崎'87、1987年)", 34.9242, 137.2160, 900, 17),
      "hiroshima": ("広島 西区扇 (海と島の博覧会、1989年)", 34.3700, 132.4050, 1100, 17)}

def draw_photo(n):
    t, la, lo, w, z = PH[n]; S = 620
    im = Image.new("RGB", (1920, 860), BG); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(FONT, s)
    d.text((20, 18), t, font=F(42), fill=INK)
    for i, (l, y) in enumerate((("gazo1", "1974〜78年"), ("gazo4", "1987〜90年"), ("seamlessphoto", "いま (最新の写真)"))):
        c, g = crop(l, lo, la, w, S, z); assert g, l
        x = 20 + i * (S + 10); im.paste(c, (x, 140)); d.text((x, 88), y, font=F(32), fill="#ff9f43")
    b = 500 if w > 1000 else 200; px = b / w * S
    d.rectangle((40, 736, 40 + px, 742), fill="white"); d.text((40, 698), f"{b} m", font=F(26), fill="white", stroke_width=3, stroke_fill="black")
    d.text((20, 790), "国土地理院 地理院タイル (空中写真) を加工。上が北", font=F(24), fill=SUB)
    im.save(OUT / f"photo_{n}.png"); shrink(OUT / f"photo_{n}.png")

if __name__ == "__main__":
    a = sys.argv[1:] or ["map", "years", "sizes", "use", "population", *PH]
    for k in a:
        draw_photo(k) if k in PH else globals()["draw_" + k]()
