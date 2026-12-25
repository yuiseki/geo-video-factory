"""題材ごとに、10,000 回を超える見込みと、次の 1 本から学べる量 (期待情報利得、ビット) を出す。

使い方: python3 scripts/shorts_eig.py
モデル: log10(再生回数) = 全体の平均 + 題材の力 + 回ごとのばらつき。題材の力とばらつきは正規分布。
値は公開 48 時間後の再生回数。まだ無い回は、公開から 20 時間以上の最後の値で代える。
"""
import csv
import glob
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np
import shorts_rank as r

GOAL, EARLY = 10000, 20


def posterior(logs, mean, between, within):
    """題材の力の、事後の平均と分散。"""
    var = 1 / (1 / between**2 + len(logs) / within**2)
    return var * (mean / between**2 + sum(logs) / within**2), var


def gain(var, within):
    """次の 1 本で、題材の力の不確かさが何ビット減るか。"""
    return 0.5 * math.log2(1 + var / within**2)


def chance(center, var, within, goal=GOAL):
    return 0.5 * math.erfc((math.log10(goal) - center) / math.sqrt(2 * (var + within**2)))


def likelihood(groups, mean, between, within):
    total = 0.0
    for logs in groups:
        d = np.array(logs) - mean
        c = within**2 * np.eye(len(d)) + between**2
        total -= 0.5 * (d @ np.linalg.solve(c, d) + np.linalg.slogdet(c)[1])
    return total


def fit(groups):
    """尤度がいちばん高い、全体の平均、題材の幅、回ごとの幅。"""
    grid = ((m, b, w) for m in np.arange(2.8, 4, 0.05) for b in np.arange(0.02, 1.2, 0.04) for w in np.arange(0.1, 0.6, 0.02))
    return max(grid, key=lambda x: likelihood(groups, *x))


def observations():
    videos = {v["id"]: v for v in json.loads((r.CACHE / "videos.json").read_text()) if v["format"] == "short"}
    readings = {i: [] for i in videos}
    for path in sorted(glob.glob(str(r.CACHE / "public/*.json"))):
        shot = json.loads(Path(path).read_text())
        now = datetime.fromisoformat(shot["taken_at"])
        for i, x in shot["videos"].items():
            if i in videos and x.get("views") is not None:
                readings[i].append(((now - datetime.fromisoformat(videos[i]["published_at"])).total_seconds() / 3600, x["views"]))
    with r.THEMES.open() as f:
        theme = {row["id"]: row["theme"] for row in csv.DictReader(f, delimiter="\t")}
    groups = {}
    for i, got in readings.items():
        n = r.settled(got)
        if n is None and got and got[-1][0] >= EARLY:
            n = got[-1][1]
        if n and r.delivered(n) and i in theme:
            groups.setdefault(theme[i], []).append(math.log10(n))
    return groups


def main():
    groups = observations()
    mean, between, within = fit(list(groups.values()))
    print(f"{sum(map(len, groups.values()))} 本。全体の中央 {10**mean:.0f} 回、題材の幅 {between:.2f}、回ごとの幅 {within:.2f} (log10)")
    for name, logs in [("まだ見ていない題材", []), *sorted(groups.items(), key=lambda x: -sum(x[1]) / len(x[1]))]:
        center, var = posterior(logs, mean, between, within)
        print(f"{name} ({len(logs)} 本): 10,000 回超 {chance(center, var, within):.0%}、学べる量 {gain(var, within):.2f} ビット")


if __name__ == "__main__":
    main()
