"""Conjugate distributions and weak priors used by BADM."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class Beta:
    a: float
    b: float

    def update(self, successes: float, trials: float) -> "Beta":
        if successes < 0 or trials < successes:
            raise ValueError(f"successes {successes} must be within 0..trials {trials}")
        return Beta(self.a + successes, self.b + trials - successes)

    @property
    def mean(self) -> float:
        return self.a / (self.a + self.b)

    def interval(self, mass: float = 0.9) -> tuple[float, float]:
        tail = (1 - mass) / 2
        return float(stats.beta.ppf(tail, self.a, self.b)), float(stats.beta.ppf(1 - tail, self.a, self.b))

    def sample(self, rng: np.random.Generator) -> float:
        return float(rng.beta(self.a, self.b))


@dataclass(frozen=True)
class Gamma:
    """Gamma with shape a and rate b, the conjugate prior of a Poisson rate per unit exposure."""

    a: float
    b: float

    def update(self, count: float, exposure: float) -> "Gamma":
        if count < 0 or exposure < 0:
            raise ValueError(f"count {count} and exposure {exposure} must not be negative")
        return Gamma(self.a + count, self.b + exposure)

    @property
    def mean(self) -> float:
        return self.a / self.b

    def interval(self, mass: float = 0.9) -> tuple[float, float]:
        tail = (1 - mass) / 2
        return (float(stats.gamma.ppf(tail, self.a, scale=1 / self.b)),
                float(stats.gamma.ppf(1 - tail, self.a, scale=1 / self.b)))

    def sample(self, rng: np.random.Generator) -> float:
        return float(rng.gamma(self.a, 1 / self.b))


# Weak priors: each is worth a handful of observations, centred on what the
# reference channels and the first week suggested.
PRIORS: dict[str, Beta | Gamma] = {
    "click": Beta(1, 49),        # long-form click per impression, about 2%
    "stay": Beta(1, 1),          # Shorts viewers who did not swipe away
    "like": Gamma(1, 200),       # likes per engaged viewer, about 0.5%
    "comment": Gamma(1, 1000),   # comments per engaged viewer
    "sub": Gamma(1, 1000),       # subscriptions per view
    "inflow": Gamma(1, 1000),    # long-form views from the Shorts feed per Shorts view
}
