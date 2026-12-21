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
- A low-view Short is flagged for the response model only as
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
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from audience.conjugate import PRIORS, Beta, Gamma  # noqa: F401 (re-exported for callers)
from audience.sources import Snapshot, merge
from audience.thompson import (  # noqa: F401 (public API)
    GOAL_HOURS,
    GOAL_SUBSCRIBERS,
    CandidateRow,
    Pace,
    _goal_score,
    _goal_weights,
    _sample_rate,
    required_pace,
    score_matrix,
    thompson,
)

JST = timezone(timedelta(hours=9))

# A Short with fewer views than this is kept out of every rate and average. Once it is this
# old, it is taken as not handed out by the recommender (undelivered) rather than disliked by
# people; before that, it is still pending.
UNDELIVERED_VIEWS = 100
UNDELIVERED_AGE = timedelta(hours=1)

# Fallbacks when the channel has no delivered video of a format yet.
DEFAULT_SHORT_VIEWS = 1000.0
DEFAULT_LONG_IMPRESSIONS = 2000.0
DEFAULT_LONG_WATCH_S = 420.0


SHORT_METRICS = ("stay", "like", "comment", "sub")
LONG_METRICS = ("click", "like", "comment", "sub", "inflow")


@dataclass
class Data:
    videos: dict[str, dict]
    snapshots: list[Snapshot]  # Studio, oldest first
    candidates: list[dict] = field(default_factory=list)
    public: list[Snapshot] = field(default_factory=list)  # public page, oldest first

    @property
    def latest(self) -> Snapshot:
        """The latest state, Studio and the public page merged value by value (see sources.py)."""
        return merge(self.snapshots[-1] if self.snapshots else None, self.public[-1] if self.public else None)


def _parse_time(text: str) -> datetime:
    t = datetime.fromisoformat(text)
    return t if t.tzinfo else t.replace(tzinfo=JST)


def _read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load(root: Path) -> Data:
    root = Path(root)
    items = _read_json(root / "videos.json")
    videos = {v["id"]: v for v in items}
    if len(videos) != len(items):
        raise ValueError("duplicate id in videos.json")
    features = root / "features.json"
    if features.exists():
        for vid, values in _read_json(features).items():
            if vid not in videos or not isinstance(values, dict):
                raise ValueError(f"invalid features for {vid}")
            videos[vid].setdefault("features", {}).update(values)
    snapshots, public = _read_snapshots(root / "snapshots"), _read_snapshots(root / "public", source="public")
    if not snapshots and not public:
        raise ValueError(f"no snapshot in {root / 'snapshots'} or {root / 'public'}")
    candidates_path = root / "candidates.json"
    candidates = _read_json(candidates_path) if candidates_path.exists() else []
    return Data(videos, snapshots, candidates, public)


def _read_snapshots(directory: Path, source: str | None = None) -> list[Snapshot]:
    out = []
    for path in sorted(directory.glob("*.json")):
        raw = _read_json(path)
        if source is None and raw.get("source") == "public":
            raise ValueError(f"{path}: public data in Studio directory")
        if source is not None and raw.get("source") != source:
            raise ValueError(f'{path} is in {directory.name}/ but does not say "source": "{source}"')
        for vid, values in raw.get("videos", {}).items():
            for k in (
                "views",
                "engaged_views",
                "shown_in_feed",
                "subs_gained",
                "likes",
                "comments",
                "impressions",
                "from_shorts",
                "avg_view_s",
            ):
                if k in values and (type(values[k]) not in (int, float) or not np.isfinite(values[k]) or values[k] < 0):
                    raise ValueError(f"{path}: {vid} invalid {k}")
            for k in ("ctr", "stayed_rate"):
                if k in values:
                    _rate(values, k)
        out.append(
            Snapshot(
                _parse_time(raw["taken_at"]), raw.get("channel", {}), raw.get("videos", {}), raw.get("observer", {})
            )
        )
    return sorted(out, key=lambda s: s.taken_at)


def as_of(data: Data, cutoff: datetime) -> Data:
    """Replay counts and rates at a fixed time using the current metadata."""
    studio = [s for s in data.snapshots if s.taken_at <= cutoff]
    public = [s for s in data.public if s.taken_at <= cutoff]
    if not studio and not public:
        raise ValueError("no observations at or before cutoff")
    videos = {k: v for k, v in data.videos.items() if _parse_time(v["published_at"]) <= cutoff}
    return Data(videos, studio, data.candidates, public)


def increments(data: Data) -> dict[str, dict[str, dict[str, float]]]:
    """Per snapshot, the change of every numeric count since the previous snapshot."""
    out: dict[str, dict[str, dict[str, float]]] = {}
    previous: dict[str, dict] = {}
    for snap in data.snapshots:
        step: dict[str, dict[str, float]] = {}
        for vid, values in snap.videos.items():
            before = previous.get(vid, {})
            step[vid] = {
                k: v - before.get(k, 0)
                for k, v in values.items()
                if isinstance(v, (int, float)) and not k.endswith("_rate") and k not in ("ctr", "avg_view_s")
            }
            previous[vid] = {**before, **values}
        out[snap.taken_at.isoformat()] = step
    return out


