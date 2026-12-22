"""12月23日の割付と、公開後の比較。割付は公開前に固定し、成績を見て変えない。"""

import json
import sys
from pathlib import Path
from voices import stories

base = Path("../../../../_release/_shorts")
order = list(stories)
axes = ("opening_building3d", "body_building3d")
# 指標ごとの「意味のある差」の下限。公開前に決めた値。
MARGIN = {"avg_view_s": 3.0, "stayed_rate": 0.05}


def cell(s):
    return stories[s][1][0][2]


def features(s):
    return dict(
        batch="20261223",
        cell=cell(s),
        **{k: b == "1" for k, b in zip(axes, cell(s))},
    )


def pairs():
    out = {}
    for s in order:
        out.setdefault(s.split("/")[0], []).append(s)
    return out


def effect(values, axis):
    """本編ごとに「有り」から「無し」を引く。1本でも欠ければ None。"""
    if any(values.get(s) is None for s in order):
        return None
    diff = {}
    for src, two in pairs().items():
        on = next(s for s in two if cell(s)[axis] == "1")
        off = next(s for s in two if cell(s)[axis] == "0")
        diff[src] = values[on] - values[off]
    return dict(mean=sum(diff.values()) / len(diff), by_source=diff)


def verdict(e, metric):
    if e is None:
        return "保留"
    d = e["by_source"].values()
    m = MARGIN[metric]
    if e["mean"] >= m and min(d) > 0:
        return "上がる方向の候補"
    if e["mean"] <= -m and max(d) < 0:
        return "下がる方向の候補"
    return "保留"


def summarize(root, hours="48"):
    sys.path.insert(0, str(Path("../../../../../packages/pipeline").resolve()))
    from audience.badm import load
    from audience.windows import analyze

    data = load(root)
    rows = {r["id"]: r for r in analyze(data)["rows"]}
    ids, seen = {}, {}
    for s in order:
        hit = [i for i, v in data.videos.items() if v["title"] == stories[s][0]]
        if len(hit) == 1:
            ids[s] = hit[0]
            got = rows.get(hit[0], {}).get("windows", {}).get(hours) or {}
            seen[s] = got.get("values", {})
    out = dict(features={ids[s]: features(s) for s in ids}, effects={})
    for metric in MARGIN:
        vals = {s: seen.get(s, {}).get(metric) for s in order}
        for i, k in enumerate(axes):
            e = effect(vals, i)
            out["effects"][f"{metric}:{k}"] = dict(
                result=e, verdict=verdict(e, metric)
            )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    summarize(
        Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else Path("../../../../../tmp/.cache/badm")
    )
