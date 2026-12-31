"""Age-matched, video-level observations. Never interpolate a missing snapshot."""

from collections import defaultdict
from statistics import mean, median
from datetime import timedelta
import numpy as np
from audience.conjugate import Beta

HOURS = (1, 6, 24, 48)
TOLERANCE = 15
INITIAL = 100
EXPANDED = 3000
PRIOR_VIDEOS = 3  # how many videos the channel-wide views count for next to the matching ones


def observations(data, snaps):
    from audience.badm import JST, _parse_time

    if not snaps:
        return []
    ranks = defaultdict(int)
    rows = []
    shorts = sorted(
        (_parse_time(m["published_at"]), vid)
        for vid, m in data.videos.items()
        if m["format"] == "short"
    )
    for start, vid in shorts:
        if start > snaps[-1].taken_at:
            continue
        meta = data.videos[vid]
        day = start.astimezone(JST).date().isoformat()
        ranks[day] += 1
        rank = ranks[day]
        groups = ["all", "day:" + day, "order:" + ("11+" if rank > 10 else "1-10")]
        groups.extend("tag:" + t for t in sorted(set(meta.get("tags", []))))
        if meta.get("source_long"):
            groups.append("source:" + meta["source_long"])
        for key, value in sorted(meta.get("features", {}).items()):
            groups.append(f"feature:{key}={value}")
        row = dict(id=vid, day=day, rank=rank, groups=groups, windows={})
        valid = [
            s for s in snaps if s.taken_at >= start and "views" in s.videos.get(vid, {})
        ]

        def record(s):
            return dict(
                source_long=meta.get("source_long"),
                observer=s.observer,
                taken_at=s.taken_at.isoformat(),
                age_min=round((s.taken_at - start).total_seconds() / 60, 2),
                values=s.videos[vid],
            )

        if valid:
            row["latest"] = record(valid[-1])
        for h in HOURS:
            target = start + timedelta(hours=h)
            if snaps[-1].taken_at < target:
                continue
            near = min(valid, key=lambda s: abs(s.taken_at - target), default=None)
            row["windows"][str(h)] = (
                record(near)
                if near and abs(near.taken_at - target) <= timedelta(minutes=TOLERANCE)
                else None
            )
        rows.append(row)
    return rows


def summary(records):
    values = [r["values"] for r in records]
    parents = defaultdict(int)
    for r in records:
        if r["source_long"]:
            parents[r["source_long"]] += r["values"]["views"]
    largest = max(parents, key=parents.get, default=None)
    others = [
        r["values"]["stayed_rate"]
        for r in records
        if r["source_long"]
        and r["source_long"] != largest
        and "stayed_rate" in r["values"]
    ]

    def stats(key):
        return [v[key] for v in values if key in v]

    views = stats("views")
    stay = stats("stayed_rate")
    top = max(values, key=lambda v: v["views"], default=None)
    rest = [v["stayed_rate"] for v in values if v is not top and "stayed_rate" in v]
    ev = [v for v in values if "likes" in v and v.get("engaged_views", 0) > 0]
    subs = [v for v in values if "subs_gained" in v and v["views"] > 0]
    feed = stats("shown_in_feed")
    seconds = stats("avg_view_s")
    return dict(
        n=len(values),
        parent_count=len(parents),
        top_parent=largest,
        stay_without_top_parent=mean(others) if others else None,
        at_least_3000=event([v >= EXPANDED for v in views]),
        views_median=median(views) if views else None,
        top_share=max(views) / sum(views) if sum(views) else None,
        feed_n=len(feed),
        feed_median=median(feed) if feed else None,
        stay_n=len(stay),
        stay_mean=mean(stay) if stay else None,
        stay_without_top=mean(rest) if rest else None,
        avg_view_n=len(seconds),
        avg_view_s_median=median(seconds) if seconds else None,
        like_ev_n=len(ev),
        likes_per_ev=sum(v["likes"] for v in ev) / sum(v["engaged_views"] for v in ev)
        if ev
        else None,
        sub_n=len(subs),
        subs_per_view=sum(v["subs_gained"] for v in subs)
        / sum(v["views"] for v in subs)
        if subs
        else None,
    )


def event(outcomes):
    n = len(outcomes)
    hits = sum(outcomes)
    dist = Beta(1 + hits, 1 + n - hits)
    return dict(
        hits=hits,
        n=n,
        mean=dist.mean if n else None,
        interval90=dist.interval(0.9) if n else None,
    )


def cohort(rows):
    result = {}
    for h in HOURS:
        due = [r["windows"][str(h)] for r in rows if str(h) in r["windows"]]
        result[str(h)] = dict(due=len(due), **summary([s for s in due if s]))
    initial = []
    expansion = []
    deltas = []
    feed = []
    early = {True: [], False: []}
    for r in rows:
        first, last = r["windows"].get("1"), r["windows"].get("48")
        if first and last:
            a, b = first["values"], last["values"]
            deltas.append(b["views"] - a["views"])
            if "shown_in_feed" in a and "shown_in_feed" in b:
                feed.append(b["shown_in_feed"] - a["shown_in_feed"])
        if first:
            n = first["values"]["views"]
            initial.append(n >= INITIAL)
            if last and INITIAL <= n < EXPANDED:
                expanded = last["values"]["views"] >= EXPANDED
                expansion.append(expanded)
                early[expanded].append(first)
    result["paired"] = dict(
        n=len(deltas),
        views_delta_median=median(deltas) if deltas else None,
        feed_n=len(feed),
        feed_delta_median=median(feed) if feed else None,
        expansion_with_stay_n=sum(
            "stayed_rate" in r["values"] for records in early.values() for r in records
        ),
        early_expanded=summary(early[True]),
        early_other=summary(early[False]),
    )
    result["initial"] = event(initial)
    result["expansion"] = event(expansion)
    result["latest"] = summary([r["latest"] for r in rows if "latest" in r])
    return result


