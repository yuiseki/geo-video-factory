"""図を描く。使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/wartime-removed-railways/trial/03_figures.py <natural-earth の ne_10m_land.parquet>
"""
import csv, importlib.util, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.font_manager as fm
import numpy as np, pyarrow.parquet as pq, shapely, shapely.wkb as W
from matplotlib.lines import Line2D
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
FT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; fm.fontManager.addfont(FT)
plt.rcParams["font.family"] = fm.FontProperties(fname=FT).get_name()
RUN, LOST, NO, INK, LAND, BG = "#0B7A75", "#8A63B8", "#D1495B", "#222222", "#E9EDE6", "#FFFFFF"
L = list(csv.DictReader(open(os.path.join(HERE, "../research/lines.csv"))))
def state(r):
    if r["戻り"] == "戻らない": return 2
    return 1 if "廃止" in r["いま"] and "走る" not in r["いま"] and "田沢湖線" not in r["いま"] else 0
COL = [RUN, LOST, NO]; NAME = ["戻って、いまも (一部でも) 走る", "戻ったが、その後に消えた", "鉄道では戻らなかった"]
S = [r for r in L if r["種類"] != "単線化"]; n = [sum(state(r) == k for r in S) for k in range(3)]; print("状態", n, len(S))
for k in ("国鉄", "私鉄", "ケーブルカー"): print(k, [sum(state(r) == i for r in S if r["種類"] == k) for i in range(3)])
# 1 全国の地図
t = pq.read_table(sys.argv[1]); gc = [c for c in t.column_names if "geom" in c.lower() or "wkb" in c.lower()][0]
g = shapely.union_all([W.loads(b) for b in t[gc].to_pylist()]).intersection(shapely.box(128, 30, 149, 46.5))
g = shapely.union_all([p for p in shapely.get_parts(g) if not (p.intersects(shapely.Point(135, 48).buffer(4)) or p.intersects(shapely.Point(128.2, 36.5).buffer(0.8)) or p.bounds[3] > 45.9)])
fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG); ax = fig.add_axes([0.30, 0, 0.70, 1])
def draw(ax, box, s, lw):
    for p in shapely.get_parts(g.intersection(shapely.box(box[0]-1, box[2]-1, box[1]+1, box[3]+1))): ax.fill(*p.exterior.xy, fc=LAND, ec="#9AA39A", lw=0.7)
    for r in sorted(S, key=lambda r: -state(r)):
        x = [float(r["lon1"]), float(r["lon2"])]; y = [float(r["lat1"]), float(r["lat2"])]; c = COL[state(r)]
        ax.plot(x, y, color=c, lw=lw, solid_capstyle="round", zorder=4)
        ax.scatter([sum(x)/2], [sum(y)/2], s=s, c=c, marker={"国鉄": "s", "私鉄": "o", "ケーブルカー": "^"}[r["種類"]], ec="white", lw=0.9, zorder=5)
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect(1.24); ax.set_xticks([]); ax.set_yticks([])
B = (129.3, 146, 31, 45.8); draw(ax, B, 95, 3)
for sp in ax.spines.values(): sp.set_visible(False)
K = (134.9, 136.95, 34.3, 35.45); ax.add_patch(plt.Rectangle((K[0], K[2]), K[1]-K[0], K[3]-K[2], fill=False, ec=INK, lw=1.5, zorder=6))
bx = fig.add_axes([0.02, 0.05, 0.40, 0.44]); draw(bx, K, 150, 4); bx.set_facecolor(BG)
for sp in bx.spines.values(): sp.set_color(INK)
bx.text(0.015, 0.965, "近畿の拡大", transform=bx.transAxes, fontsize=19, va="top", color=INK)
fig.text(0.025, 0.93, "戦争中に止められた鉄道 89 件", fontsize=38, color=INK)
fig.text(0.025, 0.885, "1941〜1945 年。単線にされた 13 件はのぞく", fontsize=17, color="#555555")
for k in range(3):
    fig.text(0.028, 0.80-k*0.062, f"{n[k]} 件", fontsize=33, color=COL[k]); fig.text(0.115, 0.805-k*0.062, NAME[k], fontsize=23, color=INK)
