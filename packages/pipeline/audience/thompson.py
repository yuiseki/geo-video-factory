"""Goal pace and Thompson sampling over the idea candidates (BADM, first stage).

Kept apart from badm.py, which builds the posteriors; this module only reads them.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from audience.conjugate import PRIORS, Beta, Gamma

if TYPE_CHECKING:  # pragma: no cover
    from audience.badm import Data, Posteriors

GOAL_HOURS = 4000.0
GOAL_SUBSCRIBERS = 1000.0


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


def _goal_weights(data: Data) -> tuple[float, float]:
    """The share of each goal still to go, normalised to sum to 1 (0, 0 once both are met).

    The goal is met when the slower of the two is met, so the one further behind weighs more.
    """
    from audience.badm import current_hours  # badm imports this module, so import late

    ch = data.latest.channel
    f_h = max(GOAL_HOURS - current_hours(data), 0.0) / GOAL_HOURS
    f_s = max(GOAL_SUBSCRIBERS - float(ch.get("subscribers", 0)), 0.0) / GOAL_SUBSCRIBERS
    total = f_h + f_s
    return (0.0, 0.0) if total == 0 else (f_h / total, f_s / total)


def _goal_score(weights: tuple[float, float], d_hours: float, d_subs: float) -> float:
    """Progress as a share of each goal, weighted by how far behind that goal is."""
    w_h, w_s = weights
    return w_h * d_hours / GOAL_HOURS + w_s * d_subs / GOAL_SUBSCRIBERS


class _World:
    """One draw from the posterior, shared by every candidate scored in that draw.

    Each (format, tag, metric) rate and the channel inflow rate is drawn at most once, so two
    candidates with the same format and tags meet the same world. A candidate with several tags
    takes the rate of one of its tags, picked once per draw for that tag set: a mixture over the
    tags rather than an average of independent draws, which would shrink the spread by the number
    of tags and keep many-tag ideas from being explored.
    """

    def __init__(self, post: Posteriors, rng: np.random.Generator) -> None:
        self.post, self.rng = post, rng
        self._rates: dict[tuple[str, str, str], float] = {}
        self._picks: dict[tuple[str, tuple[str, ...]], str] = {}
        self.inflow = post.inflow.sample(rng)

    def _dist(self, fmt: str, tag: str, metric: str) -> Beta | Gamma:
        # A tag the channel has not tried in this format borrows the whole format, not the bare prior,
        # so that an unknown tag is explored without being favoured over what the channel already sees.
        fallback = self.post.per_format.get(fmt, {}).get(metric, PRIORS[metric])
        return self.post.per_tag.get((fmt, tag), {}).get(metric, fallback)

    def rate(self, fmt: str, tags: list[str], metric: str) -> float:
        tag_set = tuple(sorted(set(tags))) or ("_none",)
        tag = self._picks.get((fmt, tag_set))
        if tag is None:
            tag = self._picks[(fmt, tag_set)] = tag_set[int(self.rng.integers(len(tag_set)))]
        key = (fmt, tag, metric)
        if key not in self._rates:
            self._rates[key] = self._dist(fmt, tag, metric).sample(self.rng)
        return self._rates[key]


def _sample_rate(post: Posteriors, fmt: str, tags: list[str], metric: str, rng: np.random.Generator) -> float:
    """One draw of a candidate's rate in a fresh world (kept for callers that need a single rate)."""
    return _World(post, rng).rate(fmt, tags, metric)


def score_matrix(data: Data, post: Posteriors, draws: int = 2000, seed: int | None = None) -> np.ndarray:
    """Goal score of every candidate (columns) in every world drawn from the posterior (rows)."""
    rng = np.random.default_rng(seed)
    from audience.windows import reach_draws

    reach = reach_draws(data, draws, rng) if any(c["format"] == "short" for c in data.candidates) else None
    weights = _goal_weights(data)
    scores = np.zeros((draws, len(data.candidates)))
    for d in range(draws):
        world = _World(post, rng)
        for j, cand in enumerate(data.candidates):
            fmt, tags = cand["format"], cand.get("tags", [])
            if fmt == "short":
                views = reach[d, j]
                d_hours = views * world.inflow * post.long_watch_s / 3600  # Shorts feed time does not count
            else:
                views = post.long_impressions * world.rate(fmt, tags, "click")
                d_hours = views * post.long_watch_s / 3600
            d_subs = views * world.rate(fmt, tags, "sub")
            scores[d, j] = _goal_score(weights, d_hours, d_subs)
    return scores


@dataclass(frozen=True)
class CandidateRow:
    slug: str
    format: str
    p_best: float
    mean_score: float


def thompson(data: Data, post: Posteriors, draws: int = 2000, seed: int | None = None) -> list[CandidateRow]:
    """Thompson sampling: how often each candidate is the best under a world drawn from the posterior.

    A tie in a draw is shared equally among the tied candidates instead of going to the first one.
    """
    if not data.candidates:
        return []
    scores = score_matrix(data, post, draws, seed)
    top = scores == scores.max(axis=1, keepdims=True)
    best = (top / top.sum(axis=1, keepdims=True)).mean(axis=0)
    rows = [
        CandidateRow(c["slug"], c["format"], float(best[j]), float(scores[:, j].mean()))
        for j, c in enumerate(data.candidates)
    ]
    return sorted(rows, key=lambda r: (-r.p_best, -r.mean_score))
