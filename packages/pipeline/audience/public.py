"""Public-page snapshot for BADM: views, likes, comments and the channel subscribers.

Anyone can read these within minutes, without YouTube Studio, so they are collected often. Each
snapshot is written to `<data>/public/<YYYY-MM-DDTHHMM>.json` and marked `"source": "public"`,
apart from the Studio snapshots in `<data>/snapshots/`. badm.load merges the two (sources.py).

A run reads the videos that are due by age (every 5 minutes when new, once a day when old) and
writes only those. `--all` reads every video.

Usage:
    python3 -m audience.public --data tmp/.cache/badm
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterable

from audience.observe import public_interval_minutes

JST = timezone(timedelta(hours=9))
CHANNEL_ID = "UCT5CcsUR-qEPTuB-JOfHv8w"  # 地理動画工場
FIELDS = {"view_count": "views", "like_count": "likes", "comment_count": "comments"}


def collect(known_ids: Iterable[str], list_tab: Callable[[str], list[str]],
            fetch_video: Callable[[str], dict | None], now: datetime,
            skip_ids: Iterable[str] = ()) -> dict:
    skip = set(skip_ids)
    ids = [vid for vid in dict.fromkeys(
        [*known_ids, *list_tab("videos"), *list_tab("shorts")])
        if vid not in skip]
    videos, subscribers = {}, None
    for vid in ids:
        info = fetch_video(vid)
        if not info:
            continue
        values = {name: info[key] for key, name in FIELDS.items() if info.get(key) is not None}
        if values:
            videos[vid] = values
        if subscribers is None and info.get("channel_follower_count") is not None:
            subscribers = info["channel_follower_count"]
    channel = {} if subscribers is None else {"subscribers": subscribers}
    return {"source": "public", "taken_at": now.astimezone(JST).isoformat(timespec="seconds"),
            "channel": channel, "videos": videos}


def write_snapshot(root: Path, snap: dict) -> Path:
    stamp = datetime.fromisoformat(snap["taken_at"]).astimezone(JST).strftime("%Y-%m-%dT%H%M")
    out = Path(root) / "public" / f"{stamp}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def _yt_dlp(*args: str) -> str:  # pragma: no cover (network)
    done = subprocess.run(["yt-dlp", "-q", "--no-warnings", *args], capture_output=True, text=True, timeout=120)
    return done.stdout if done.returncode == 0 else ""


def _list_tab(channel: str) -> Callable[[str], list[str]]:  # pragma: no cover (network)
    url = f"https://www.youtube.com/channel/{channel}"
    return lambda tab: _yt_dlp("--flat-playlist", "--print", "id", f"{url}/{tab}").split()


def _fetch_video(vid: str) -> dict | None:  # pragma: no cover (network)
    text = _yt_dlp("-j", "--skip-download", f"https://www.youtube.com/watch?v={vid}")
    return json.loads(text) if text.strip() else None


SLACK = timedelta(minutes=1)  # the job starts a little late or early; do not slip a whole cycle


def last_seen(root: Path) -> dict[str, datetime]:
    """When the public page of each video was last read, from the files in public/."""
    seen: dict[str, datetime] = {}
    for path in sorted((Path(root) / "public").glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        when = datetime.fromisoformat(raw["taken_at"])
        for vid in raw.get("videos", {}):
            seen[vid] = max(when, seen.get(vid, when))
    return seen


def due_ids(videos: list[dict], seen: dict[str, datetime], now: datetime) -> list[str]:
    """Known ids whose public page is due, by age (observe.public_interval_minutes).

    Fetching one video takes seconds, so reading every video every five
    minutes does not scale. A young video is read every run, an old one once
    a day, and none is ever dropped: long videos keep adding watch hours.
    """
    out = []
    for v in videos:
        age = (now - datetime.fromisoformat(v["published_at"])).total_seconds() / 3600
        interval = timedelta(minutes=public_interval_minutes(age))
        if v["id"] not in seen or now - seen[v["id"]] >= interval - SLACK:
            out.append(v["id"])
    return out


def main(argv: list[str] | None = None) -> int:  # pragma: no cover (network)
    parser = argparse.ArgumentParser(description="Write a public-page snapshot for BADM")
    parser.add_argument("--data", required=True, help="BADM data directory (videos.json, public/)")
    parser.add_argument("--channel", default=CHANNEL_ID)
    parser.add_argument("--all", action="store_true",
                        help="read every video now, whatever its age")
    args = parser.parse_args(argv)
    root = Path(args.data)
    videos = json.loads((root / "videos.json").read_text(encoding="utf-8"))
    now = datetime.now(JST)
    known = due_ids(videos, {} if args.all else last_seen(root), now)
    if not known and videos:
        # Every run reads at least one page, since the subscriber count comes with it.
        known = [max(videos, key=lambda v: v["published_at"])["id"]]
    skip = [v["id"] for v in videos if v["id"] not in known]
    snap = collect(known, _list_tab(args.channel), _fetch_video, now,
                   skip_ids=skip)
    print(write_snapshot(root, snap))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
