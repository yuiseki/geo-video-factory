"""The decision as Markdown: what was chosen, why, how sure, and what comes next."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np

from audience import next_step
from audience.badm import current_hours
from audience.decide import NEAR
from audience.thompson import GOAL_HOURS, GOAL_SUBSCRIBERS

PPM = 1e6


def near(ideas) -> str:
    """The ideas, best first, that the random draws alone may put in first place."""
    n = sum(i.value >= NEAR * ideas[0].value for i in ideas)
    return f" (上位 {n} 件は僅差で、乱数の種を変えると入れ替わることがある)" if n > 1 else ""


def render(data, model, values, before, chosen, log, themes, work, ask, rules, today: date) -> str:
    beta = model.fit.beta
    out = [f"# 次の行動 ({today})", "", "単位の「点」は、目標への前進の百万分率です。", "", "## 長編の枠", ""]
    for old, new in zip(before, chosen):
        if new.day not in log:
            out.append(f"- {new.day} {new.slug} ({new.state})")
            continue
        ideas = sorted(log[new.day].values(), key=lambda i: -i.value)
        got = next(i for i in ideas if i.slug == new.slug)
        second = next((i for i in ideas if i.slug != new.slug), got)
        was = "" if old.slug in ("", new.slug) else f"、前の案は {old.slug}"
        if old.slug in log[new.day] and was:
            was += f" ({log[new.day][old.slug].value * PPM:.1f} 点)"
        out.append(
            f"- {new.day} {new.slug}: {got.value * PPM:.1f} 点 (前進 {got.earn * PPM:.1f}、学び {got.learn * PPM:.1f})。"
            f"次点は {second.slug} {second.value * PPM:.1f} 点{was}{near(ideas)}"
        )
    slugs = list(values.longs)
    reward = model.unit["long"] * model.views(values.x["long"], "long", beta)
    top = np.bincount(reward.argmax(1), minlength=len(slugs)) / len(reward)
    out += ["", "## どれだけ確かか", ""]
    for fmt, name in (("short", "Shorts"), ("long", "長編")):
        ours, base, n = model.held_out(fmt)
        word = "要素の情報は役に立っている" if ours > base else "要素では当てられていない。順番は仮説として扱う"
        out.append(f"- {name} {n} 本を 1 日ずつ隠した試験: 要素あり {ours:.2f}、要素なし {base:.2f} ビット。{word}")
    for fmt, name in (("short", "Shorts"), ("long", "長編")):
        chains = model.views(values.x[fmt], fmt, beta).T
        worst = min(next_step.effective_draws(c) for c in chains)
        out.append(f"- {name}の再生の見込みに使った標本 {len(beta):,} 個は、独立な標本 {worst:,.0f} 個ぶん以上")
    best = int(reward.mean(0).argmax())
    out.append(
        f"- 長編で最良になる確率は、1 位の {slugs[int(top.argmax())]} でも {top.max():.0%}。"
        f"正解を知っていれば増える分は 1 本 {(reward.max(1).mean() - reward[:, best].mean()) * PPM:.1f} 点"
    )
    views = model.views(values.x["long"], "long", beta).mean(0)
    median = 10 ** np.median(beta @ values.x["long"].T, axis=0)
    order = [slugs.index(s.slug) for s in chosen if s.slug in slugs]
    if order:
        out.append(f"- 選んだ長編の 48 時間の再生の見込み: 中央値は 1 本 {median[order].min():.0f}〜{median[order].max():.0f} 回、"
            f"まれな大当たりを含む平均は {views[order].min():.0f}〜{views[order].max():.0f} 回")
    out += ["", "## 次に作る Shorts の型", ""]
    p = model.ranks(values.x["short"], "short", beta)[:, :, -1].mean(0)
    chance = {",".join(t): q for t, q in zip(values.themes, p)}
    if note := near(sorted(themes.values(), key=lambda i: -i.value)):
        out += [f"上位の順番は確かではない{note}", ""]
    for i in sorted(themes.values(), key=lambda i: -i.value)[:8]:
        out.append(
            f"- {i.slug}: {i.value * PPM:.1f} 点 (前進 {i.earn * PPM:.1f}、学び {i.learn * PPM:.1f})、1 万回を超える確率 {chance[i.slug]:.0%}"
        )
    out += ["", "## 作業の順番 (締め切りの早い順)", ""]
    out += [f"- {w.due} まで: {w.what}" for w in work] or ["- なし"]
    hours, subs = current_hours(data), float(data.latest.channel.get("subscribers", 0))
    left = (date.fromisoformat(rules["horizon"]) - today).days
    out += ["", f"## 目標 ({rules['horizon']} まで残り {left} 日)", ""]
    if order:
        gain = np.median(median[order]) * model.hours_per_view
        out.append(f"- 再生時間 {hours:.1f} / {GOAL_HOURS:.0f} 時間。いまの見込みでは、ふつうの長編 1 本で {gain:.2f} 時間増える")
    sv = model.views(values.x["short"], "short", beta).mean(0)
    k = np.sort(sv)[::-1]
    day = 3 * k[0] + 7 * float(np.median(sv))
    out.append(
        f"- 登録者 {subs:.0f} / {GOAL_SUBSCRIBERS:.0f} 人。いちばん強い型を 3 本、ふつうの型を 7 本出す日で、"
        f"{day * model.subs_per_view['short']:.1f} 人増える"
    )
    out += ["", "## お嬢様に聞くこと", ""]
    out += [f"- {q}" for q in ask] or ["- なし"]
    results = [s.day + timedelta(days=2) for s in chosen]
    if results:
        out += ["", f"次の計算: 毎朝。長編の結果が次に入るのは {min(results)}。"]
    return "\n".join(out) + "\n"
