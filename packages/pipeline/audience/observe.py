"""Observation schedule for BADM: when each video must be read in Studio.

Studio collection costs about 27 seconds per video, so reading every video at
every point does not scale. Instead each video is read at points anchored to
its own publish time. Mandatory points (1, 6, 24, 48 hours) are what BADM
aggregates directly. Three hours is mandatory for Shorts, to test whether the early
stayed rate and viewing time tell which Shorts keep being recommended. The rest are
stored for a future time-series model.

A snapshot holds only the videos read at its ``taken_at``. Nothing is carried
forward into the file: BADM puts partial reads together when it loads them
(``sources.latest_state``), so the record stays honest about what was observed.

Usage (prints what to read in Studio now, most urgent first):
    python3 -m audience.observe --data tmp/.cache/badm

Watch hours come from long videos only, and they keep growing after the last
point. A long video is therefore also due once a day for as long as it exists.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta

# (hours after publish, tolerance minutes, mandatory)
POINTS: tuple[tuple[float, int, bool], ...] = (
    (0.25, 5, False),
    (0.5, 5, False),
    (1, 15, True),
    (3, 30, False),  # mandatory for Shorts; wide enough to read between hourly uploads
    (6, 15, True),
    (12, 15, False),
    (24, 15, True),
    (36, 15, False),
    (48, 15, True),
    (72, 30, False),
    (24 * 7, 180, False),
    (24 * 28, 720, False),
)


SHORT_MANDATORY_HOURS = 3
LONG_DAILY = timedelta(hours=24)


@dataclass(frozen=True)
class Due:
    video_id: str
    point_hours: float
    mandatory: bool
    deadline: datetime


def _parse(text: str) -> datetime:
    return datetime.fromisoformat(text)


def due_videos(videos: list[dict], observed: dict[str, list[datetime]],
               now: datetime) -> list[Due]:
    """Videos whose next observation point is due at ``now``.

    ``observed`` maps video id to the taken_at times of past Studio snapshots
    that actually observed it (not carried over). A point counts as covered
    when an observation falls within its tolerance window. Points whose
    window has fully passed uncovered are still returned (late is better
    than never) until the next point becomes due.
    """
    out: list[Due] = []
    for video in videos:
        published = _parse(video["published_at"])
        seen = observed.get(video["id"], [])
        point = None
        for hours, tol_min, mandatory in POINTS:
            target = published + timedelta(hours=hours)
            tol = timedelta(minutes=tol_min)
            if now < target - tol:
                break
            # Covered by any observation at or after the window start.
            # A late observation still covers the point; without this,
            # videos published before the scheduler existed would stay
            # due for their 15-minute point forever.
            if any(t >= target - tol for t in seen):
                continue
            must = mandatory or (hours == SHORT_MANDATORY_HOURS and video.get("format") == "short")
            point = Due(video["id"], hours, must, target + tol)
            break
        last = max(seen, default=None)
        if point is None and video.get("format") == "long" and (last is None or now - last >= LONG_DAILY):
            # No point is due, yet a long video still needs its watch hours read once a day.
            age = (now - published).total_seconds() / 3600
            point = Due(video["id"], age, True, (last or now) + LONG_DAILY)
        if point:
            out.append(point)
    # Mandatory first, then earliest deadline: the collection budget goes
    # to the points BADM aggregates and to whichever expires first.
    return sorted(out, key=lambda d: (not d.mandatory, d.deadline))


def public_interval_minutes(age_hours: float) -> int:
    """Public-page observation interval by video age (hours)."""
    if age_hours < 3:
        return 5
    if age_hours < 24:
        return 15
    if age_hours < 72:
        return 30
    if age_hours < 24 * 7:
        return 60
    if age_hours < 24 * 28:
        return 360
    return 1440


def observed_times(snapshots) -> dict[str, list[datetime]]:
    """Video id to the taken_at of every Studio record that read it.

    An entry counts only when it carries views, the mandatory core
    field. A partial record holding only completion_rate is stored
    data, not a mandatory-point observation, so it never suppresses
    the next reading of views and the other mandatory fields.
    """
    seen: dict[str, list[datetime]] = {}
    for snap in snapshots:
        for vid, vals in snap.videos.items():
            if isinstance(vals, dict) and "views" in vals:
                seen.setdefault(vid, []).append(snap.taken_at)
    return seen


def main(argv: list[str] | None = None) -> int:  # pragma: no cover (reads the data directory)
    from pathlib import Path

    from audience.store import JST, load

    parser = argparse.ArgumentParser(description="List the videos to read in Studio now")
    parser.add_argument("--data", required=True, help="BADM data directory")
    args = parser.parse_args(argv)
    data = load(Path(args.data))
    now = datetime.now(JST)
    dues = due_videos(list(data.videos.values()), observed_times(data.snapshots), now)
    if not dues:
        print("いま読む動画はありません")
    for due in dues:
        meta = data.videos[due.video_id]
        kind = "必須" if due.mandatory else "任意"
        print(f"{due.video_id}\t{meta.get('format')}\t{kind}\t公開後 {due.point_hours:g} 時間\t"
              f"締切 {due.deadline.astimezone(JST):%m-%d %H:%M}\t{meta.get('title', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