def short_status(data: Data) -> dict[str, str]:
    """Each Short in the latest snapshot: "delivered", "undelivered" (an hour or older) or "pending"."""
    snap = data.latest
    out = {}
    for vid, meta in data.videos.items():
        if meta.get("format") != "short" or vid not in snap.videos:
            continue
        if "views" not in snap.videos[vid]:
            continue
        if snap.videos[vid]["views"] >= UNDELIVERED_VIEWS:
            out[vid] = "delivered"
        elif snap.taken_at - _parse_time(meta["published_at"]) >= UNDELIVERED_AGE:
            out[vid] = "undelivered"
        else:
            out[vid] = "pending"
    return out


def undelivered(data: Data) -> list[str]:
    return sorted(vid for vid, state in short_status(data).items() if state == "undelivered")


def _rate(values: dict, key: str) -> float:
    rate = float(values[key])
    if not 0.0 <= rate <= 1.0:
        raise ValueError(f"{key} {rate} must be a fraction within 0..1 (write 0.052, not 5.2)")
    return rate


def _short_counts(values: dict) -> dict[str, tuple[float, float]]:
    """Counts and exposures; a value Studio did not show is left out, never read as zero."""
    views = float(values.get("views", 0))
    counts: dict[str, tuple[float, float]] = {}
    if "subs_gained" in values:
        counts["sub"] = (float(values["subs_gained"]), views)
    if "stayed_rate" in values:
        rate = _rate(values, "stayed_rate")
        shown = values.get("shown_in_feed", 0)
        if shown > 0:
            counts["stay"] = (round(shown * rate), shown)
    ev = values.get("engaged_views", 0)
    for metric, key in (("like", "likes"), ("comment", "comments")):
        if ev > 0 and key in values:
            counts[metric] = (values[key], ev)
    return counts


def _long_counts(values: dict, shorts_views: float) -> dict[str, tuple[float, float]]:
    views = float(values.get("views", 0))
    counts: dict[str, tuple[float, float]] = {}
    if "impressions" in values and "ctr" in values:
        impressions = float(values["impressions"])
        clicks = float(round(impressions * _rate(values, "ctr")))
        counts["click"] = (clicks, impressions)
    for metric, key in (("like", "likes"), ("comment", "comments"), ("sub", "subs_gained")):
        if key in values and views > 0:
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


def attributed_subscribers(data: Data) -> dict[str, float]:
    """Each video's subscriptions: the largest count any Studio record has shown.

    Studio shows a video's subscriptions late, and differently by account and state (an editor
    acting as the channel sees them; the same editor in its default state saw 0). So the largest
    count across every record, whoever read it and whenever, is an observer heuristic, subject to corrections.
    """
    out: dict[str, float] = {}
    for snap in data.snapshots:
        for vid, values in snap.videos.items():
            if "subs_gained" in values:
                out[vid] = max(out.get(vid, 0.0), float(values["subs_gained"]))
    return out


def direct_subscribers(data: Data) -> float:
    """Channel subscribers that no video accounts for: N - sum of each video's largest count.

    People can subscribe from the channel page without watching any video. Subscriptions that
    Studio has not yet put on a video also land here until a record shows them.
    """
    channel = data.latest.channel
    if "subscribers" not in channel:
        return 0.0
    return max(float(channel["subscribers"]) - sum(attributed_subscribers(data).values()), 0.0)


def watch_hours_fast(data: Data) -> float:
    """Long-form watch hours from views times the average view, faster than Studio's 12-month total."""
    if not data.snapshots:
        return 0.0
    snap = data.snapshots[-1]
    return sum(
        float(values.get("views", 0)) * float(values["avg_view_s"]) / 3600
        for vid, values in snap.videos.items()
        if data.videos.get(vid, {}).get("format") == "long" and "avg_view_s" in values
    )


def current_hours(data: Data) -> float:
    """The larger of Studio's watch_hours_12m (days behind) and the fast estimate."""
    return max(float(data.latest.channel.get("watch_hours_12m", 0)), watch_hours_fast(data))


