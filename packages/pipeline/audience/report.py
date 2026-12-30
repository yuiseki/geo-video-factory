"""Daily BADM report as Markdown (headings and bullets, no tables)."""

from __future__ import annotations

from audience.badm import (
    GOAL_HOURS,
    GOAL_SUBSCRIBERS,
    JST,
    Data,
    attributed_subscribers,
    current_hours,
    direct_subscribers,
    posteriors,
    publish_order,
    required_pace,
    thompson,
    watch_hours_fast,
)
from audience.windows import overview, observations
from audience.conjugate import PRIORS, Beta, Gamma


def _fmt_rate(dist: Beta | Gamma) -> str:
    lo, hi = dist.interval(0.9)
    return f"{dist.mean * 100:.2f}% (90% 区間 {lo * 100:.2f}〜{hi * 100:.2f}%)"


METRIC_NAMES = {
    "click": "クリック率",
    "stay": "スワイプされず見られた割合",
    "like": "高評価率",
    "comment": "コメント率",
    "sub": "登録率",
    "inflow": "Shorts からの流入率",
}


STATUS_NAMES = {"delivered": "100回以上", "undelivered": "100回未満", "pending": "判定待ち (公開から 1 時間未満)"}


def reactions(data: Data, top: int = 5) -> list[str]:
    """Likes and comments per format, and the videos people wrote the most about.

    Counts are the larger of Studio and the public page. For reference only: nothing is decided by it.
    """
    lines = ["## 高評価とコメント (公開後累積、参考値)", ""]
    known = []
    for fmt, name in (("short", "ショート"), ("long", "長尺")):
        rows = [
            (data.videos[vid].get("title", vid), name, v)
            for vid, v in data.latest.videos.items()
            if data.videos.get(vid, {}).get("format") == fmt and v.get("views") and "likes" in v and "comments" in v
        ]
        if not rows:
            continue
        known += rows
        views, likes, comments = (sum(v[k] for _, _, v in rows) for k in ("views", "likes", "comments"))
        lines.append(
            f"- {name} {len(rows)} 本: 高評価 {likes:.0f} 件 (1,000 再生あたり {1000 * likes / views:.1f} 件)、"
            f"コメント {comments:.0f} 件 ({sum(v['comments'] > 0 for _, _, v in rows)} 本に付いた)"
        )
    for title, name, v in sorted(known, key=lambda r: -r[2]["comments"])[:top]:
        if v["comments"]:
            lines.append(
                f"- {title} ({name}): コメント {v['comments']} 件、高評価 {v['likes']} 件、再生 {v['views']} 回"
            )
    return lines + [""]


