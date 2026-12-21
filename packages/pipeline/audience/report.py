"""Daily BADM report as Markdown (headings and bullets, no tables)."""

from __future__ import annotations

from audience.badm import (GOAL_HOURS, GOAL_SUBSCRIBERS, JST, Data, attributed_subscribers, current_hours,
                           direct_subscribers, posteriors, publish_order, required_pace, thompson,
                           watch_hours_fast)
from audience.conjugate import PRIORS, Beta, Gamma


def _fmt_rate(dist: Beta | Gamma) -> str:
    lo, hi = dist.interval(0.9)
    return f"{dist.mean * 100:.2f}% (90% 区間 {lo * 100:.2f}〜{hi * 100:.2f}%)"


METRIC_NAMES = {"click": "クリック率", "stay": "スワイプされず見られた割合", "like": "高評価率",
                "comment": "コメント率", "sub": "登録率", "inflow": "Shorts からの流入率"}


STATUS_NAMES = {"delivered": "配信あり", "undelivered": "未配信", "pending": "判定待ち (公開から 1 時間未満)"}


def report(data: Data, seed: int | None = None, draws: int = 2000) -> str:
    post = posteriors(data)
    ch = data.latest.channel
    hours, subs = current_hours(data), float(ch.get("subscribers", 0))
    lines = [f"# BADM の日次報告 ({data.latest.taken_at.astimezone(JST):%Y-%m-%d %H:%M} JST の数字)", ""]
    lines += ["## 数字の出どころ", ""]
    for name, snaps in (("Studio", data.snapshots), ("公開ページ", data.public)):
        when = f"{snaps[-1].taken_at.astimezone(JST):%Y-%m-%d %H:%M} JST" if snaps else "なし"
        lines.append(f"- {name} の最新: {when}")
    observers = {", ".join(f"{k}={v}" for k, v in sorted(snap.observer.items())) or "記録なし"
                 for snap in data.snapshots}
    attributed = sum(attributed_subscribers(data).values())
    lines += [f"- Studio を読んだ観測者: {'、'.join(sorted(observers))}",
              "- 再生数、高評価、コメントは、2 つのうち大きいほう。率と平均は Studio。登録者数は新しいほう。",
              f"- 登録者 {subs:.0f} 人のうち、動画ごとの登録 (どの記録でも最大の値) の合計は {attributed:.0f} 人。"
              f"残りの動画を見ずに登録した {direct_subscribers(data):.0f} 人は、どの動画にも数えない。", ""]

    lines += ["## 目標までのペース", "",
              f"- 現在: 長編の総再生時間 {hours:.1f} 時間 / {GOAL_HOURS:.0f}、登録者 {subs:.0f} 人 / {GOAL_SUBSCRIBERS:.0f}",
              f"- 再生時間の内訳: Studio の直近 12 か月 {float(ch.get('watch_hours_12m', 0)):.1f} 時間"
              f" (データの日付 {ch.get('watch_hours_data_date', '不明')})、"
              f"長編ごとの再生数 × 平均視聴時間の和 {watch_hours_fast(data):.1f} 時間。大きいほうを使う。",
              f"- 長編 1 回あたりの平均視聴時間: {post.long_watch_s / 60:.1f} 分 (これまでの長編の加重平均)"]
    for days in (30, 180, 365):
        p = required_pace(hours, subs, days, post.long_watch_s / 60)
        lines.append(f"- {days} 日で届くには: 長編 1 日 {p.long_views_per_day:.0f} 回 ({p.watch_hours_per_day:.1f} 時間)、"
                     f"登録者 1 日 {p.subscribers_per_day:.1f} 人")
    lines.append("")

    lines += ["## 公開の順番 (Shorts、1 日の推薦予算の仮説)", ""]
    for row in publish_order(data):
        state = STATUS_NAMES[row.status]
        lines.append(f"- {row.day} {row.rank} 本目 {row.published_at.astimezone(JST):%H:%M} {row.video_id}: "
                     f"{row.views:.0f} 回、{state}")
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
        lines.append(f"- {tag} ({fmt}): " + "、".join(
            f"{METRIC_NAMES[m]} {d.mean * 100:.2f}%" for m, d in metrics.items()))
    lines.append("")

    lines += ["## 企画の候補 (Thompson sampling)", ""]
    ranking = thompson(data, post, draws=draws, seed=seed)
    if not ranking:
        lines.append("- 候補がありません (candidates.json)。")
    for row in ranking:
        lines.append(f"- {row.slug} ({row.format}): 最良になる確率 {row.p_best * 100:.0f}%、"
                     f"目標への寄与の平均 {row.mean_score * 1e6:.1f} (百万分率)")
    lines += ["", "## 注意", "",
              "- 再生が 10 回未満の Shorts (未配信と判定待ち) は、人の反応の率と平均から外している。",
              "- 率の分母: 長編はインプレッションと再生、Shorts は表示 (再生) とスワイプされずに見た人。",
              "- 企画の候補の寄与は、タグごとの事後分布から引いた率で数える。尺と題の効果はまだ入っていない。", ""]
    return "\n".join(lines)