fig.legend(handles=[Line2D([], [], marker=m, ls="", ms=13, color="#555555", label=l) for m, l in (("s", "国鉄"), ("o", "私鉄"), ("^", "ケーブルカー"))], loc="upper left", bbox_to_anchor=(0.02, 0.62), ncol=3, fontsize=19, frameon=False)
fig.text(0.99, 0.012, "背景: Natural Earth。線の位置は概略", fontsize=14, color="#555555", ha="right")
fig.savefig(f"{OUT}/01_map.png"); plt.close(fig)
# 2 年ごとの数 (止まった月と、戻った年)
fig, (a, b) = plt.subplots(1, 2, figsize=(19.2, 10.8), dpi=100, gridspec_kw=dict(width_ratios=[1, 1.5], wspace=0.16)); fig.subplots_adjust(left=0.05, right=0.985, top=0.80, bottom=0.12)
KC = {"国鉄": "#2F6DB5", "私鉄": "#D1495B", "ケーブルカー": "#0B7A75", "単線化": "#B9B9B9"}
def stack(ax, X, f, T, kinds):
    bot = [0]*len(X)
    for k in kinds:
        v = [sum(1 for r in T if r["種類"] == k and f(r) == x) for x in X]; ax.bar(range(len(X)), v, bottom=bot, color=KC[k], label=k, width=0.78, ec="white"); bot = [p+q for p, q in zip(bot, v)]
    for i, v in enumerate(bot):
        if v: ax.text(i, v+0.6*max(bot)/50, str(v), ha="center", fontsize=22, color=INK)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.set_yticks([]); ax.tick_params(axis="x", length=0)
Y = list(range(1941, 1946)); stack(a, Y, lambda r: int(r["止めた日"][:4]), L, KC); a.set_xticks(range(5), [str(y) for y in Y], fontsize=21); a.set_title("止まった年 (単線化も入れて 102 件)", fontsize=25, loc="left", pad=14); a.legend(fontsize=20, frameon=False, loc="upper left")
Y = list(range(1945, 1968)); stack(b, Y, lambda r: int(r["戻り始めた日"][:4] or 0), S, ["国鉄", "私鉄", "ケーブルカー"]); b.set_xticks(range(len(Y)), [str(y)[2:] for y in Y], fontsize=20); b.set_title("鉄道が戻り始めた年 (47 件。1945〜1967 年の下 2 桁)", fontsize=25, loc="left", pad=14); b.legend(fontsize=20, frameon=False, loc="upper right")
fig.text(0.05, 0.92, "止まった年は 1944 年に集中し、戻った年は 1967 年まで散らばる", fontsize=36, color=INK)
fig.savefig(f"{OUT}/02_years.png"); plt.close(fig)
# 3 種類ごとの、いま
fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100); fig.subplots_adjust(left=0.17, right=0.97, top=0.80, bottom=0.10)
for i, k in enumerate(("ケーブルカー", "国鉄", "私鉄")):
    T = [r for r in S if r["種類"] == k]; x = 0
    for q in range(3):
        v = sum(state(r) == q for r in T); w = 100*v/len(T); ax.barh(-i, w, left=x, color=COL[q], ec="white", lw=3, height=0.62)
        if v: ax.text(x+w/2, -i, f"{v} 件", ha="center", va="center", color="white", fontsize=30)
        x += w
    ax.text(-1.5, -i, f"{k}\n{len(T)} 件", ha="right", va="center", fontsize=28, color=INK)
