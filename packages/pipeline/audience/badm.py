"""Bayesian Audience Discovery Model (BADM), first stage.

The design note (tmp/youtube-badm.md in the owner's copy) treats views, likes and
subscriptions as observations of latent demand, and the goal as reaching
4,000 long-form watch hours and 1,000 subscribers as early as possible.

This first stage keeps to conjugate updates, as the note recommends:

- Beta-Binomial for choice rates (long-form click rate per impression, the share of
  Shorts viewers who did not swipe away).
- Gamma-Poisson for rare human reactions (likes, comments, subscriptions, Shorts to
  long-form inflow) with the right exposure as the denominator.
- Tags pool every video that carries them, so one video's response informs the
  next idea that shares a tag (a stand-in for the hierarchical model).
- A Short that has not been handed out yet (few views after an hour) is flagged as
  undelivered and kept out of the human-response rates (the latent Z in the note).
- Thompson sampling over the idea candidates, scored by progress toward the goal.

Data layout (the directory is kept out of git, because the repository is public
and these numbers come from YouTube Studio):

    <data>/videos.json        list of {id, format: long|short, published_at, duration_s,
                              tags, source_long (Shorts only), title (optional)}
    <data>/snapshots/*.json   {taken_at, channel: {subscribers, watch_hours_12m},
                              videos: {id: cumulative counts}} one file per Studio read
    <data>/candidates.json    list of {slug, format, tags} (optional)

Snapshot values are cumulative since publication. The posterior is the prior plus
the latest cumulative counts, which equals updating day by day with the
differences, and never counts the same view twice. Corrections in Studio simply
replace the earlier value.

Usage:
    python3 -m audience.badm --data tmp/.cache/badm --out tmp/.cache/badm/report.md
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from audience.conjugate import PRIORS, Beta, Gamma  # noqa: F401 (re-exported for callers)

GOAL_HOURS = 4000.0
GOAL_SUBSCRIBERS = 1000.0
JST = timezone(timedelta(hours=9))

# A Short with fewer views than this, this long after publication, is taken as not yet
# handed out by the recommender rather than disliked by people.
UNDELIVERED_VIEWS = 10
UNDELIVERED_AGE = timedelta(hours=1)

# Fallbacks when the channel has no delivered video of a format yet.
DEFAULT_SHORT_VIEWS = 1000.0
DEFAULT_LONG_IMPRESSIONS = 2000.0
DEFAULT_LONG_WATCH_S = 420.0


SHORT_METRICS = ("stay", "like", "comment", "sub")
LONG_METRICS = ("click", "like", "comment", "sub", "inflow")


@dataclass
class Snapshot:
    taken_at: datetime
    channel: dict
    videos: dict[str, dict]


@dataclass
class Data:
    videos: dict[str, dict]
    snapshots: list[Snapshot]
    candidates: list[dict] = field(default_factory=list)

    @property
    def latest(self) -> Snapshot:
        return self.snapshots[-1]


def _parse_time(text: str) -> datetime:
    t = datetime.fromisoformat(text)
    return t if t.tzinfo else t.replace(tzinfo=JST)


def _read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load(root: Path) -> Data:
    root = Path(root)
    videos = {v["id"]: v for v in _read_json(root / "videos.json")}
    snapshots = []
    for path in sorted((root / "snapshots").glob("*.json")):
        raw = _read_json(path)
        snapshots.append(Snapshot(_parse_time(raw["taken_at"]), raw.get("channel", {}), raw.get("videos", {})))
    if not snapshots:
        raise ValueError(f"no snapshot in {root / 'snapshots'}")
    snapshots.sort(key=lambda s: s.taken_at)
    candidates_path = root / "candidates.json"
    candidates = _read_json(candidates_path) if candidates_path.exists() else []
    return Data(videos, snapshots, candidates)


def increments(data: Data) -> dict[str, dict[str, dict[str, float]]]:
    """Per snapshot, the change of every numeric count since the previous snapshot."""
    out: dict[str, dict[str, dict[str, float]]] = {}
    previous: dict[str, dict] = {}
    for snap in data.snapshots:
        step: dict[str, dict[str, float]] = {}
        for vid, values in snap.videos.items():
            before = previous.get(vid, {})
            step[vid] = {k: v - before.get(k, 0) for k, v in values.items()
                         if isinstance(v, (int, float)) and not k.endswith("_rate") and k not in ("ctr", "avg_view_s")}
            previous[vid] = {**before, **values}
        out[snap.taken_at.isoformat()] = step
    return out


def undelivered(data: Data) -> list[str]:
    snap = data.latest
    out = []
    for vid, meta in data.videos.items():
        if meta.get("format") != "short" or vid not in snap.videos:
            continue
        age = snap.taken_at - _parse_time(meta["published_at"])
        if snap.videos[vid].get("views", 0) < UNDELIVERED_VIEWS and age >= UNDELIVERED_AGE:
            out.append(vid)
    return sorted(out)


def _short_counts(values: dict) -> dict[str, tuple[float, float]]:
    """Counts and exposures; a value Studio did not show is left out, never read as zero."""
    views = float(values.get("views", 0))
    counts: dict[str, tuple[float, float]] = {}
    if "subs_gained" in values:
        counts["sub"] = (float(values["subs_gained"]), views)
    if "stayed_rate" not in values:
        return counts
    stayed = float(round(views * float(values["stayed_rate"])))
    counts["stay"] = (stayed, views)
    if "likes" in values:
        counts["like"] = (float(values["likes"]), stayed)
    if "comments" in values:
        counts["comment"] = (float(values["comments"]), stayed)
    return counts


def _long_counts(values: dict, shorts_views: float) -> dict[str, tuple[float, float]]:
    views = float(values.get("views", 0))
    counts: dict[str, tuple[float, float]] = {}
    if "impressions" in values:
        impressions = float(values["impressions"])
        clicks = float(round(impressions * float(values["ctr"]))) if "ctr" in values else min(views, impressions)
        counts["click"] = (clicks, impressions)
    for metric, key in (("like", "likes"), ("comment", "comments"), ("sub", "subs_gained")):
        if key in values:
            counts[metric] = (float(values[key]), views)
    if shorts_views > 0 and "from_shorts" in values:
        counts["inflow"] = (float(values["from_shorts"]), shorts_views)
    return counts


def _apply(prior: Beta | Gamma, count: float, exposure: float) -> Beta | Gamma:
    if isinstance(prior, Beta):
        return prior.update(successes=count, trials=exposure)
    return prior.update(count=count, exposure=exposure)


@dataclass
class Posteriors:
    per_video: dict[str, dict[str, Beta | Gamma]]
    per_tag: dict[tuple[str, str], dict[str, Beta | Gamma]]
    per_format: dict[str, dict[str, Beta | Gamma]]  # every delivered video of a format, pooled
    short_views: float
    long_impressions: float
    long_watch_s: float
    inflow: Gamma  # channel-wide long-form views from the Shorts feed per Shorts view


def posteriors(data: Data) -> Posteriors:
    snap = data.latest
    skip = set(undelivered(data))
    shorts_views_by_source: dict[str, float] = {}
    for vid, meta in data.videos.items():
        if meta.get("format") == "short" and vid not in skip and meta.get("source_long"):
            shorts_views_by_source[meta["source_long"]] = (
                shorts_views_by_source.get(meta["source_long"], 0.0) + float(snap.videos.get(vid, {}).get("views", 0)))

    per_video: dict[str, dict[str, Beta | Gamma]] = {}
    tag_counts: dict[tuple[str, str], dict[str, list[float]]] = {}
    short_views, long_impr, long_views, long_seconds = [], [], 0.0, 0.0
    for vid, values in snap.videos.items():
        meta = data.videos.get(vid)
        if meta is None or vid in skip:
            continue
        fmt = meta["format"]
        if fmt == "short":
            counts = _short_counts(values)
            short_views.append(float(values.get("views", 0)))
        else:
            counts = _long_counts(values, shorts_views_by_source.get(vid, 0.0))
            long_impr.append(float(values.get("impressions", 0)))
            long_views += float(values.get("views", 0))
            long_seconds += float(values.get("views", 0)) * float(values.get("avg_view_s", 0))
        per_video[vid] = {m: _apply(PRIORS[m], c, e) for m, (c, e) in counts.items()}
        for key in [(fmt, tag) for tag in meta.get("tags", [])] + [(fmt, "*")]:
            acc = tag_counts.setdefault(key, {})
            for m, (c, e) in counts.items():
                total = acc.setdefault(m, [0.0, 0.0])
                total[0] += c
                total[1] += e

    pooled = {key: {m: _apply(PRIORS[m], c, e) for m, (c, e) in acc.items()} for key, acc in tag_counts.items()}
    per_tag = {key: v for key, v in pooled.items() if key[1] != "*"}
    per_format = {key[0]: v for key, v in pooled.items() if key[1] == "*"}
    inflow = PRIORS["inflow"]
    for vid, metrics in per_video.items():
        if "inflow" in metrics:
            done = metrics["inflow"]
            inflow = inflow.update(count=done.a - PRIORS["inflow"].a, exposure=done.b - PRIORS["inflow"].b)
    return Posteriors(
        per_video=per_video,
        per_tag=per_tag,
        per_format=per_format,
        short_views=float(np.mean(short_views)) if short_views else DEFAULT_SHORT_VIEWS,
        long_impressions=float(np.mean(long_impr)) if long_impr else DEFAULT_LONG_IMPRESSIONS,
        long_watch_s=long_seconds / long_views if long_views else DEFAULT_LONG_WATCH_S,
        inflow=inflow,
    )


@dataclass(frozen=True)
class OrderRow:
    day: str
    video_id: str
    published_at: datetime
    rank: int
    views: float
    delivered: bool


def publish_order(data: Data) -> list[OrderRow]:
    """Shorts by publication day (JST) and order, to test the daily recommendation budget."""
    skip = set(undelivered(data))
    shorts = sorted((_parse_time(m["published_at"]), vid) for vid, m in data.videos.items()
                    if m.get("format") == "short" and vid in data.latest.videos)
    rows, ranks = [], {}
    for when, vid in shorts:
        day = when.astimezone(JST).date().isoformat()
        ranks[day] = ranks.get(day, 0) + 1
        rows.append(OrderRow(day, vid, when, ranks[day], float(data.latest.videos[vid].get("views", 0)),
                             vid not in skip))
    return rows


@dataclass(frozen=True)
class Pace:
    remaining_hours: float
    remaining_subscribers: float
    remaining_long_views: float
    long_views_per_day: float
    watch_hours_per_day: float
    subscribers_per_day: float


def required_pace(hours: float, subscribers: float, days: float, avg_watch_min: float) -> Pace:
    rem_h = max(GOAL_HOURS - hours, 0.0)
    rem_s = max(GOAL_SUBSCRIBERS - subscribers, 0.0)
    views = rem_h * 60 / avg_watch_min if avg_watch_min > 0 else math.inf
    return Pace(rem_h, rem_s, views, views / days, rem_h / days, rem_s / days)


def _goal_weights(data: Data) -> tuple[float, float, float, float]:
    ch = data.latest.channel
    rem_h = max(GOAL_HOURS - float(ch.get("watch_hours_12m", 0)), 0.0)
    rem_s = max(GOAL_SUBSCRIBERS - float(ch.get("subscribers", 0)), 0.0)
    f_h, f_s = rem_h / GOAL_HOURS, rem_s / GOAL_SUBSCRIBERS
    total = f_h + f_s
    if total == 0:
        return 0.0, 0.0, 1.0, 1.0
    # The goal is met when the slower of the two is met, so the one further behind weighs more.
    return f_h / total, f_s / total, max(rem_h, 1e-9), max(rem_s, 1e-9)


@dataclass(frozen=True)
class CandidateRow:
    slug: str
    format: str
    p_best: float
    mean_score: float


def _sample_rate(post: Posteriors, fmt: str, tags: list[str], metric: str, rng: np.random.Generator) -> float:
    draws = []
    for tag in tags or ["_none"]:
        # A tag the channel has not tried in this format borrows the whole format, not the bare prior,
        # so that an unknown tag is explored without being favoured over what the channel already sees.
        fallback = post.per_format.get(fmt, {}).get(metric, PRIORS[metric])
        dist = post.per_tag.get((fmt, tag), {}).get(metric, fallback)
        draws.append(dist.sample(rng))
    return float(np.mean(draws))


def thompson(data: Data, post: Posteriors, draws: int = 2000, seed: int | None = None) -> list[CandidateRow]:
    """Thompson sampling: how often each candidate is the best under a world drawn from the posterior."""
    if not data.candidates:
        return []
    rng = np.random.default_rng(seed)
    w_h, w_s, rem_h, rem_s = _goal_weights(data)
    scores = np.zeros((draws, len(data.candidates)))
    for d in range(draws):
        for j, cand in enumerate(data.candidates):
            fmt, tags = cand["format"], cand.get("tags", [])
            if fmt == "short":
                views = post.short_views
                inflow = views * post.inflow.sample(rng)
                d_hours = inflow * post.long_watch_s / 3600  # Shorts feed time does not count
            else:
                views = post.long_impressions * _sample_rate(post, fmt, tags, "click", rng)
                d_hours = views * post.long_watch_s / 3600
            d_subs = views * _sample_rate(post, fmt, tags, "sub", rng)
            scores[d, j] = w_h * d_hours / rem_h + w_s * d_subs / rem_s
    best = np.bincount(scores.argmax(axis=1), minlength=len(data.candidates)) / draws
    rows = [CandidateRow(c["slug"], c["format"], float(best[j]), float(scores[:, j].mean()))
            for j, c in enumerate(data.candidates)]
    return sorted(rows, key=lambda r: (-r.p_best, -r.mean_score))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="BADM: daily Bayesian update of audience demand")
    parser.add_argument("--data", required=True, help="directory with videos.json and snapshots/")
    parser.add_argument("--out", help="write the report here instead of stdout")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--draws", type=int, default=2000)
    args = parser.parse_args(argv)
    root = Path(args.data)
    if not (root / "videos.json").exists():
        print(f"badm: {root / 'videos.json'} not found", file=sys.stderr)
        return 2
    from audience.report import report

    text = report(load(root), seed=args.seed, draws=args.draws)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
