"""Two sources of the same counts: Studio snapshots and public-page snapshots.

Studio (`snapshots/`) holds every value but arrives slowly. The public page (`public/`, each file
marked `"source": "public"`) holds only views, likes, comments and the channel subscribers, but can
be read every few minutes. The latest state takes, value by value:

- cumulative counts: the larger of the two latest values (each source lags in its own way, and a
  count does not go down except for small corrections);
- rates and averages (ctr, stayed_rate, completion_rate, avg_view_s): Studio only, since the public page has none;
- channel subscribers: the newer of the two sources (the count can go down when people leave);
- everything else on the channel (watch_hours_12m): Studio.

Neither source reads every video every time: Studio reads the videos whose observation point is
due, the public page reads old videos less often. A file holds only what was read at its
`taken_at`. `latest_state` puts the files of one source together, value by value, so that a
partial read never drops the videos it did not look at.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

RATE_FIELDS = frozenset({"ctr", "stayed_rate", "completion_rate", "avg_view_s"})


@dataclass
class Snapshot:
    taken_at: datetime
    channel: dict
    videos: dict[str, dict]
    # Who read Studio and in which state, e.g. {"account": "editor", "acting_as": "geo-video-factory"}.
    # Studio shows a video's subscriptions differently by observer, so the record keeps it.
    observer: dict = field(default_factory=dict)
    # When each channel value was read; filled by latest_state, where values come from several files.
    channel_times: dict = field(default_factory=dict)


def latest_state(snapshots: list[Snapshot]) -> Snapshot | None:
    """One source's newest known values: each value from the newest record that has it."""
    if not snapshots:
        return None
    channel: dict = {}
    times: dict = {}
    videos: dict[str, dict] = {}
    for snap in snapshots:  # oldest first, so later records overwrite
        for key, value in snap.channel.items():
            channel[key], times[key] = value, snap.taken_at
        for vid, values in snap.videos.items():
            videos.setdefault(vid, {}).update(values)
    last = snapshots[-1]
    return Snapshot(last.taken_at, channel, videos, last.observer, times)


def _merge_video(studio: dict, public: dict) -> dict:
    out = dict(studio)
    for key, value in public.items():
        if key in RATE_FIELDS:
            continue
        out[key] = max(value, out[key]) if key in out else value
    return out


def merge(studio: Snapshot | None, public: Snapshot | None) -> Snapshot:
    if studio is None and public is None:
        raise ValueError("no snapshot from Studio or from the public page")
    if public is None:
        return studio
    if studio is None:
        return public
    videos = {vid: _merge_video(studio.videos.get(vid, {}), public.videos.get(vid, {}))
              for vid in {**studio.videos, **public.videos}}
    channel = dict(studio.channel)
    read_at = lambda snap: snap.channel_times.get("subscribers", snap.taken_at)  # noqa: E731
    if "subscribers" in public.channel and (read_at(public) >= read_at(studio) or "subscribers" not in channel):
        channel["subscribers"] = public.channel["subscribers"]
    return Snapshot(max(studio.taken_at, public.taken_at), channel, videos)
