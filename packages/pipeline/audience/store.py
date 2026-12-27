"""Reading the BADM data directory: videos.json, features.json, snapshots/, public/, candidates.json.

Every value is checked on the way in (counts are finite and not negative, rates are within 0..1), so
a mistyped Studio record stops the run and does not bend a posterior.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from functools import cached_property
from pathlib import Path

import numpy as np

from audience.sources import Snapshot, latest_state, merge

JST = timezone(timedelta(hours=9))


def _rate(values: dict, key: str) -> float:
    rate = float(values[key])
    if not 0.0 <= rate <= 1.0:
        raise ValueError(f"{key} {rate} must be a fraction within 0..1 (write 0.052, not 5.2)")
    return rate


@dataclass
class Data:
    videos: dict[str, dict]
    snapshots: list[Snapshot]  # Studio, oldest first
    candidates: list[dict] = field(default_factory=list)
    public: list[Snapshot] = field(default_factory=list)  # public page, oldest first

    @cached_property
    def studio(self) -> Snapshot | None:
        """Studio's newest known values, put together from partial reads (see sources.latest_state)."""
        return latest_state(self.snapshots)

    @cached_property
    def latest(self) -> Snapshot:
        """The latest state, Studio and the public page merged value by value (see sources.py)."""
        return merge(self.studio, latest_state(self.public))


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
                "suggested_impressions",
                "browse_impressions",
                "search_impressions",
                "from_shorts",
                "avg_view_s",
                "watch_hours",
            ):
                if k in values and (type(values[k]) not in (int, float) or not np.isfinite(values[k]) or values[k] < 0):
                    raise ValueError(f"{path}: {vid} invalid {k}")
            for k in (
                "ctr",
                "suggested_ctr",
                "browse_ctr",
                "search_ctr",
                "intro_retention",
                "stayed_rate",
                "completion_rate",
            ):
                if k in values:
                    _rate(values, k)
        out.append(
            Snapshot(
                _parse_time(raw["taken_at"]), raw.get("channel", {}), raw.get("videos", {}), raw.get("observer", {})
            )
        )
    return sorted(out, key=lambda s: s.taken_at)