def posteriors(data: Data) -> Posteriors:
    snap = data.snapshots[-1] if data.snapshots else Snapshot(data.latest.taken_at, {}, {})
    skip = {
        vid
        for vid, v in snap.videos.items()
        if data.videos.get(vid, {}).get("format") == "short" and v.get("views", 0) < UNDELIVERED_VIEWS
    }
    shorts_views_by_source: dict[str, float] = {}
    for vid, meta in data.videos.items():
        if meta.get("format") == "short" and meta.get("source_long"):
            shorts_views_by_source[meta["source_long"]] = shorts_views_by_source.get(meta["source_long"], 0.0) + float(
                snap.videos.get(vid, {}).get("views", 0)
            )

    observed: dict[str, tuple[str, dict, dict[str, tuple[float, float]]]] = {}
    short_views, long_impr, long_views, long_seconds = [], [], 0.0, 0.0
    inflow_count, inflow_exposure = 0.0, 0.0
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
            if "impressions" in values:
                long_impr.append(float(values["impressions"]))
            if "avg_view_s" in values:
                long_views += float(values.get("views", 0))
                long_seconds += float(values.get("views", 0)) * float(values["avg_view_s"])
            if "inflow" in counts:
                inflow_count += counts["inflow"][0]
                inflow_exposure += counts["inflow"][1]
        observed[vid] = (fmt, meta, counts)
    attributed = attributed_subscribers(data)
    for vid, (_, _, counts) in observed.items():
        counts.pop("sub", None)
        if vid in attributed and snap.videos[vid].get("views", 0) > 0:
            counts["sub"] = (attributed.get(vid, 0.0), float(snap.videos[vid].get("views", 0)))

    per_video: dict[str, dict[str, Beta | Gamma]] = {}
    tag_counts: dict[tuple[str, str], dict[str, list[float]]] = {}
    for vid, (fmt, meta, counts) in observed.items():
        per_video[vid] = {m: _apply(PRIORS[m], c, e) for m, (c, e) in counts.items()}
        for key in [(fmt, tag) for tag in sorted(set(meta.get("tags", [])))] + [(fmt, "*")]:
            acc = tag_counts.setdefault(key, {})
            for m, (c, e) in counts.items():
                total = acc.setdefault(m, [0.0, 0.0])
                total[0] += c
                total[1] += e

    pooled = {key: {m: _apply(PRIORS[m], c, e) for m, (c, e) in acc.items()} for key, acc in tag_counts.items()}
    per_tag = {key: v for key, v in pooled.items() if key[1] != "*"}
    per_format = {key[0]: v for key, v in pooled.items() if key[1] == "*"}
    return Posteriors(
        per_video=per_video,
        per_tag=per_tag,
        per_format=per_format,
        short_views=float(np.mean(short_views)) if short_views else DEFAULT_SHORT_VIEWS,
        long_impressions=float(np.mean(long_impr)) if long_impr else DEFAULT_LONG_IMPRESSIONS,
        long_watch_s=long_seconds / long_views if long_views else DEFAULT_LONG_WATCH_S,
        inflow=PRIORS["inflow"].update(count=inflow_count, exposure=inflow_exposure),
    )


@dataclass(frozen=True)
class OrderRow:
    day: str
    video_id: str
    published_at: datetime
    rank: int
    views: float
    status: str  # delivered, undelivered (an hour or older) or pending

    @property
    def delivered(self) -> bool:
        return self.status == "delivered"


def publish_order(data: Data) -> list[OrderRow]:
    """Shorts by publication day (JST) and order, to test the daily recommendation budget."""
    status = short_status(data)
    shorts = sorted(
        (_parse_time(m["published_at"]), vid)
        for vid, m in data.videos.items()
        if m.get("format") == "short" and _parse_time(m["published_at"]) <= data.latest.taken_at
    )
    rows, ranks = [], {}
    for when, vid in shorts:
        day = when.astimezone(JST).date().isoformat()
        ranks[day] = ranks.get(day, 0) + 1
        if vid not in status:
            continue
        rows.append(OrderRow(day, vid, when, ranks[day], float(data.latest.videos[vid].get("views", 0)), status[vid]))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="BADM: daily Bayesian update of audience demand")
    parser.add_argument("--data", required=True, help="directory with videos.json and snapshots/")
    parser.add_argument("--out", help="write the report here instead of stdout")
    parser.add_argument("--analysis-out", help="write matched windows and diagnostics as JSON")
    parser.add_argument("--as-of", type=_parse_time, help="ISO 8601 observation cutoff (default zone JST)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--draws", type=int, default=2000)
    args = parser.parse_args(argv)
    root = Path(args.data)
    if not (root / "videos.json").exists():
        print(f"badm: {root / 'videos.json'} not found", file=sys.stderr)
        return 2
    from audience.report import report

    from audience.windows import analyze

    data = load(root)
    if args.as_of:
        data = as_of(data, args.as_of)
    if args.draws < 1:
        parser.error("--draws must be positive")
    text = report(data, seed=args.seed, draws=args.draws)
    if args.analysis_out:
        result = {src: analyze(data, src) for src in ("studio", "public")}
        result["as_of"] = data.latest.taken_at.isoformat()
        result["schema_version"] = 1
        Path(args.analysis_out).write_text(
            json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
