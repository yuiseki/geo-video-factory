"""筆の地図と、ベクトルタイルの線と建物を重ねた画 (確かめる用、C の中だけに置く)。使い方: python3 -I 09_parcel_chips.py <C>
青と橙が 2 つの県の筆、赤がベクトルタイルの都府県界、黄が建物。前半は筆でも両県にかかる候補、後半はかからない候補から無作為。"""
import importlib.util, pathlib, pickle, random, sys
import numpy as np, shapely
C = pathlib.Path(sys.argv[1]); sp = importlib.util.spec_from_file_location("chips", pathlib.Path(__file__).with_name("04_chips.py")); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H); plt = H.plt
cad = [o for o in pickle.load(open(C / "cadastre.pkl", "rb")) if o["cad"] is not None]; par = pickle.load(open(C / "parcels.pkl", "rb"))
G = {r["id"]: r for r in pickle.load(open(C / "table.pkl", "rb"))}; L = pickle.load(open(C / "border.pkl", "rb"))["lines"]; lt = shapely.STRtree(L)
al = [r["geom"] for r in G.values()]; at = shapely.STRtree(al)
yes = [o for o in cad if o["cad"] >= 2]; no = random.Random(20261224).sample([o for o in cad if o["cad"] < .5], 18)
for nm, S in (("yes", yes), ("no", no)):
    for s in range(0, len(S), 6):
        fig, ax = plt.subplots(2, 3, figsize=(18, 12.4), dpi=90)
        for a in ax.flat: a.axis("off")
        for a, o in zip(ax.flat, S[s:s + 6]):
            g = G[o["id"]]["geom"]; c = g.centroid; k = np.cosh(c.y / 6378137.0); b = g.bounds; h = max(40 * k, max(b[2] - b[0], b[3] - b[1]) * .75)
            box = (c.x - h, c.y - h, c.x + h, c.y + h); im, e = H.photo(C, box, 18); a.imshow(im, extent=e)
            ps = sorted({p for p, _ in par[o["id"]]})
            for p, q in par[o["id"]]:
                for r in shapely.get_parts(q):
                    if r.geom_type == "Polygon": a.fill(*r.exterior.xy, fc=["#1e90ff", "#ff8c1a", "#40c040"][ps.index(p) % 3], ec="white", lw=.5, alpha=.35)
            for i in at.query(shapely.box(*box), predicate="intersects"): a.plot(*al[i].exterior.xy, color="#ffe600", lw=1.6)
            for i in lt.query(shapely.box(*box), predicate="intersects"): a.plot(*L[i].xy, color="#ff1f3d", lw=2)
            a.set_xlim(box[0], box[2]); a.set_ylim(box[1], box[3]); off = "" if o["off"] is None else f" 線のずれ{o['off']:.0f}m"
            a.set_title(f"#{o['id']} {'/'.join(o['pair'])} 地図{o['depth']:.0f}m 筆{o['cad']:.0f}m{off}", fontsize=13)
        fig.subplots_adjust(.003, .003, .997, .96, .02, .08); fig.savefig(C / "chips" / f"parcel_{nm}_{s // 6}.png"); plt.close(fig)