def analyze(data, source="studio"):
    rows = observations(data, {"studio": data.snapshots, "public": data.public}[source])
    by_group = defaultdict(list, {"all": []})
    for row in rows:
        for group in row["groups"]:
            by_group[group].append(row)
    return dict(
        source=source,
        hours=HOURS,
        tolerance_min=TOLERANCE,
        initial_views=INITIAL,
        expanded_views=EXPANDED,
        rows=rows,
        groups={g: cohort(rs) for g, rs in by_group.items()},
    )


def reach_draws(data, draws, rng):
    """Shared Bayesian bootstrap of 48h Studio views, shrunk with the weight of PRIOR_VIDEOS global videos.

    The weights follow a Dirichlet distribution with parameters match + PRIOR_VIDEOS / n, so both the mean
    and the spread are those of (matching videos + PRIOR_VIDEOS) observations. A gamma variable of that shape
    is the sum of a global and a matching part, which every candidate shares: same tags, same world.
    """
    from audience.badm import DEFAULT_SHORT_VIEWS

    rows = [r for r in observations(data, data.snapshots) if r["windows"].get("48")]
    out = np.full((draws, len(data.candidates)), DEFAULT_SHORT_VIEWS, dtype=float)
    if not rows:
        return out
    views = np.array([r["windows"]["48"]["values"]["views"] for r in rows])
    everyone = rng.gamma(PRIOR_VIDEOS / len(rows), size=(draws, len(rows)))
    matching = rng.exponential(size=(draws, len(rows)))
    for j, c in enumerate(data.candidates):
        if c["format"] != "short":
            continue
        tags = set(c.get("tags", []))
        match = np.array(
            [
                bool(tags.intersection(data.videos[r["id"]].get("tags", [])))
                for r in rows
            ]
        )
        weights = everyone + match * matching
        out[:, j] = (weights * views).sum(axis=1) / weights.sum(axis=1)
    return out


def overview(data):
    lines = [
        "## 経過時間をそろえた Shorts の比較",
        "",
        f"公開後の各時点から前後{TOLERANCE}分以内の最寄りの記録を採用。観測数／経過済み本数を表示。欠測は補間しません。",
    ]

    def fmt(x, unit=""):
        if x is None:
            return "欠測"
        return f"{x:.1%}" if unit == "%" else f"{x:g}{unit}"

    for source in ("studio", "public"):
        groups = analyze(data, source)["groups"]
        if not groups:
            continue
        lines += ["", f"### {source}", ""]
        for name, g in groups.items():
            if name == "all" or name.startswith(("order:", "feature:", "day:")):
                for h in HOURS:
                    s = g[str(h)]
                    msg = f"- {name} {h}h　{s['n']}/{s['due']}本　再生中央値 {fmt(s['views_median'])}"
                    if source == "studio":
                        msg += f"　フィード表示中央値 {fmt(s['feed_median'])}（{s['feed_n']}本）　視聴選択平均 {fmt(s['stay_mean'], '%')}（{s['stay_n']}本）　平均視聴秒数の中央値 {fmt(s['avg_view_s_median'], '秒')}"
                    if h == 48:
                        msg += f"　3,000回以上 {s['at_least_3000']['hits']}/{s['n']}本"
                    lines.append(msg)
            if source == "studio" and name.startswith(("tag:", "feature:")):
                s = g["latest"]
                lines.append(
                    f"- {name} 最新累積・経過時間混在　視聴選択の動画平均 {fmt(s['stay_mean'], '%')}（{s['stay_n']}本）　最多再生の1本を除外 {fmt(s['stay_without_top'], '%')}　最多再生の本編系列を除外 {fmt(s['stay_without_top_parent'], '%')}（全{s['parent_count']}系列）　最多の再生シェア {fmt(s['top_share'], '%')}"
                )
        lines += [
            "",
            f"1時間で{INITIAL}回以上、続いて1時間で{INITIAL}〜{EXPANDED - 1}回のうち48時間で{EXPANDED}回以上。再生数の分析用基準で、推薦の有無は判別できません。",
        ]
        pairs = groups["all"]["paired"]
        lines.append(
            f"- 同一動画の1→48時間の増分中央値　再生 {fmt(pairs['views_delta_median'])}（{pairs['n']}本）　フィード表示 {fmt(pairs['feed_delta_median'])}（{pairs['feed_n']}本）"
        )
        for key in ("initial", "expansion"):
            e = groups["all"][key]
            text = f"- {key}　{e['hits']}/{e['n']}本"
            if e["n"]:
                lo, hi = e["interval90"]
                text += f"　事後平均 {e['mean']:.1%}（90%信用区間 {lo:.1%}〜{hi:.1%}）"
            lines.append(text if e["n"] else f"- {key}　判定可能な観測なし")
    return lines + [""]
