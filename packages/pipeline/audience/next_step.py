"""Bayesian optimal experimental design for BADM: what an action earns, and what it teaches.

The value of an action is written in one unit, progress toward the channel's goal:

    value(a) = E[reward(a)] + (gain in the best later choices once a's result is known)

The second term is the expected value of information. It needs no hand-set weight between
exploring and exploiting, because an experiment is worth exactly what it improves in the slots
that are still open. Expected information gain in bits (Design) is kept for ranking experiments
whose reward is not the point.

Pure functions over arrays. decide.py and scripts/shorts_boed.py read the files.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy.special import ndtr, ndtri

EDGES = np.log10([2000, 5000, 10000])  # Shorts: N, HN, R, SR
LONG_EDGES = np.log10([10, 100, 1000, 10000])


@dataclass(frozen=True)
class Fit:
    beta: np.ndarray  # (draws, columns)
    sigma: np.ndarray  # (draws, noise groups)


@dataclass(frozen=True)
class Prior:
    center: np.ndarray  # mean of every column
    fixed_sd: np.ndarray  # sd of the columns whose scale is not learned (NaN where it is)
    group: np.ndarray  # which learned scale a column uses (-1 for the fixed ones)


def two_format_matrix(tags: np.ndarray, is_long: np.ndarray, late: np.ndarray | None = None) -> np.ndarray:
    """Columns: Shorts level, long level, change for `late` long videos, shared tag effects, and how far
    long videos depart from them. Without `late`, every long video counts as late."""
    lng = np.asarray(is_long, float)[:, None]
    after = lng if late is None else lng * np.asarray(late, float)[:, None]
    return np.hstack([1 - lng, lng, after, tags, tags * lng])


def two_format_prior(tags: int) -> Prior:
    return Prior(
        center=np.r_[3.0, 1.5, 0.0, np.zeros(2 * tags)],
        fixed_sd=np.r_[0.5, 0.7, 0.7, np.full(2 * tags, np.nan)],
        group=np.r_[-1, -1, -1, np.zeros(tags), np.ones(tags)].astype(int),
    )


def one_format_prior(tags: int) -> Prior:
    return Prior(np.r_[3.0, np.zeros(tags)], np.r_[0.5, np.full(tags, np.nan)], np.r_[-1, np.zeros(tags)].astype(int))


def fit_groups(x, y, prior: Prior, noise, low, draws=6000, burn=1000, seed=1, trust=None) -> Fit:
    """Gibbs sampler for y = x beta + noise. Values below `low` only say that they were below it.

    trust: how much each row counts (1 by default). A row with 0.5 has twice the noise variance.
    """
    rng = np.random.default_rng(seed)
    n, k = x.shape
    low = np.broadcast_to(np.asarray(low, float), (n,))
    noise = np.asarray(noise, int)
    censored = y < low
    root = np.sqrt(np.ones(n) if trust is None else np.asarray(trust, float))
    z = y.astype(float).copy()
    sigma, tau = np.full(noise.max() + 1, 0.4), np.full(max(prior.group.max(), 0) + 1, 0.35)
    betas, sigmas = [], []
    for step in range(draws + burn):
        sd = np.where(prior.group < 0, prior.fixed_sd, tau[prior.group])
        weight = (root / sigma[noise]) ** 2
        half = np.linalg.inv(np.linalg.cholesky(np.diag(1 / sd**2) + (x.T * weight) @ x))  # half.T @ half = covariance
        beta = half.T @ (half @ (prior.center / sd**2 + x.T @ (z * weight)) + rng.standard_normal(k))
        mean, s = x @ beta, sigma[noise] / root
        top = ndtr((low - mean) / s)[censored]
        z[censored] = mean[censored] + s[censored] * ndtri(np.clip(rng.random(censored.sum()) * top, 1e-12, 1))
        for g in range(len(sigma)):
            r = ((z - mean) * root)[noise == g]
            sigma[g] = math.sqrt((3 * 0.4**2 + (r**2).sum()) / rng.chisquare(3 + len(r)))
        for g in range(len(tau)):
            b = beta[prior.group == g]
            tau[g] = math.sqrt((4 * 0.35**2 + (b**2).sum()) / rng.chisquare(4 + len(b)))
        if step >= burn:
            betas.append(beta)
            sigmas.append(sigma.copy())
    return Fit(np.array(betas), np.array(sigmas))


def effective_draws(chain: np.ndarray) -> float:
    """How many independent draws a chain is worth for its mean (Geyer's initial positive sequence)."""
    x = np.asarray(chain, float) - np.mean(chain)
    n = len(x)
    f = np.fft.rfft(x, 2 * n)
    cov = np.fft.irfft(f * f.conj(), 2 * n)[:n]
    if cov[0] <= 0:
        return float(n)  # a constant has no error
    pairs = (cov[0 : n - n % 2 : 2] + cov[1::2]) / cov[0]
    end = int(np.argmax(pairs <= 0)) if (pairs <= 0).any() else len(pairs)
    return float(min(n / max(2 * pairs[:end].sum() - 1, 1e-9), n))


def rank_probability(mean: np.ndarray, sigma: np.ndarray, edges=EDGES) -> np.ndarray:
    """(draws, actions, ranks): how likely each rank is, given each draw's mean and noise."""
    c = ndtr((np.asarray(edges)[None, None] - mean[..., None]) / sigma[..., None])
    c = np.concatenate([np.zeros((*mean.shape, 1)), c, np.ones((*mean.shape, 1))], 2)
    return np.clip(np.diff(c, axis=2), 1e-12, 1)


def expected_views(mean: np.ndarray, sigma: np.ndarray, cap: float) -> np.ndarray:
    """E[min(10**z, cap)] for z ~ N(mean, sigma): one unbounded draw must not decide the plan."""
    m, s = mean * math.log(10), sigma * math.log(10)
    d = (math.log(cap) - m) / s
    return np.exp(m + s**2 / 2) * ndtr(d - s) + cap * ndtr(-d)


def entropy(p):
    return -(p * np.log2(p)).sum(-1)


def at_least_one(p, items) -> float:
    """How likely one of the items or more reaches the top rank, with the shared uncertainty kept."""
    return float(1 - np.prod(1 - p[:, items, -1], axis=1).mean())


class Design:
    """Bits the next experiment gives about the model, after the ones already added.

    The results of the added ones are not known yet, so `worlds` sets of results are drawn and the
    mutual information is averaged over them.
    """

    def __init__(self, p, worlds=300, seed=2):
        self.p, self.h = p, entropy(p)
        rng = np.random.default_rng(seed)
        self.rng, self.truth = rng, rng.integers(len(p), size=worlds)
        self.logw = np.zeros((worlds, len(p)))
        self.bits = 0.0

    def weights(self):
        w = np.exp(self.logw - self.logw.max(1, keepdims=True))
        return w / w.sum(1, keepdims=True)

    def gains(self):
        w = self.weights()
        mix = np.einsum("wm,mir->wir", w, self.p, optimize=True)
        return (entropy(np.clip(mix, 1e-12, 1)) - w @ self.h).mean(0)

    def add(self, i, gain=None):
        self.bits += self.gains()[i] if gain is None else gain
        u = self.rng.random(len(self.truth))
        y = (np.cumsum(self.p[self.truth, i], 1) < u[:, None]).sum(1).clip(0, self.p.shape[2] - 1)
        self.logw += np.log(self.p[:, i, :][:, y]).T


def after_pending(beta: np.ndarray, x: np.ndarray, noise_sd: np.ndarray, worlds=16, seed=2):
    """Yield the draws of beta as they may look once results on their way (rows of x) are in.

    A normal approximation. Reweighting the draws instead would leave only a few of them after
    dozens of results. Each world has its own mean and all worlds share the smaller covariance.
    """
    if not len(x):
        for _ in range(worlds):
            yield beta
        return
    rng = np.random.default_rng(seed)
    m, cov = beta.mean(0), np.cov(beta.T) + 1e-9 * np.eye(beta.shape[1])
    left = np.linalg.inv(np.linalg.inv(cov) + (x.T / noise_sd**2) @ x)
    shrink = np.linalg.cholesky(left) @ np.linalg.inv(np.linalg.cholesky(cov))
    value, vector = np.linalg.eigh(cov - left)
    move = vector * np.sqrt(np.clip(value, 0, None))
    for _ in range(worlds):
        yield m + move @ rng.standard_normal(len(m)) + (beta - m) @ shrink.T


Future = Callable[[np.ndarray], np.ndarray]


def information_value(reward: np.ndarray, p: np.ndarray, future: Future) -> np.ndarray:
    """How much the best later plan improves, on average, once each action's result is known.

    reward: (draws, arms) reward of every arm the later plan can use, in each draw.
    p: (draws, actions, ranks) how likely each result of each action is, in each draw.
    future: maps the arms' expected rewards (..., arms) to the value of the best later plan.
    """
    n, actions, ranks = p.shape
    joint = p.reshape(n, actions * ranks) / n
    seen = joint.sum(0)
    later = future((joint.T @ reward) / seen[:, None])
    return np.maximum((seen * later).reshape(actions, ranks).sum(1) - future(reward.mean(0)), 0.0)


def top_slots(m: np.ndarray, slots: int) -> np.ndarray:
    """A stock of one-off ideas: every slot takes the best one left."""
    return np.sort(m, axis=-1)[..., ::-1][..., :slots].sum(-1)


def daily_mix(m: np.ndarray, per_day: int, limit: int, days: float) -> np.ndarray:
    """Themes that can be made again: each day takes the best ones, at most `limit` of a kind."""
    best = np.sort(m, axis=-1)[..., ::-1]
    use = np.clip(per_day - limit * np.arange(m.shape[-1]), 0, limit)
    return days * (best * use).sum(-1)
