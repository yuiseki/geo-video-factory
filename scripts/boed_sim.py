"""ショートの並べ方を、合成した視聴者の上で何度も試し、壊れ方を探す試験台。

使い方: python3 scripts/boed_sim.py [--runs 40] [--jobs 8] [--scenarios 基準,疲れ] [--policies 今の方法,トンプソン]
結果は tmp/.cache/boed-sim/ に置く。見方は projects/_release/_shorts/boed-sim.md。

1 回の試行 = 1 つの世界で 30 日。毎晩、見えている値だけで信念を更新し、翌日の 10 本を在庫から選ぶ。
同じ番号の世界は、どの方法にも同じ在庫、同じ運を渡す。方法の差だけを比べるため。
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import dataclass  # noqa: E402

import numpy as np  # noqa: E402
import shorts_boed as b  # noqa: E402
from audience import next_step as core  # noqa: E402
from scipy.special import ndtr, ndtri  # noqa: E402

OUT = b.r.ROOT / "tmp/.cache/boed-sim"
DAYS, PER_DAY, NEW_PER_DAY, PAST_PER_DAY = 30, 10, 10, 10
LOW, CAP = core.EDGES[0], 50_000
RULES = dict(per_day=PER_DAY, sr_floor=0.85, rare=dict(tags=["道すじ", "新幹線"], per_day=4), skip=[], before=[], needs=[], window={})

# 2026-12-31 に公開ページの 83 本で測った、48 時間の値までの足りない分 (log10、中央値)。強い回ほど後から伸びる。
AGES = [20, 24, 28, 32, 37, 48]
SHORT_OF = {"SR": [0.24, 0.18, 0.16, 0.08, 0.04, 0], "中": [0.09, 0.04, 0.03, 0.02, 0.01, 0], "N": [0.04, 0.04, 0.02, 0.01, 0.0, 0]}


def deficit(age, z):
    return float(np.interp(age, AGES, SHORT_OF["SR" if z >= 4 else "中" if z >= LOW else "N"]))


@dataclass(frozen=True)
class Scenario:
    drift: float = 0.0  # 要素の力が 1 日に動く幅
    flip: int | None = None  # この日に、いちばん強い要素と、いちばん弱い要素の力が入れ替わる
    level: float = 0.0  # 10 日目から、全体が下がる幅
    fatigue: float = 0.0  # 直前 3 日に出した似た回 1 本ごとに下がる幅
    eat: float = 0.0  # 同じ日に、先に出した似た回 1 本ごとに下がる幅
    viral: float = 0.0  # 要素と関係なく 10 倍に伸びる割合
    pair: bool = False  # 「道すじ」と「新幹線」が、そろった時だけ効く
    stopped: float = 0.03  # 配信が止まる割合
    every: int = 1  # 何日に 1 回、信念を更新するか
    real: bool = False  # 本物の公開結果から始め、本当の力も、いまの信念から引く


SCENARIOS = {
    "基準": Scenario(),
    "ゆっくり変わる": Scenario(drift=0.05),
    "急に入れ替わる": Scenario(flip=10),
    "全体が下がる": Scenario(level=0.4),
    "疲れ": Scenario(fatigue=0.04),
    "食い合い": Scenario(eat=0.12),
    "まぐれの大当たり": Scenario(viral=0.03),
    "組み合わせだけ効く": Scenario(pair=True),
    "配信が止まる": Scenario(stopped=0.25),
    "更新が3日に1回": Scenario(every=3),
    "更新が7日に1回": Scenario(every=7),
    "全部のせ": Scenario(0.03, 10, 0.2, 0.02, 0.06, 0.02, False, 0.1, 3),
    "いまのチャンネル": Scenario(real=True),
}


def kinds():
    t = b.tags()
    names = sorted({x for v in t.values() for x in v})
    return names, [v for k, v in t.items() if "/" not in k], {k: v for k, v in t.items() if "/" in k}


NAMES, PAST, STOCK = kinds()
REAL = OUT / "real.npz"


def save_real():
    """いまの信念の標本と、公開済みの回の値。Studio の値は使わない。"""
    t, names, ids, seen = b.data()
    beta, sigma = b.fit(b.matrix([t[i] for i in ids], names), np.array([seen[i][1] for i in ids]))
    past = np.array([seen[i][1] if i in seen else np.nan for i in t if "/" not in i])
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(REAL, beta=beta[::10], sigma=sigma[::10], past=past)


class World:
    """1 つの世界。過去の回、在庫、要素の本当の力、回ごとの運を持つ。"""

    def __init__(self, sc, seed, days=DAYS):
        rng = np.random.default_rng([seed, 7])
        self.sc, self.past, k = sc, len(PAST), len(NAMES)
        keys = list(STOCK)
        more = rng.integers(len(keys), size=NEW_PER_DAY * days)  # 毎日 10 本を作り足す。要素は今の在庫と同じ割合
        self.name = [f"past{i}" for i in range(self.past)] + [f"{s.split('/')[0]}/s{i}" for i, s in enumerate(keys)]
        self.name += [f"{keys[j].split('/')[0]}/n{i}" for i, j in enumerate(more)]
        self.tags = PAST + [STOCK[s] for s in keys] + [STOCK[keys[j]] for j in more]
        self.since = np.r_[np.full(self.past, -99), np.zeros(len(keys)), np.repeat(np.arange(days), NEW_PER_DAY)].astype(int)
        self.x = b.matrix(self.tags, NAMES)
        n = len(self.x)
        self.hit = np.array([{"道すじ", "新幹線"} <= set(t) for t in self.tags])
        shared = self.x[:, 1:] @ self.x[:, 1:].T
        size = self.x[:, 1:].sum(1)
        self.like = shared / np.maximum(size[:, None] + size[None] - shared, 1) >= 0.5  # 要素の半分以上が同じ
        # 広さは、公開済みの回のランクの割合 (SR 約 7%) に合わせた
        beta0 = np.r_[rng.normal(3.0, 0.15), rng.normal(0, 0.3, k)]
        self.sigma = rng.uniform(0.4, 0.6)
        if sc.real:
            real = np.load(REAL)
            j = rng.integers(len(real["beta"]))
            beta0, self.sigma = real["beta"][j], float(real["sigma"][j])
        steps = rng.normal(0, 1, (days, k + 1)) * np.r_[0, np.ones(k)]
        self.beta = beta0 + sc.drift * np.cumsum(steps, 0) - sc.drift * steps[0]
        if sc.flip is not None:
            common = np.flatnonzero(self.x[self.past :, 1:].mean(0) > 0.04) + 1  # 在庫にほとんど無い要素では、変化が見えない
            hi, lo = common[beta0[common].argmax()], common[beta0[common].argmin()]
            self.beta[sc.flip :, [hi, lo]] = self.beta[sc.flip :, [lo, hi]]
        self.beta[10:, 0] -= sc.level
        self.pair = abs(rng.normal(0.9, 0.2)) if sc.pair else 0.0
        if sc.pair:
            for tag in ("道すじ", "新幹線"):
                self.beta[:, NAMES.index(tag) + 1] = 0
        self.noise = rng.normal(0, self.sigma, n) + 1.0 * (rng.random(n) < sc.viral)
        self.stop = rng.random(n) < sc.stopped
        self.slow = rng.gamma(4, 1 / 4, n)  # 後から伸びる度合い
        self.final = np.full(n, np.nan)
        self.final[: self.past] = self.mean(0)[: self.past] + self.noise[: self.past]
        if sc.real:
            self.final[: self.past] = real["past"]
        self.days = {}

    def mean(self, d):
        return self.x @ self.beta[d] + self.pair * self.hit

    def stock(self, d):
        used = {i for v in self.days.values() for i in v}
        return [i for i in range(self.past, len(self.x)) if self.since[i] <= d and i not in used]

    def publish(self, d, items):
        items = list(items)
        recent = [i for e in range(max(d - 3, 0), d) for i in self.days.get(e, [])]
        z = self.mean(d)
        for j, i in enumerate(items):
            self.final[i] = z[i] + self.noise[i] - self.sc.fatigue * self.like[i, recent].sum() - self.sc.eat * self.like[i, items[:j]].sum()
        self.days[d] = np.array(items)

    def seen(self, night, d):
        """night の 20 時に見える、d に出した回の値。10 時から 1 時間に 1 本ずつ出す。"""
        items = self.days[d]
        out = np.full(len(items), np.nan)
        for j, i in enumerate(items):
            age = 24 * (night - d) + 10 - j
            if age >= b.EARLY and not self.stop[i]:
                out[j] = self.final[i] - self.slow[i] * deficit(age, self.final[i])
        return out

    def views(self, items):
        return np.where(self.stop[items], 0, np.minimum(10 ** self.final[items], CAP))


class Learner:
    """core.fit_groups と同じモデルを、いくつもの世界でまとめて解く。w は 1 回ごとの重み (0 なら使わない)。"""

    def __init__(self, worlds, k, seed):
        self.rng, self.k = np.random.default_rng([seed, 11]), k
        self.sigma, self.tau = np.full(worlds, 0.4), np.full(worlds, 0.35)
        self.beta = np.tile(np.r_[3.0, np.zeros(k)], (worlds, 1))

    def fit(self, x, y, w, steps=400, burn=60, thin=2):
        rng, k, c = self.rng, self.k + 1, np.r_[3.0, np.zeros(self.k)]
        y = np.where(w > 0, y, 9.0)
        xw = x * w[..., None]
        xtx, xwt = xw.transpose(0, 2, 1) @ x, xw.transpose(0, 2, 1)
        cut = np.nonzero(y < LOW)
        root, count = np.sqrt(np.where(w > 0, w, 1)), (w > 0).sum(1)
        z, beta = y.astype(float).copy(), self.beta
        # 打ち切りの値は、前の晩の信念の平均から始める
        z[cut] = np.minimum((x @ beta[..., None])[..., 0][cut], LOW - 0.1)
        bs, ss = [], []
        eye = np.arange(k)
        for step in range(steps + burn):
            inv = np.concatenate([np.full((len(y), 1), 1 / 0.25), np.repeat(1 / self.tau[:, None] ** 2, self.k, 1)], 1)
            a = xtx / self.sigma[:, None, None] ** 2
            a[:, eye, eye] += inv
            half = np.linalg.inv(np.linalg.cholesky(a))
            rhs = (xwt @ z[..., None])[..., 0] / self.sigma[:, None] ** 2 + inv * c
            beta = (half.transpose(0, 2, 1) @ (half @ rhs[..., None] + rng.standard_normal((len(y), k, 1))))[..., 0]
            mean = (x @ beta[..., None])[..., 0]
            m, s = mean[cut], self.sigma[cut[0]] / root[cut]
            z[cut] = m + s * ndtri(np.clip(rng.random(len(m)) * ndtr((LOW - m) / s), 1e-12, 1))
            rss = (w * (z - mean) ** 2).sum(1)
            self.sigma = np.sqrt((3 * 0.4**2 + rss) / rng.chisquare(3 + count))
            self.tau = np.sqrt((4 * 0.35**2 + (beta[:, 1:] ** 2).sum(1)) / rng.chisquare(4 + self.k, len(y)))
            if step >= burn and (step - burn) % thin == 0:
                bs.append(beta)
                ss.append(self.sigma)
        self.beta = beta
        return np.stack(bs, 1), np.stack(ss, 1)


@dataclass(frozen=True)
class Policy:
    choose: str
    early: str = "そのまま"  # 48 時間より前の値: そのまま / 使わない / 補う
    half: float | None = None  # この日数で、古い結果の重みを半分にする
    weight: float = 0.0  # mix だけ: 再生 1 万回を、何ビットの学びと同じに数えるか


POLICIES = {
    "でたらめ": Policy("random"),
    "いちばん良い見込み": Policy("greedy"),
    "UCB": Policy("ucb"),
    "UCB、1本ごとに幅を縮める": Policy("bucb"),
    "トンプソン、10本とも同じ標本": Policy("ts_one"),
    "トンプソン": Policy("ts"),
    "学びだけの実験計画": Policy("eig"),
    "今の方法": Policy("now"),
    "今の方法、途中の値を使わない": Policy("now", "使わない"),
    "今の方法、途中の値を補う": Policy("now", "補う"),
    "今の方法、忘れる": Policy("now", "補う", 14),
    "トンプソン、補う": Policy("ts", "補う"),
    "トンプソン、忘れる": Policy("ts", "補う", 14),
    "トンプソン、7日で忘れる": Policy("ts", "補う", 7),
    "トンプソン、28日で忘れる": Policy("ts", "補う", 28),
    "トンプソン8本と学び2本": Policy("ts_eig", "補う", 14),
    "再生と学びの和、0.3": Policy("mix", "補う", 14, 0.3),
    "再生と学びの和、1": Policy("mix", "補う", 14, 1.0),
    "正解を知っている": Policy("oracle"),
}


def patch(value, age):
    """途中の値に、同じ強さの回がふつう後から伸びる分を足す。強さは、足した後の値で決める。"""
    return max(value + deficit(age, z) for z in (value, value + deficit(age, 4)))


def evidence(world, night, last, pol):
    """最後の更新の晩に見えていた値。返り値は、使う回、値、重み、まだ結果を待っている回。"""
    rows, y, w, waiting = list(range(world.past)), list(world.final[: world.past]), [], []
    w = [1.0 if pol.half is None else 0.5 ** ((last + 1 + (world.past - 1 - i) // PAST_PER_DAY) / pol.half) for i in rows]
    w = [0.0 if np.isnan(v) else a for v, a in zip(y, w)]
    for d, items in world.days.items():
        value = world.seen(last, d) if last >= d else np.full(len(items), np.nan)
        for j, i in enumerate(items):
            age, v = 24 * (last - d) + 10 - j, value[j]
            if np.isnan(v) or (age < 48 and pol.early == "使わない"):
                waiting.append(i)
                continue
            rows.append(i)
            y.append(patch(v, age) if age < 48 and pol.early == "補う" else v)
            w.append(1.0 if pol.half is None else 0.5 ** ((night - d) / pol.half))
    return rows, y, w, waiting


def take(world, order_of, day):
    """決まり (当たりの型は 1 日 4 本、同じ企画は 1 日 1 本) を守って、点の高い順に 10 本。"""
    left, names, picks = set(world.stock(day)), {}, []
    names = {world.name[i]: i for i in left}
    tags = {n: world.tags[i] for n, i in names.items()}
    for slot in range(PER_DAY):
        score = order_of(slot, picks)
        for i in sorted(left, key=lambda i: -score[i]):
            if b.allowed(world.name[i], "d", {"d": [world.name[j] for j in picks]}, (), tags, RULES):
                picks.append(i)
                left.discard(i)
                break
    return picks


def reward(mean, sigma):
    return core.expected_views(mean, sigma, CAP)


def choose(world, day, pol, beta, sigma, waiting, rng):
    n = len(world.x)
    if pol.choose == "random":
        order = rng.random(n)
        return take(world, lambda *_: order, day)
    if pol.choose == "oracle":
        order = reward(world.mean(day), np.array(world.sigma)) * ~world.stop
        return take(world, lambda *_: order, day)
    if pol.choose in ("now", "eig"):
        stock = world.stock(day)
        items = stock + waiting
        names = [world.name[i] for i in stock] + [f"wait{i}" for i in waiting]
        tags = {m: world.tags[i] for m, i in zip(names, items)}
        p = b.ranks(world.x[items], beta, sigma)
        rules = RULES if pol.choose == "now" else RULES | {"sr_floor": 0}
        got = b.roll(p, names, tags, rules, ["d"], {}, names[len(stock) :], seed=int(rng.integers(1 << 31)), worlds=64)
        at = dict(zip(names, items))
        return [at[s] for s in got.days["d"]]
    if pol.choose == "bucb":
        mean, cov = beta.mean(0), np.cov(beta.T)
        noise = (sigma**2).mean()
        for i in waiting:
            v = cov @ world.x[i]
            cov = cov - np.outer(v, v) / (noise + world.x[i] @ v)
        state = [cov, 0]

        def score(slot, picks):
            for i in picks[state[1] :]:
                v = state[0] @ world.x[i]
                state[0] = state[0] - np.outer(v, v) / (noise + world.x[i] @ v)
            state[1] = len(picks)
            return world.x @ mean + 1.28 * np.sqrt(np.einsum("ij,jk,ik->i", world.x, state[0], world.x))

        return take(world, score, day)
    r = reward(beta @ world.x.T, sigma[:, None])  # (標本, 回)
    if pol.choose == "greedy":
        order = r.mean(0)
    elif pol.choose == "ucb":
        order = np.quantile(r, 0.9, axis=0)
    if pol.choose in ("greedy", "ucb"):
        return take(world, lambda *_: order, day)
    if pol.choose in ("mix", "ts_eig"):
        # 学べる量は本番と同じ core.Design。weight が 0 でない限り、確率が足りている日も再生を数える
        items = world.stock(day) + waiting
        at = {i: j for j, i in enumerate(items)}
        design = core.Design(b.ranks(world.x[items], beta, sigma), worlds=64, seed=int(rng.integers(1 << 31)))
        for i in waiting:
            design.add(at[i], 0)
        views, draw, done = r.mean(0) / 10_000, rng.choice(len(r), PER_DAY, replace=False), [0]

        def both(slot, picks):
            for i in picks[done[0] :]:
                design.add(at[i], 0)
            done[0] = len(picks)
            if pol.choose == "ts_eig" and slot < 8:
                return r[draw[slot]]
            out = np.full(n, -np.inf)
            out[items] = design.gains()
            return out + pol.weight * views

        return take(world, both, day)
    pick = rng.choice(len(r), PER_DAY, replace=False)
    return take(world, (lambda slot, _: r[pick[0]]) if pol.choose == "ts_one" else (lambda slot, _: r[pick[slot]]), day)


def lost_bits(world, day, beta, sigma):
    """在庫の題材 (はじめの全部) について、本当のランクの割合と、信念の予想のずれ。0 なら完全に分かっている。"""
    rows = slice(world.past, world.past + len(STOCK))
    truth = core.rank_probability(world.mean(day)[None, rows], np.array([[world.sigma]]))[0]
    guess = b.ranks(world.x[rows], beta, sigma).mean(0)
    return float((truth * np.log2(truth / guess)).sum(1).mean())


def run(scenario, policy, seeds, days=DAYS, steps=400, burn=60):
    sc, pol, seeds = SCENARIOS[scenario], POLICIES[policy], list(seeds)
    worlds = [World(sc, s, max(days, 11)) for s in seeds]
    learner = Learner(len(worlds), len(NAMES), seeds[0])
    rngs = [np.random.default_rng([s, 13]) for s in seeds]
    out = [dict(seed=s, picks=[], hits_per_day=[], promise=[], sr=[], by_day=[], lost=[]) for s in seeds]
    k = len(NAMES) + 1
    for day in range(days):
        night, last = day - 1, (day // sc.every) * sc.every - 1
        ev = [evidence(w, night, last, pol) for w in worlds]
        if day == 0 or day % sc.every == 0:
            n = max(len(e[0]) for e in ev)
            x, y, w = np.zeros((len(ev), n, k)), np.full((len(ev), n), 9.0), np.zeros((len(ev), n))
            for i, (rows, yy, ww, _) in enumerate(ev):
                x[i, : len(rows)], y[i, : len(rows)], w[i, : len(rows)] = worlds[i].x[rows], yy, ww
            beta, sigma = learner.fit(x, y, w, steps, burn)
        for i, world in enumerate(worlds):
            items = choose(world, day, pol, beta[i], sigma[i], ev[i][3], rngs[i])
            p = b.ranks(world.x[items], beta[i], sigma[i])
            o = out[i]
            o["promise"].append(core.at_least_one(p, list(range(len(items)))))
            if day % 5 == 0 or day == days - 1:
                o["lost"].append(lost_bits(world, day, beta[i], sigma[i]))
            world.publish(day, items)
            v = world.views(np.array(items))
            o["picks"].append([int(j) for j in items])
            o["hits_per_day"].append(int(world.hit[items].sum()))
            o["sr"].append(int((v >= 10_000).sum()))
            o["by_day"].append(float(v.sum()))
    for o, world in zip(out, worlds):
        o["views"] = sum(o["by_day"])
        o["same"] = float(np.mean([max(Counter(tuple(world.tags[j]) for j in v).values()) for v in o["picks"]]))
    return out


def summary(rows, best, base, now=None):
    """rows、best (正解を知っている)、base (でたらめ)、now (今の方法) は、同じ世界の並び。"""
    v, top, low = (np.array([r["views"] for r in x]) for x in (rows, best, base))
    share = v / top
    more = share - np.array([r["views"] for r in now]) / top if now else np.zeros(len(v))
    sr = np.array([r["sr"] for r in rows])
    return dict(
        runs=len(rows),
        share=float(share.mean()),
        se=float(share.std(ddof=1) / math.sqrt(len(v))) if len(v) > 1 else 0.0,
        more=float(more.mean()),
        more_se=float(more.std(ddof=1) / math.sqrt(len(v))) if len(v) > 1 else 0.0,
        bad=float(np.quantile(share, 0.1)),
        below_random=float((v < low).mean()),
        sr_days=float((sr > 0).mean()),
        promise=float(np.mean([r["promise"] for r in rows])),
        dry=float(np.mean([longest_dry(s) for s in sr])),
        lost=float(np.mean([r["lost"][-1] for r in rows])),
        lost_early=float(np.mean([r["lost"][min(2, len(r["lost"]) - 1)] for r in rows])),
        same=float(np.mean([r["same"] for r in rows])),
    )


def longest_dry(sr):
    best = now = 0
    for n in sr:
        now = 0 if n else now + 1
        best = max(best, now)
    return best


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--runs", type=int, default=40)
    a.add_argument("--jobs", type=int, default=8)
    a.add_argument("--first", type=int, default=0, help="世界の番号の始まり。直した後の確かめは、別の番号で行う")
    a.add_argument("--scenarios", default=",".join(SCENARIOS))
    a.add_argument("--policies", default=",".join(POLICIES))
    a.add_argument("--name", default="last")
    o = a.parse_args()
    scenarios = o.scenarios.split(",")
    policies = [p for p in o.policies.split(",") if p in POLICIES]
    policies += [p for p in ("でたらめ", "正解を知っている") if p not in policies]
    seeds = [range(i, min(i + 10, o.first + o.runs)) for i in range(o.first, o.first + o.runs, 10)]
    if any(SCENARIOS[s].real for s in scenarios):
        save_real()
    got = {}
    with ProcessPoolExecutor(o.jobs) as pool:
        jobs = {pool.submit(run, s, p, c): (s, p, c[0]) for s in scenarios for p in policies for c in seeds}
        for f in as_completed(jobs):
            got[jobs[f]] = f.result()
    table = {}
    for s in scenarios:
        full = {p: [w for c in seeds for w in got[s, p, c[0]]] for p in policies}
        table[s] = {p: summary(full[p], full["正解を知っている"], full["でたらめ"], full.get("今の方法")) for p in policies}
        print(f"\n{s}\n  正解比 (±標準誤差) 今の方法との差 悪い1割 でたらめ未満 SRの日 約束 続いて0本 残る誤差(10日目→最後) 同じ型 方法")
        for p, t in sorted(table[s].items(), key=lambda x: -x[1]["share"]):
            print(f"  {t['share']:.3f} ±{t['se']:.3f}  {t['more']:+.3f} ±{t['more_se']:.3f}  {t['bad']:.2f}  {t['below_random']:4.0%}  {t['sr_days']:4.0%} {t['promise']:4.0%}  {t['dry']:4.1f}日  {t['lost_early']:.3f}→{t['lost']:.3f}  {t['same']:.1f}  {p}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{o.name}.json").write_text(json.dumps(table, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
