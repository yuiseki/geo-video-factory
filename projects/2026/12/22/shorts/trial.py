"""Fixed allocation and analysis for the 22 December experiment."""

import json
from pathlib import Path
import sys
from collections import defaultdict
import numpy as np
from voices import stories

base = Path("../../../../_release/_shorts")
order = [list(stories)[i] for i in (0, 1, 2, 3, 4, 5, 7, 6, 9, 8)]
axes = ("history_hook", "transport", "terrain_opening")


def features(s):
    code = stories[s][1][0][2]
    return dict(
        batch="20261222",
        cell=code,
        **{key: bool(int(bit)) for key, bit in zip(axes, code)},
    )


def estimate(views, prior=1.0):
    """Each of the 8 cells gets the same prior. Standardize over four strata."""
    if any(views.get(s) is None for s in order):
        return dict.fromkeys(axes)
    cells = defaultdict(list)
    for s in order:
        cells[features(s)["cell"]].append(views[s] >= 3000)
    rng = np.random.default_rng(20261222)
    p = {
        key: rng.beta(prior + sum(obs), prior + len(obs) - sum(obs), 100000)
        for key, obs in sorted(cells.items())
    }
    out = {}
    for i, k in enumerate(axes):
        diff = sum(x if key[i] == "1" else -x for key, x in p.items()) / 4
        raw = (
            sum(
                (1 if key[i] == "1" else -1) * sum(obs) / len(obs)
                for key, obs in cells.items()
            )
            / 4
        )
        out[k] = dict(
            raw_difference=raw,
            mean=float(diff.mean()),
            interval90=np.quantile(diff, [0.05, 0.95]).tolist(),
            probability_positive=float(np.mean(diff > 0)),
        )
    return out


def summarize(root):
    sys.path.insert(0, str(Path("../../../../../packages/pipeline").resolve()))
    from audience.badm import load
    from audience.windows import analyze

    data = load(root)
    rows = {r["id"]: r for r in analyze(data)["rows"]}
    mapping = {}
    result = {}
    for slug in order:
        ids = [
            i
            for i, v in data.videos.items()
            if v.get("title") == stories[slug][0] and v["format"] == "short"
        ]
        if len(ids) != 1:
            continue
        vid = ids[0]
        mapping[vid] = features(slug)
        result[slug] = {
            h: v["values"] if v else None
            for h, v in rows.get(vid, {}).get("windows", {}).items()
        }
    views = {s: (v.get("48") or {}).get("views") for s, v in result.items()}
    estimates = {str(a): estimate(views, a) for a in (0.5, 1.0, 2.0)}
    verdict = {}
    for k in axes:
        probs = [x[k]["probability_positive"] for x in estimates.values() if x[k]]
        verdict[k] = (
            "保留"
            if not probs or len(mapping) < 10
            else "正方向の候補"
            if min(probs) > 0.95
            else "負方向の候補"
            if max(probs) < 0.05
            else "保留"
        )
    print(
        json.dumps(
            dict(
                features=mapping, windows=result, estimates=estimates, verdict=verdict
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    summarize(
        Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else Path("../../../../../tmp/.cache/badm")
    )
