"""The trees of a scene as a trees.json: {"source", "bbox", "trees": [{"lnglat", "from", "osm", "genus", "leaf_cycle",
"form", "height", "crown", "guessed"}]}.

    OVERPASS_URL=<your Overpass> python -m plateau_inf.osm_street_trees w,s,e,n     prints the file's path

OSM maps street trees as natural=tree nodes and natural=tree_row ways; a row gets a tree every `row_spacing` metres
along it ("from": "tree_row"), dropped where a mapped tree ("from": "osm") or another row tree stands within half
that. Tokyo's mappers tag the genus or the species of many trees (genus=Ginkgo, species=Zelkova serrata) and almost
never their height, so the size and the form come from SIZE and FORM by genus, and OSM's height and diameter_crown
win where they are mapped. A tree with neither genus nor leaf type is drawn as a round deciduous broadleaf and
marked "guessed". A tree that falls inside a building is the scene builder's to drop, as for street lamps.
One file per box in the shared cache (shared_cache: osm-street-trees/).
OSM comes only from the Overpass named by OVERPASS_URL: the public servers are shared and are never called.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

PLACEMENT = 1           # raise when the placement or the sizes change: it is part of the cache key
ROW_SPACING = 8.0
KY = 110950.0

# (height, crown diameter) in metres of a grown street tree of the genus in a Japanese city; None: unknown genus
SIZE = {None: (8.0, 5.0), "Ginkgo": (12.0, 4.5), "Zelkova": (13.0, 9.0), "Cornus": (5.0, 4.0),
        "Cinnamomum": (11.0, 9.0), "Cerasus": (7.0, 7.0), "Prunus": (6.0, 6.0), "Platanus": (14.0, 8.0),
        "Acer": (8.0, 6.0), "Liriodendron": (14.0, 7.0), "Sophora": (9.0, 7.0), "Styphnolobium": (9.0, 7.0),
        "Pinus": (8.0, 5.0), "Salix": (7.0, 6.0), "Ilex": (6.0, 3.5), "Magnolia": (8.0, 5.0),
        "Quercus": (11.0, 8.0), "Lagerstroemia": (5.0, 4.0), "Olea": (4.0, 3.0), "Osmanthus": (4.0, 3.0)}
# the crown's shape: column (narrow, upright), vase (spreading up from a short trunk), round, cone (conifer), weep
FORM = {"Ginkgo": "column", "Liriodendron": "column", "Zelkova": "vase", "Cerasus": "vase", "Prunus": "vase",
        "Platanus": "round", "Salix": "weep"}
EVERGREEN = {"Cinnamomum", "Ilex", "Osmanthus", "Pinus", "Abies", "Quercus", "Olea"}


def _metres(value) -> float | None:
    m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*(m)?\s*$", str(value or ""))
    return float(m.group(1)) if m else None


def describe(tags: dict) -> dict:
    """genus, leaf cycle, form, height and crown of a tree from its OSM tags."""
    genus = tags.get("genus") or (tags.get("species") or "").split(" ")[0] or None
    if genus and not genus[:1].isupper():
        genus = None
    leaf_type = tags.get("leaf_type")
    cycle = tags.get("leaf_cycle") or ("evergreen" if genus in EVERGREEN else "deciduous")
    if genus in FORM:
        form = FORM[genus]
    elif leaf_type == "needleleaved" and cycle == "evergreen":
        form = "cone"
    else:
        form = "round"
    height, crown = SIZE.get(genus, SIZE[None])
    height = _metres(tags.get("height")) or height
    crown = _metres(tags.get("diameter_crown")) or crown
    return {"genus": genus, "leaf_cycle": cycle, "form": form, "height": height, "crown": crown,
            "guessed": genus is None and leaf_type is None}


def from_overpass(elements: list[dict], row_spacing: float = ROW_SPACING) -> list[dict]:
    elements = sorted(elements, key=lambda e: (e.get("type", ""), e.get("id", 0)))
    nodes = {e["id"]: (float(e["lon"]), float(e["lat"])) for e in elements if e.get("type") == "node"}
    mapped = [{"lnglat": list(nodes[e["id"]]), "from": "osm", "osm": e["id"], **describe(e["tags"])}
              for e in elements if e.get("type") == "node" and (e.get("tags") or {}).get("natural") == "tree"]
    if not nodes:
        return mapped
    lat0 = sum(lat for _, lat in nodes.values()) / len(nodes)
    lon0 = sum(lon for lon, _ in nodes.values()) / len(nodes)
    kx = 111320.0 * math.cos(math.radians(lat0))

    def to_xy(p):
        return ((p[0] - lon0) * kx, (p[1] - lat0) * KY)

    taken = [to_xy(m["lnglat"]) for m in mapped]
    rows = []
    for e in elements:
        tags = e.get("tags") or {}
        if e.get("type") != "way" or tags.get("natural") != "tree_row":
            continue
        line = [to_xy(nodes[n]) for n in e.get("nodes", []) if n in nodes]
        about = describe(tags)
        carried, walked = 0.0, 0.0
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            seg = math.hypot(x1 - x0, y1 - y0)
            if seg == 0:
                continue
            while carried <= walked + seg + 1e-6:
                t = carried - walked
                x, y = x0 + (x1 - x0) * t / seg, y0 + (y1 - y0) * t / seg
                if all(math.hypot(x - tx, y - ty) >= row_spacing / 2 for tx, ty in taken):
                    taken.append((x, y))
                    rows.append({"lnglat": [lon0 + x / kx, lat0 + y / KY], "from": "tree_row", "osm": e["id"],
                                 **about})
                carried += row_spacing
            walked += seg
    return mapped + rows


def _fetch(url: str, query: str) -> dict:
    import urllib.parse
    import urllib.request
    req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": query}).encode(),
                                 headers={"User-Agent": "geo-video-factory-street-trees/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def trees_file(bbox: list[float], fetch=None, row_spacing: float = ROW_SPACING) -> Path:
    """The trees.json of a box (w, s, e, n), from the shared cache or asked once from OVERPASS_URL."""
    from shared_cache import cache_root
    url = os.environ.get("OVERPASS_URL")
    if not url:
        raise SystemExit("set OVERPASS_URL to your own Overpass instance (public servers are not used)")
    key = hashlib.sha256(json.dumps([round(float(v), 6) for v in bbox] + [row_spacing, PLACEMENT]).encode()).hexdigest()[:16]
    path = cache_root() / "osm-street-trees" / f"{key}.json"
    if path.exists():
        return path
    w, s, e, n = bbox
    box = f"({s},{w},{n},{e})"
    query = f'[out:json][timeout:90];(node["natural"="tree"]{box};way["natural"="tree_row"]{box};);out body;>;out skel qt;'
    doc = {"source": "OpenStreetMap natural=tree and natural=tree_row (ODbL); row trees placed at a spacing, sizes by genus",
           "bbox": list(bbox), "row_spacing": row_spacing, "placement": PLACEMENT,
           "trees": from_overpass((fetch or _fetch)(url, query).get("elements", []), row_spacing)}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print(trees_file([float(v) for v in sys.argv[1].split(",")]))
