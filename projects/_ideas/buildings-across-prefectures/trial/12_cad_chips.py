"""2 回目で「筆でまたぐ」(5 m 以上) と出た建物を全部、筆と線と写真を重ねて見る。使い方: python3 -I 12_cad_chips.py <C>。画は C/chips の中だけに置く (公開しない)。"""
import importlib.util, math, pathlib, pickle, sys
import numpy as np, shapely
C = pathlib.Path(sys.argv[1]); sp = importlib.util.spec_from_file_location("chips", pathlib.Path(__file__).with_name("04_chips.py")); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H); plt = H.plt
J = sorted((o for o in pickle.load(open(C / "cad_all.pkl", "rb")) if o["cover"] >= .7 and o["cad"] >= 5), key=lambda o: -o["cad"]); L = pickle.load(open(C / "border.pkl", "rb"))["lines"]; lt = shapely.STRtree(L); R = 6378137.0
for n, o in enumerate(J):
    c = o["geom"].centroid; print(n, "/".join(sorted(o["pref"])), "深さ", round(o["cad"], 1), "面積", round(o["area"]), "割合", round(o["share"], 2), "筆の重なり", round(o["overlap"]), "線まで", round(o["dist"], 1), "線のずれ", o["off"] and round(o["off"], 1), round(math.degrees(math.atan(math.sinh(c.y / R))), 4), round(math.degrees(c.x / R), 4))
for s in range(0, len(J), 10):
    fig, ax = plt.subplots(2, 5, figsize=(22, 9.4), dpi=85)
    for a in ax.flat: a.axis("off")
    for n, (a, o) in enumerate(zip(ax.flat, J[s:s + 10]), s):
        g = o["geom"]; c = g.centroid; k = np.cosh(c.y / R); b = g.bounds; h = max(32 * k, max(b[2] - b[0], b[3] - b[1]) * .7); box = (c.x - h, c.y - h, c.x + h, c.y + h)
        im, e = H.photo(C, box, 18); a.imshow(im, extent=e); pp = sorted(o["pref"])
        for p, q in o["par"]:
            for r in shapely.get_parts(q):
                if r.geom_type == "Polygon": a.fill(*r.exterior.xy, fc="#1e90ff" if p == pp[0] else "#ff8c1a", ec="w", lw=.5, alpha=.3)
        for r in shapely.get_parts(g): a.plot(*r.exterior.xy, color="#ffe600", lw=2)
        for i in lt.query(shapely.box(*box), predicate="intersects"): a.plot(*L[i].xy, color="#ff1f3d", lw=2)
        a.set_xlim(box[0], box[2]); a.set_ylim(box[1], box[3]); a.set_title(f"{n}  {'/'.join(pp)}  {o['cad']:.0f} m", fontsize=14)
    fig.subplots_adjust(.003, .003, .997, .96, .02, .07); fig.savefig(C / "chips" / f"cad_{s // 10}.png"); plt.close(fig)
