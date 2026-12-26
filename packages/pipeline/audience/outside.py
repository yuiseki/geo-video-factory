"""What the public pages of other channels say about titles.

Other channels cannot tell how many views we will get: their size, age and viewers are not ours. What may
carry over is a comparison inside one channel, "a title of this kind does better than that channel's usual".
So every number is taken relative to its own channel, after video age and length, and an effect counts
only as far as it predicts channels that were hidden from the fit (transfer()).

Usage, in packages/pipeline:
    python3 -m audience.outside --lists <dir with one yt-dlp list per channel> [--titles <text file>]
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

# Read from the title alone, before anyone looks at the views.
RULES = {
    "なぜ": "なぜ|理由|謎|ナゾ",
    "もしも": "もし|沈め|抜い|シミュ",
    "数": r"いくつ|何本|何個|ランキング|選|最[長大小]|\d",
    "全国": "全国|日本一|日本で|都道府県|47",
    "境目": "県境|分かれ|飛び地|国境",
    "無い": "誰も|住ま|人がいない|空白|秘境|到達|ない|ゼロ",
    "地方名": "北海道|東北|九州|四国|関東|関西|近畿|北陸|紀伊|房総|伊豆|能登",
    "東京": "東京|23区|新宿|渋谷|多摩",
    "鉄道": "鉄道|線路|電車|駅|新幹線",
    "道路": "道路|国道|高速|トンネル|峠|街道",
    "橋": "橋|海峡",
    "水": "海|川|湖|水|湾|ダム|沼",
    "街": "街|都市|市|町|人口",
    "昔": "昔|歴史|年前|江戸|時代|かつて",
    "火山": "火山|温泉|溶岩|阿蘇|富士|噴火",
    "地形": "地形|標高|断面|山|谷|平野|盆地|台地|半島",
}
NAMES = list(RULES)
MIN_VIDEOS, AGE_DAYS = 8, (3, 720)
SHRINK = 100.0  # best of 3 to 300 on hidden channels, 2026-12-26; pulls the effects toward zero


@dataclass(frozen=True)
class Video:
    channel: str
    title: str
    views: float
    age_days: float
    minutes: float


@dataclass(frozen=True)
class Fit:
    effect: np.ndarray  # log10 views, per trait
    error: np.ndarray  # how much it moves when the channels are drawn again


def traits(title: str) -> list[float]:
    text = re.sub("【ゆっくり解説】", "", title)
    return [float(bool(re.search(p, text))) for p in RULES.values()]


def read(folder: Path) -> list[Video]:
    """Long videos of every list. A video without a date or a view count is skipped, not guessed."""
    out = []
    for path in sorted(folder.glob("*.json")):
        day = json.loads(path.read_text(encoding="utf-8"))
        taken = datetime.fromisoformat(day["taken"]).timestamp()
        for v in day["videos"]:
            if v["view_count"] is None or v["timestamp"] is None or (v["duration"] or 0) < 240:
                continue
            age = max((taken - v["timestamp"]) / 86400, 0.5)
            out.append(Video(path.stem, v["title"], v["view_count"], age, v["duration"] / 60))
    return out


def usable(videos: list[Video]) -> list[Video]:
    kept = [v for v in videos if AGE_DAYS[0] <= v.age_days <= AGE_DAYS[1]]
    count = Counter(v.channel for v in kept)
    return [v for v in kept if count[v.channel] >= MIN_VIDEOS]


class _Table:
    """Everything relative to the average of its own channel; every channel weighs the same."""

    def __init__(self, videos: list[Video]):
        self.names = sorted({v.channel for v in videos})
        self.of = np.array([self.names.index(v.channel) for v in videos])
        self.y = self._center(np.log10([v.views + 1 for v in videos]))
        self.a = self._center(np.log10([[v.age_days, v.minutes] for v in videos]))
        self.t = self._center(np.array([traits(v.title) for v in videos]))
        self.w = 20.0 / np.bincount(self.of)[self.of]

    def _center(self, m):
        m = np.array(m, float)
        for k in range(len(self.names)):
            m[self.of == k] -= m[self.of == k].mean(0)
        return m

    def solve(self, i) -> tuple[np.ndarray, np.ndarray]:
        def ridge(x, y, shrink):
            xw = x * self.w[i][:, None]
            return np.linalg.solve(xw.T @ x + shrink * np.eye(x.shape[1]), xw.T @ y)

        control = ridge(self.a[i], self.y[i], 3.0)
        return control, ridge(self.t[i], self.y[i] - self.a[i] @ control, SHRINK)


def fit(videos: list[Video], repeats=100, seed=1) -> Fit:
    t = _Table(usable(videos))
    rng, n = np.random.default_rng(seed), len(t.names)
    mine = [np.flatnonzero(t.of == k) for k in range(n)]
    again = [t.solve(np.concatenate([mine[k] for k in rng.integers(0, n, n)]))[1] for _ in range(repeats)]
    return Fit(t.solve(np.arange(len(t.y)))[1], np.std(again, 0))


def _rank(x):
    return np.unique(np.round(x, 9), return_inverse=True)[1].astype(float)


def transfer(videos: list[Video]) -> tuple[float, float, int]:
    """Rank correlation inside a channel hidden from the fit: its mean, its standard error, the channels."""
    t = _Table(usable(videos))
    got = []
    for k in range(len(t.names)):
        out = t.of == k
        control, effect = t.solve(np.flatnonzero(~out))
        p, y = _rank(t.t[out] @ effect), _rank(t.y[out] - t.a[out] @ control)
        got.append(np.corrcoef(p, y)[0, 1] if p.std() and y.std() else 0.0)
    return float(np.mean(got)), float(np.std(got) / np.sqrt(len(got))), len(got)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Title effects seen on other channels")
    parser.add_argument("--lists", required=True, type=Path)
    parser.add_argument("--titles", type=Path, help="one title per line; prints their relative scores")
    args = parser.parse_args(argv)
    videos = read(args.lists)
    rho, error, n = transfer(videos)
    f = fit(videos)
    print(f"{len(usable(videos))} 本、{n} チャンネル。隠したチャンネルでの順位の相関 {rho:.3f} ± {error:.3f}")
    for i in np.argsort(-f.effect):
        print(f"{NAMES[i]}\t{10 ** f.effect[i]:.2f} 倍\t誤差の {f.effect[i] / f.error[i]:+.1f} 倍")
    if args.titles:
        for line in args.titles.read_text(encoding="utf-8").splitlines():
            if line.strip():
                print(f"{10 ** float(np.dot(traits(line), f.effect)):.2f}\t{line.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
