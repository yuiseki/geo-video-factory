"""Long videos by traffic source: how often the thumbnail was shown, and how often it was chosen.

The overall click rate moves with the mix of sources, so titles and thumbnails are read source by source.

Usage, in packages/pipeline (reads only):
    python3 -m audience.long_reach --data ../../tmp/.cache/badm [--as-of 2026-12-27T21:00:00+09:00]
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from audience.badm import as_of
from audience.store import JST, Data, _parse_time, load

SOURCES = {"全体": "", "関連動画": "suggested_", "ブラウジング機能": "browse_", "YouTube 検索": "search_"}
ENOUGH = 500  # impressions needed before a click rate is judged


def interval(clicks: int, shown: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval of a click rate."""
    p, n = clicks / shown, shown
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (mid - half) / (1 + z * z / n)), min(1.0, (mid + half) / (1 + z * z / n))


def reach(values: dict) -> dict[str, tuple[int, int]]:
    """source -> (impressions, clicks). Clicks are rebuilt from the rounded rate, so they are approximate."""
    out = {}
    for name, key in SOURCES.items():
        shown, rate = values.get(key + "impressions"), values.get(key + "ctr")
        if shown and rate is not None:
            out[name] = (shown, round(shown * rate))
    return out


def longs(data: Data) -> list[tuple[dict, dict]]:
    """(video, latest Studio values), oldest first."""
    seen = data.studio.videos if data.studio else {}
    metas = sorted(data.videos.values(), key=lambda m: _parse_time(m["published_at"]))
    return [(m, seen[m["id"]]) for m in metas if m["format"] == "long" and m["id"] in seen]


def pooled(data: Data) -> dict[str, tuple[int, int]]:
    out: dict[str, tuple[int, int]] = {}
    for _, values in longs(data):
        for name, (shown, clicks) in reach(values).items():
            a, b = out.get(name, (0, 0))
            out[name] = (a + shown, b + clicks)
    return out


def _line(name: str, shown: int, clicks: int) -> str:
    lo, hi = interval(clicks, shown)
    wait = "" if shown >= ENOUGH else f"。{ENOUGH} 回未満なので、まだ判定しない"
    return f"  - {name}: {shown} 回、クリック率 {clicks / shown:.2%} (95% の幅 {lo:.1%}〜{hi:.1%}){wait}"


def report(data: Data) -> str:
    if not data.studio:
        return "Studio の記録がありません"
    out = [f"Studio の最新の記録: {data.studio.taken_at.astimezone(JST):%Y-%m-%d %H:%M}", "", "- 長編の合計"]
    out += [_line(n, *v) for n, v in pooled(data).items()]
    for meta, v in longs(data):
        start = _parse_time(meta["published_at"]).astimezone(JST)
        keep = f"{v['intro_retention']:.1%}" if "intro_retention" in v else "記録なし"
        time = f"{v['avg_view_s'] / 60:.1f} 分" if "avg_view_s" in v else "記録なし"
        out.append(f"- {start:%m-%d} {meta['id']}「{meta.get('title', '')}」")
        out.append(f"  - 再生 {v.get('views', '記録なし')}、平均視聴時間 {time}、冒頭30秒の維持率 {keep}")
        out += [_line(n, *r) for n, r in reach(v).items()]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read long videos by traffic source")
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--as-of", type=_parse_time, help="ISO 8601 cutoff; later records are ignored")
    args = parser.parse_args(argv)
    data = load(args.data)
    print(report(as_of(data, args.as_of) if args.as_of else data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