def report(data: Data, seed: int | None = None, draws: int = 2000) -> str:
    post = posteriors(data)
    ch = data.latest.channel
    hours, subs = current_hours(data), float(ch.get("subscribers", 0))
    lines = [f"# BADM の日次報告 ({data.latest.taken_at.astimezone(JST):%Y-%m-%d %H:%M} JST の数字)", ""]
    lines += ["## 数字の出どころ", ""]
    for name, snaps in (("Studio", data.snapshots), ("公開ページ", data.public)):
        when = f"{snaps[-1].taken_at.astimezone(JST):%Y-%m-%d %H:%M} JST" if snaps else "なし"
        lines.append(f"- {name} の最新: {when}")
    observers = {
        ", ".join(f"{k}={v}" for k, v in sorted(snap.observer.items())) or "記録なし" for snap in data.snapshots
    }
    attributed = sum(attributed_subscribers(data).values())
    lines += [
        f"- Studio を読んだ観測者: {'、'.join(sorted(observers))}",
        "- 公開順の速報再生数は両系列の最大値。率と平均は Studio。登録者数は新しいほう。",
        f"- 登録者 {subs:.0f} 人のうち、動画ごとの登録 (各動画の全記録中の最大値) の合計は {attributed:.0f} 人。"
        f"差分 {direct_subscribers(data):.0f} 人の経路は不明。登録解除や反映遅延を含み得ます。",
        "",
    ]

    lines += [
        "## 目標までのペース",
        "",
        f"- 現在: 長編の総再生時間 {hours:.1f} 時間 / {GOAL_HOURS:.0f}、登録者 {subs:.0f} 人 / {GOAL_SUBSCRIBERS:.0f}",
        f"- 再生時間の内訳: Studio の直近 12 か月 {float(ch.get('watch_hours_12m', 0)):.1f} 時間"
        f" (データの日付 {ch.get('watch_hours_data_date', '不明')})、"
        f"長編ごとの再生時間の和 (Studio の動画ごとの値、無ければ再生数 × 平均視聴時間) {watch_hours_fast(data):.1f} 時間。大きいほうを使う。",
        f"- 長編 1 回あたりの平均視聴時間: {post.long_watch_s / 60:.1f} 分 (これまでの長編の加重平均)",
    ]
    for days in (30, 180, 365):
        p = required_pace(hours, subs, days, post.long_watch_s / 60)
        lines.append(
            f"- {days} 日で届くには: 長編 1 日 {p.long_views_per_day:.0f} 回 ({p.watch_hours_per_day:.1f} 時間)、"
            f"登録者 1 日 {p.subscribers_per_day:.1f} 人"
        )
    lines.append("")

    lines += ["## 公開の順番 (Shorts、1 日の推薦予算の仮説)", ""]
    for row in publish_order(data):
        state = STATUS_NAMES[row.status]
        lines.append(
            f"- {row.day} {row.rank} 本目 {row.published_at.astimezone(JST):%H:%M} {row.video_id}: "
            f"{row.views:.0f} 回、{state}"
        )
    lines.append("")

    lines += reactions(data)
    lines += overview(data)
    lines += ["## Studio 最新の Shorts 実測値（公開後累積）", ""]
    if data.snapshots:
        for vid, v in data.studio.videos.items():
            meta = data.videos.get(vid, {})
            if meta.get("format") != "short":
                continue
            rate = f"{v['stayed_rate']:.1%}" if "stayed_rate" in v else "欠測"
            lines.append(
                f"- {meta.get('title', vid)}　再生 {v.get('views', '欠測')}　表示 {v.get('shown_in_feed', '欠測')}　選択 {rate}　平均秒 {v.get('avg_view_s', '欠測')}　EV {v.get('engaged_views', '欠測')}　高評価 {v.get('likes', '欠測')}　登録 {v.get('subs_gained', '欠測')}"
            )
    lines.append("")
    lines += ["## 動画ごとの人の反応 (事後平均と 90% 区間)", ""]
    for vid, metrics in sorted(post.per_video.items(), key=lambda kv: -kv[1].get("like", PRIORS["like"]).mean):
        title = data.videos[vid].get("title", vid)
        lines.append(f"- {title} ({data.videos[vid]['format']})")
        for m, dist in metrics.items():
            lines.append(f"  - {METRIC_NAMES[m]}: {_fmt_rate(dist)}")
    lines.append("")

    lines += ["## タグごとの人の反応 (同じタグの動画をまとめた事後分布)", ""]
    for (fmt, tag), metrics in sorted(post.per_tag.items(), key=lambda kv: -kv[1].get("like", PRIORS["like"]).mean):
        lines.append(
            f"- {tag} ({fmt}): " + "、".join(f"{METRIC_NAMES[m]} {d.mean * 100:.2f}%" for m, d in metrics.items())
        )
    lines.append("")

    lines += ["## 企画の候補 (Thompson sampling)", ""]
    count = sum(c["format"] == "short" for c in data.candidates)
    n48 = sum(bool(r["windows"].get("48")) for r in observations(data, data.snapshots))
    lines.append(
        f"- 候補 {len(data.candidates)} 件（Shorts {count} 件）。乱数シード {seed}、抽選 {draws} 回。順位は候補内の相対評価です。"
    )
    lines.append(
        f"- Shorts の48時間観測 {n48} 本。"
        + ("タグ別に再標本化。" if n48 else "データ不足。Shorts の仮定値は一律1,000回。")
    )
    ranking = thompson(data, post, draws=draws, seed=seed)
    if not ranking:
        lines.append("- 候補がありません (candidates.json)。")
    for row in ranking:
        lines.append(
            f"- {row.slug} ({row.format}): 最良になる確率 {row.p_best * 100:.0f}%、"
            f"目標への寄与の平均 {row.mean_score * 1e6:.1f} (百万分率)"
        )
    lines += [
        "",
        "## 注意",
        "",
        "- 公開順の再生数のみ両系列の最大値。率の推定は Studio のみ。100回未満の Shorts は反応の共役更新から除き、経過時間別集計には残します。",
        "- Shorts の選択件数は表示回数×選択率の近似。高評価・コメントは実測EVが必要。分母がない場合は事後分布を省略します。",
        "- 企画の候補の寄与は、タグごとの事後分布から引いた率で数える。尺と題の効果はまだ入っていない。",
        "",
    ]
    return "\n".join(lines)
