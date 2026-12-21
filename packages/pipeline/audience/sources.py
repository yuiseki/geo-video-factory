"""Two sources of the same counts: Studio snapshots and public-page snapshots.

Studio (`snapshots/`) holds every value but arrives slowly. The public page (`public/`, each file
marked `"source": "public"`) holds only views, likes, comments and the channel subscribers, but can
be read every few minutes. The latest state takes, value by value:

- cumulative counts: the larger of the two latest values (each source lags in its own way, and a
  count does not go down except for small corrections);
- rates and averages (ctr, stayed_rate, avg_view_s): Studio only, since the public page has none;
- channel subscribers: the newer of the two sources (the count can go down when people leave);
- everything else on the channel (watch_hours_12m): Studio.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

RATE_FIELDS = frozenset({"ctr", "stayed_rate", "avg_view_s"})


@dataclass
class Snapshot:
    taken_at: datetime
    channel: dict
    videos: dict[str, dict]
    # Who read Studio and in which state, e.g. {"account": "editor", "acting_as": "geo-video-factory"}.
    # Studio shows a video's subscriptions differently by observer, so the record keeps it.
    observer: dict = field(default_factory=dict)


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
    if "subscribers" in public.channel and (public.taken_at >= studio.taken_at or "subscribers" not in channel):
        channel["subscribers"] = public.channel["subscribers"]
    return Snapshot(max(studio.taken_at, public.taken_at), channel, videos)