ax.axis("off"); ax.set_xlim(0, 100)
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=COL[q], label=NAME[q]) for q in range(3)], loc="upper left", bbox_to_anchor=(0.16, 0.885), ncol=3, fontsize=21, frameon=False)
fig.text(0.03, 0.92, "止められた鉄道は、いまも走っている？", fontsize=38, color=INK)
fig.savefig(f"{OUT}/03_kinds.png"); plt.close(fig)
# 4 はがした鉄の行き先 (国鉄、1943 年度の休止線)
fig = plt.figure(figsize=(19.2, 10.8), dpi=100); fig.text(0.04, 0.90, "国鉄の休止線からはがした鉄は、溶かされた？ (1943 年度)", fontsize=36, color=INK)
ax = fig.add_axes([0.04, 0.38, 0.92, 0.30]); ax.barh(0, 9780, color=RUN); ax.barh(0, 181, left=9780, color=NO); ax.axis("off"); ax.set_xlim(0, 9961)
ax.text(4890, 0, "別の鉄道などで使い直した 9,780 t (98.2 %)", ha="center", va="center", color="white", fontsize=36)
fig.text(0.96, 0.71, "くず鉄 181 t (1.8 %)", ha="right", fontsize=28, color=NO)
fig.text(0.04, 0.26, "行き先の例: 樺太の鉄道、釜石線、篠山線、鳥栖駅、東室蘭操車場", fontsize=28, color=INK)
fig.text(0.04, 0.19, "側線なども入れた国鉄の回収の全体 (123,130 t) では、くず鉄は 28.8 %", fontsize=24, color="#555555")
fig.text(0.04, 0.06, "数字: 山崎志郎「戦時交通動員計画と鉄道事業」表 46 (元は運輸通信省の内部文書)", fontsize=18, color="#555555")
fig.savefig(f"{OUT}/04_where_rails_went.png"); plt.close(fig)
# 5〜7 昔と今
sp = importlib.util.spec_from_file_location("tn", os.path.join(HERE, "04_then_now.py")); tn = importlib.util.module_from_spec(sp); sp.loader.exec_module(tn)
F = lambda s: ImageFont.truetype(FT, s)
def pair(name, title, sub, lon, lat, z, l1, t1, t2, arrows, l2="seamlessphoto"):
    px = 860; im = Image.new("RGB", (1760, 1080), "white"); d = ImageDraw.Draw(im)
    d.text((14, 8), title, font=F(42), fill=INK); d.text((16, 66), sub, font=F(23), fill="#555555")
    for k, (l, s) in enumerate(((l1, t1), (l2, t2))):
        v, ok = tn.view(l, lon, lat, z, px); x0 = 10+k*(px+20); im.paste(v, (x0, 112))
        for (ax_, ay, bx_, by) in arrows:
            p, q = (x0+ax_, 112+ay), (x0+bx_, 112+by); d.line([p, q], fill="#D1495B", width=7)
            import math; a = math.atan2(q[1]-p[1], q[0]-p[0])
            d.polygon([q]+[(q[0]-26*math.cos(a+e), q[1]-26*math.sin(a+e)) for e in (0.45, -0.45)], fill="#D1495B")
        w = d.textlength(s, font=F(27)); d.rectangle([x0, 112, x0+w+24, 156], fill="white"); d.text((x0+12, 114), s, font=F(27), fill=INK)
    d.text((14, 1000), "出典: 国土地理院 地理院タイル (空中写真 1945〜50 年・1961〜69 年、全国最新写真、淡色地図) を加工して作成", font=F(20), fill="#555555")
    d.text((14, 1032), "矢印と文字は自分で書いた。いまの写真は、撮った年の違う写真がつながっている", font=F(20), fill="#555555")
    p = f"{OUT}/{name}.png"
    def pal(m, c):
        """色を減らす。矢印の赤だけは残す"""
        a = np.asarray(m).astype(int); red = np.abs(a-np.array([209, 73, 91])).sum(2) < 60; q = m.quantize(c, dither=Image.Dither.NONE)
        b = np.array(q); b[red] = 255; z = Image.fromarray(b.astype("uint8")).convert("P"); v = (q.getpalette()+[0]*768)[:765]+[209, 73, 91]; z.putpalette(v); return z
    im.save(p)
    for m, c in ((im, 200), (im.resize((1400, 859), Image.LANCZOS), 160), (im.resize((1280, 785), Image.LANCZOS), 100)):
        if os.path.getsize(p) > 1_000_000: pal(m, c).save(p, optimize=True)
    print(name, os.path.getsize(p))
pair("05_yamato", "大和鉄道 田原本 - 桜井 (奈良県): 田んぼを斜めに切る線は、県道になった", "1944 年 1 月に休止。はがした鉄の多くは、南方の島の鉄道を造るために集められた。", 135.822, 34.534, 15, "ort_old10", "1960 年代", "いまの地図", [(330, 170, 372, 300), (640, 470, 590, 590)], "pale")
pair("06_ichibata", "一畑電気鉄道 小境灘 - 一畑 (島根県): 谷をまっすぐ上る線が、枝だった線路の跡", "1944 年 12 月に休止。湖ぞいの線だけが残り、電車は一畑口駅で向きを変える。", 132.8835, 35.4690, 15, "ort_old10", "1960 年代", "いまの地図", [(560, 380, 432, 380), (300, 760, 400, 670)], "pale")
pair("07_arashiyama", "阪急嵐山線 上桂の近く (京都市): 線路は 1 本、土地は 2 本ぶん", "1944 年 1 月に複線を単線にした。いまも単線のまま。", 135.6938, 34.9925, 19, "ort_USA10", "1945〜50 年", "いま", [(670, 500, 535, 625)])
