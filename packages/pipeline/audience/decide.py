"""What to do next, decided by the model: which idea takes each open slot, and which work comes first.

value(idea) = progress it makes toward the goal + how much its result improves the slots after it.
The choice is made without asking anyone. A person is asked only about what the model cannot settle
(see questions()).

Usage, in packages/pipeline:
    python3 -m audience.decide --data ../../tmp/.cache/badm --release ../../projects/_release [--write]
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

from audience import next_step
from audience.badm import UNDELIVERED_VIEWS, posteriors
from audience.store import JST, Data, _parse_time, load
from audience.thompson import _goal_score, _goal_weights

RESULT_HOURS, EARLY_HOURS = 48, 20
THIN = 2000  # draws used for the value of information. Too few of them make useless results look useful
VIEW_CAP = {"short": 100_000, "long": 10_000}  # far above the best so far; the tail must not decide
CENSORED = 0.5  # a rank teaches about half of what the exact number would
LONG_LOW, SHORT_LOW = 10, 2000  # below these a result only says that it was low
DONE, OPEN = "完成", "仮"
NEAR = 0.85  # ideas worth at least this share of the best may change places with another random seed
KEEP = 0.9  # an earlier choice stays while it is worth at least this share of the best
DEFAULTS = dict(horizon="2027-02-01", per_day=10, safe_per_day=3, lead_days=2, same_theme_per_day=3, quotas=[])


@dataclass(frozen=True)
class Slot:
    day: date
    slug: str
    state: str  # 仮: the model may replace it; 制作中 and 完成 stay


@dataclass(frozen=True)
class Work:
    due: date
    what: str


@dataclass(frozen=True)
class Idea:
    slug: str
    value: float
    earn: float
    learn: float


# ---- files


def _rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_features(path: Path) -> dict[str, tuple[list[str], str]]:
    """slug or video id -> (tags, how it is treated)."""
    out: dict[str, tuple[list[str], str]] = {}
    for r in _rows(path):
        key = r.get("企画") or r["回"]
        if key in out:
            raise ValueError(f"{path.name}: {key} appears twice")
        out[key] = (r["要素"].split(","), r.get("扱い", ""))
    return out


def tag_rows(rows: list[list[str]], names: list[str]) -> np.ndarray:
    unknown = {t for row in rows for t in row} - set(names)
    if unknown:
        raise ValueError(f"知らない要素: {sorted(unknown)}")
    return np.array([[n in row for n in names] for row in rows], float).reshape(len(rows), len(names))


def read_plan(path: Path) -> list[Slot]:
    return [Slot(date.fromisoformat(r["日"]), r["企画"], r["扱い"]) for r in _rows(path)]


def planned(plan: list[Slot], longs: dict) -> list[tuple[date, list[str], str]]:
    """Long videos that are certain to come. Their results teach something, so each of them needs tags."""
    sure = [s for s in plan if s.state != OPEN]
    if missing := [s.slug for s in sure if s.slug not in longs]:
        raise ValueError(f"long-features.tsv に要素の無い企画: {', '.join(missing)}")
    return [(s.day, longs[s.slug][0], "long") for s in sure]


def candidates(plan: list[Slot], longs: dict, today: date) -> dict[str, list[str]]:
    """Ideas for the open slots. A video that was published or is certain to come is not made twice."""
    used = {s.slug for s in plan if s.day <= today or s.state != OPEN}
    return {s: tags for s, (tags, how) in longs.items() if (how == "候補" or how.startswith("聞く:")) and s not in used}


def untagged(data: Data, *features: dict) -> list[str]:
    """Published videos without tags. Their results are already paid for, but the model cannot learn from them."""
    return sorted(v for v in data.videos if not any(v in f for f in features))


def settled(data: Data, vid: str) -> float | None:
    """Views nearest 48 hours after publication, or the last reading of a video 20 hours old or more."""
    start = _parse_time(data.videos[vid]["published_at"])
    got = [
        ((s.taken_at - start).total_seconds() / 3600, float(s.videos[vid]["views"]))
        for s in data.public + data.snapshots
        if "views" in s.videos.get(vid, {})
    ]
    got = [g for g in got if g[0] >= EARLY_HOURS]
    return min(got, key=lambda g: abs(g[0] - RESULT_HOURS))[1] if got else None


# ---- the model


class Model:
    """Shorts and long videos in one regression: tag effects are shared, long videos may depart from them."""

    def __init__(self, data: Data, shorts: dict, longs: dict, draws=4000, seed=1) -> None:
        tags = {**{k: v[0] for k, v in shorts.items()}, **{k: v[0] for k, v in longs.items()}}
        self.names = sorted({t for v in shorts.values() for t in v[0]})
        seen = {v: settled(data, v) for v in tags if v in data.videos}
        self.ids = [
            v
            for v, n in seen.items()
            if n is not None and (data.videos[v]["format"] == "long" or n >= UNDELIVERED_VIEWS)
        ]
        self.is_long = np.array([data.videos[v]["format"] == "long" for v in self.ids])
        self.y = np.log10(np.array([seen[v] for v in self.ids]) + self.is_long)  # a long video may have 0 views
        # Long videos have been shown far less since the channel began to post Shorts.
        starts = {v: _parse_time(data.videos[v]["published_at"]) for v in data.videos}
        first = min(t for v, t in starts.items() if data.videos[v]["format"] == "short")
        late = np.array([starts[v] >= first for v in self.ids])
        self.x = next_step.two_format_matrix(tag_rows([tags[v] for v in self.ids], self.names), self.is_long, late)
        self.day = np.array([data.videos[v]["published_at"][:10] for v in self.ids])
        self.fit = self._fit(np.ones(len(self.ids), bool), draws, seed)

        post = posteriors(data)
        weights = _goal_weights(data)
        self.hours_per_view = post.long_watch_s / 3600
        self.subs_per_view = {f: post.per_format[f]["sub"].mean for f in ("short", "long")}
        self.unit = {
            "short": _goal_score(weights, post.inflow.mean * self.hours_per_view, self.subs_per_view["short"]),
            "long": _goal_score(weights, self.hours_per_view, self.subs_per_view["long"]),
        }

    def _fit(self, use: np.ndarray, draws: int, seed: int, burn=600) -> next_step.Fit:
        low = np.where(self.is_long, np.log10(LONG_LOW), np.log10(SHORT_LOW))[use]
        noise = self.is_long[use].astype(int)
        prior = next_step.two_format_prior(len(self.names))
        return next_step.fit_groups(self.x[use], self.y[use], prior, noise, low, draws, burn, seed)

    def columns(self, rows: list[list[str]], fmt: str) -> np.ndarray:
        return next_step.two_format_matrix(tag_rows(rows, self.names), np.full(len(rows), fmt == "long"))

    def views(self, x: np.ndarray, fmt: str, beta: np.ndarray) -> np.ndarray:
        s = self.fit.sigma[:: len(self.fit.sigma) // len(beta), [int(fmt == "long")]]
        return next_step.expected_views(beta @ x.T, np.broadcast_to(s, (len(beta), len(x))), VIEW_CAP[fmt])

    def ranks(self, x: np.ndarray, fmt: str, beta: np.ndarray) -> np.ndarray:
        s = self.fit.sigma[:: len(self.fit.sigma) // len(beta), [int(fmt == "long")]]
        edges = next_step.LONG_EDGES if fmt == "long" else next_step.EDGES
        return next_step.rank_probability(beta @ x.T, np.broadcast_to(s, (len(beta), len(x))), edges)

    def noise_sd(self, n: int, fmt: str) -> np.ndarray:
        return np.full(n, self.fit.sigma[:, int(fmt == "long")].mean() / np.sqrt(CENSORED))

    def held_out(self, fmt: str) -> tuple[float, float, int]:
        """Bits per video when a whole day is hidden: with tags, and with the overall rank shares only."""
        mine = self.is_long == (fmt == "long")
        edges = next_step.LONG_EDGES if fmt == "long" else next_step.EDGES
        k = np.searchsorted(edges, self.y, side="right")
        ours, base = [], []
        for d in sorted(set(self.day[mine])):
            out = mine & (self.day == d)
            f = self._fit(~out, 500, 1, 300)
            s = np.broadcast_to(f.sigma[:, [int(fmt == "long")]], (len(f.beta), out.sum()))
            p = next_step.rank_probability(f.beta @ self.x[out].T, s, edges).mean(0)
            ours += list(np.log2(p[np.arange(out.sum()), k[out]]))
            share = np.bincount(k[mine & ~out], minlength=len(edges) + 1) + 0.5
            base += list(np.log2(share[k[out]] / share.sum()))
        return float(np.mean(ours)), float(np.mean(base)), int(mine.sum())


class Values:
    """Value of every idea in one slot, given what is already chosen and what is still on its way."""

    def __init__(self, model: Model, pending: list[tuple[date, list[str], str]], longs: dict, themes: list, rules: dict):
        self.m, self.pending, self.longs, self.themes, self.rules = model, pending, longs, themes, rules
        self.horizon = date.fromisoformat(rules["horizon"])
        self.x = {"long": model.columns(list(longs.values()), "long"), "short": model.columns(themes, "short")}

    def ideas(self, fmt: str, day: date, chosen: list[tuple[date, str]] = (), worlds=128) -> dict[str, Idea]:
        m, gone = self.m, {s for _, s in chosen}
        # results of everything published before this slot are taken as known by the time they matter
        due = [(t, f) for d, t, f in self.pending if d < day] + [(self.longs[s], "long") for d, s in chosen if d < day]
        x = np.vstack([m.columns([t], f) for t, f in due]) if due else np.zeros((0, m.x.shape[1]))
        sd = np.concatenate([m.noise_sd(1, f) for _, f in due]) if due else np.zeros(0)
        names = list(self.longs) if fmt == "long" else [",".join(t) for t in self.themes]
        left = np.array([s not in gone for s in self.longs])
        days = max((self.horizon - day).days - RESULT_HOURS // 24, 0)
        n = left.sum()

        def future(v):
            shorts = next_step.daily_mix(v[..., n:], self.rules["per_day"], self.rules["same_theme_per_day"], days)
            return next_step.top_slots(v[..., :n], days) + shorts

        # What an idea earns on average does not depend on results nobody has seen, so no worlds here.
        earn = (m.unit[fmt] * m.views(self.x[fmt], fmt, m.fit.beta)).mean(0)
        learn = np.zeros(len(names))
        thin = m.fit.beta[:: max(1, len(m.fit.beta) // THIN)]
        for beta in next_step.after_pending(thin, x, sd, worlds):
            reward = {f: m.unit[f] * m.views(self.x[f], f, beta) for f in ("long", "short")}
            arms = np.hstack([reward["long"][:, left], reward["short"]])
            learn += next_step.information_value(arms, m.ranks(self.x[fmt], fmt, beta), future) / worlds
        return {s: Idea(s, e + g, e, g) for s, e, g in zip(names, earn, learn) if fmt == "short" or s not in gone}


# ---- the choice


def fill(slots: list[Slot], ideas: list[str], value, quotas: list[dict] = ()) -> list[Slot]:
    """Give every open slot the most valuable idea left. `value(chosen, day)` is asked again each time."""
    chosen: list[tuple[date, str]] = []
    out: list[Slot] = []
    for s in slots:
        if s.state == OPEN:
            v = value(chosen, s.day)
            left = [i for i in ideas if i in v and i not in {c for _, c in chosen}]
            for q in quotas:
                mine = [o for o in out if str(o.day) >= q.get("from", "")]
                have = sum(o.slug in q["slugs"] for o in mine)
                if (len(mine) + 1) // q["one_in"] > have:
                    left = [i for i in left if i in q["slugs"]]
            best = max(left, key=lambda i: v[i]) if left else ""
            s = replace(s, slug=s.slug if s.slug in left and v[s.slug] >= KEEP * v[best] else best)
            if s.slug:
                chosen.append((s.day, s.slug))
        out.append(s)
    return out


def work_queue(plan: list[Slot], shorts: dict[date, tuple[int, int]], per_day: int, safe_per_day: int, lead_days: int):
    """Everything still to be made, the earliest deadline first. shorts: day -> (all, subscriber ones)."""
    lead = timedelta(days=lead_days)
    work = [Work(s.day - lead, f"長編 {s.slug}") for s in plan if s.state != DONE and s.slug]
    for day, (n, safe) in shorts.items():
        need, grow = per_day - n, max(safe_per_day - safe, 0)
        if need > 0:
            work.append(Work(day - lead, f"Shorts {need} 本 (うち登録者を増やす {grow} 本)"))
        elif grow:
            work.append(Work(day - lead, f"登録者を増やす Shorts {grow} 本"))
    return sorted(work, key=lambda w: w.due)


def questions(chosen: list[str], needs_owner: dict[str, str], empty: list[date]) -> list[str]:
    """What only the owner can settle: rights, names, money, and slots no idea can fill."""
    return [f"{s}: {needs_owner[s]}" for s in chosen if s in needs_owner] + [f"{d}: 条件に合う企画が無い" for d in empty]


def main(argv: list[str] | None = None) -> int:
    from audience.decision_report import render

    parser = argparse.ArgumentParser(description="BADM: the next actions")
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--release", required=True, type=Path, help="projects/_release")
    parser.add_argument("--today", type=date.fromisoformat, default=datetime.now(JST).date())
    parser.add_argument("--out", type=Path)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--write", action="store_true", help="write the chosen ideas into long-plan.tsv")
    args = parser.parse_args(argv)
    data = load(args.data)
    policy = args.data / "policy.json"  # local rules that do not belong in the public repository
    rules = {**DEFAULTS, **(json.loads(policy.read_text(encoding="utf-8")) if policy.exists() else {})}
    shorts, longs = read_features(args.release / "_shorts/features.tsv"), read_features(args.release / "long-features.tsv")
    model = Model(data, shorts, longs, seed=args.seed)

    plan = read_plan(args.release / "long-plan.tsv")
    slots = [s for s in plan if s.day > args.today]
    ideas = candidates(plan, longs, args.today)
    schedule = [(datetime.fromisoformat(r["予定"]).date(), r["動画"]) for r in _rows(args.release / "_shorts/schedule.tsv")]
    pending = [(d, shorts[s][0], "short") for d, s in schedule if d > args.today and s in shorts]
    pending += planned(slots, longs)
    themes = sorted({tuple(sorted(v[0])) for k, v in shorts.items() if "/" in k})
    values = Values(model, pending, ideas, [list(t) for t in themes], rules)

    log: dict[date, dict[str, Idea]] = {}

    def value(chosen, day):
        log[day] = values.ideas("long", day, chosen)
        return {s: i.value for s, i in log[day].items()}

    chosen = fill(slots, list(ideas), value, rules["quotas"])
    safe = {s for s, (tags, *_) in shorts.items() if "道すじ" in tags}
    count: dict[date, list[int]] = defaultdict(lambda: [0, 0])
    last = max(d for d, _ in schedule)
    for i in range((last - args.today).days + 8):  # the days already planned and one week after them
        count[args.today + timedelta(days=i + 1)]
    for d, s in schedule:
        if d > args.today:
            count[d][0] += 1
            count[d][1] += s in safe
    work = work_queue(chosen, {d: tuple(n) for d, n in count.items()}, rules["per_day"], rules["safe_per_day"], rules["lead_days"])
    missing = [f"{v}「{data.videos[v].get('title', '')}」" for v in untagged(data, shorts, longs)]
    work = [Work(args.today, f"公開済みの動画に要素を付ける: {v}") for v in missing] + work
    themes_next = values.ideas("short", last + timedelta(days=1))
    needs_owner = {s: how.split(":", 1)[1].strip() for s, (_, how) in longs.items() if how.startswith("聞く:")}
    ask = questions([s.slug for s in chosen if s.state == OPEN], needs_owner, [s.day for s in chosen if not s.slug])
    text = render(data, model, values, slots, chosen, log, themes_next, work, ask, rules, args.today)
    print(text) if args.out is None else args.out.write_text(text, encoding="utf-8")
    if args.write:
        path = args.release / "long-plan.tsv"
        new = {s.day: s.slug for s in chosen}
        rows = [replace(s, slug=new.get(s.day, s.slug)) for s in read_plan(path)]
        path.write_text("日\t企画\t扱い\n" + "".join(f"{s.day}\t{s.slug}\t{s.state}\n" for s in rows), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
