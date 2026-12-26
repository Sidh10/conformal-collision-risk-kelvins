"""Label-shift weights and prediction sets for the selection correction (E11-LS).

Serves the 2026-12-26 E11-LS amendment (DECISIONS.md), sections S1-S5. The organisers
selected the official test set on the final risk (Uriot et al., arXiv:2008.03069v2,
section 4.2), so the likelihood ratio between test and training is a function of the
LABEL CLASS (y >= threshold or not), not of a pre-cutoff covariate.

Method: Podkopaev & Ramdas (2021), "Distribution-free uncertainty quantification for
classification under label shift", UAI, eq. (9) and Theorem 2, which adapts the weighted
exchangeability of Tibshirani et al. (2019). For a candidate label y in class k, the
candidate's own weight w_k is the test-point mass:

    keep y  iff  V(x, y) <= Q_k,
    Q_k = Q_{1-alpha}( (sum_i w(Y_i) delta_{V_i} + w_k delta_{+inf}) / (sum_i w(Y_i) + w_k) ).

Each Q_k comes from ``split.conformal_quantile``, so the finite-sample correction still
lives in one place. The guarantee is marginal and conditional on the amendment's
assumptions D1-D3; the word "exact" is not used for this benchmark (section D).

The kept set can have a gap at the threshold. The reported interval is the smallest
interval containing it (S4), which can only add coverage. The true test label is never an
input: only calibration labels and the two class weights are.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .split import Interval, StructuredTestWeight, conformal_quantile
from .weights import WeightVector

METHOD = "label_shift"


@dataclass(frozen=True)
class ClassRatios:
    """Test-over-training class ratios, with the counts they were computed from."""

    high: float
    low: float
    n_test: int
    n_test_high: int
    n_pool: int
    n_pool_high: int


def class_ratios(*, n_test: int, n_test_high: int, n_pool: int, n_pool_high: int) -> ClassRatios:
    """S2: class share in the test set over class share in the ELIGIBLE training pool."""
    for name, k, n in (("test", n_test_high, n_test), ("pool", n_pool_high, n_pool)):
        if not 0 < k < n:
            raise ValueError(f"{name}: need 0 < high < total, got {k} of {n}")
    p, q = n_test_high / n_test, n_pool_high / n_pool
    return ClassRatios(high=p / q, low=(1.0 - p) / (1.0 - q), n_test=int(n_test),
                       n_test_high=int(n_test_high), n_pool=int(n_pool), n_pool_high=int(n_pool_high))


def class_weights(eligible: np.ndarray, is_high: np.ndarray, ratios: ClassRatios) -> np.ndarray:
    """S1-S2: the class ratio on eligible events, 0 on the rest."""
    eligible = np.asarray(eligible, dtype=bool)
    is_high = np.asarray(is_high, dtype=bool)
    if eligible.shape != is_high.shape:
        raise ValueError("eligible and is_high must have the same shape")
    return np.where(eligible, np.where(is_high, ratios.high, ratios.low), 0.0)


@dataclass(frozen=True)
class ClassTestWeights(StructuredTestWeight):
    """The candidate label's own weight as the test weight (S3), and the interval hull (S4, S5)."""

    high: float
    low: float
    threshold: float        # y >= threshold is the high class (config ``high_risk_threshold``)

    def __post_init__(self) -> None:
        if not (self.high >= self.low > 0.0):
            raise ValueError(f"need high >= low > 0, got {self.high}, {self.low}")

    def quantiles(self, scores, alpha, weights) -> tuple[float, float]:
        """(Q_high, Q_low). The larger test mass gives the larger quantile, so Q_high >= Q_low."""
        q_high = conformal_quantile(scores, alpha, weights=weights, test_weight=self.high)
        q_low = conformal_quantile(scores, alpha, weights=weights, test_weight=self.low)
        if q_high < q_low:
            raise ArithmeticError(f"Q_high {q_high} < Q_low {q_low}")
        return q_high, q_low

    def _upper_edge(self, ref: np.ndarray, q_high: float, q_low: float) -> np.ndarray:
        hi = ref + q_high
        return np.where(hi >= self.threshold, hi, ref + q_low)

    def upper(self, ref, scores, alpha, weights) -> Interval:
        """S5: ref + Q_high where that reaches the threshold, else ref + Q_low."""
        ref = np.asarray(ref, dtype=float)
        hi = self._upper_edge(ref, *self.quantiles(scores, alpha, weights))
        return Interval(lo=np.full_like(ref, -np.inf), hi=hi)

    def band(self, ref_lo, ref_hi, scores, alpha, weights) -> Interval:
        """S4: hull of [ref_lo - Q_k, ref_hi + Q_k] restricted to each class k.

        An empty set (possible for CQR when Q is negative) is returned with ``lo`` one
        float above ``hi``: it covers nothing and its width is zero to rounding.
        """
        ref_lo, ref_hi = np.asarray(ref_lo, dtype=float), np.asarray(ref_hi, dtype=float)
        q_high, q_low = self.quantiles(scores, alpha, weights)
        thr = self.threshold
        low_lo, low_hi = ref_lo - q_low, ref_hi + q_low
        high_lo, high_hi = np.maximum(ref_lo - q_high, thr), ref_hi + q_high
        low_kept = (low_lo <= low_hi) & (low_lo < thr)
        high_kept = high_lo <= high_hi
        hi = self._upper_edge(ref_hi, q_high, q_low)
        lo = np.where(low_kept, low_lo, np.where(high_kept, high_lo, np.nextafter(hi, np.inf)))
        return Interval(lo=lo, hi=hi)

    def describe(self, scores, alpha, weights) -> dict:
        q_high, q_low = self.quantiles(scores, alpha, weights)
        return {"quantile_high": q_high, "quantile_low": q_low,
                "test_weight_high": float(self.high), "test_weight_low": float(self.low)}


@dataclass(frozen=True)
class EventTestWeights(StructuredTestWeight):
    """Each test event's own covariate weight w(x) (Tibshirani et al. 2019, eq. 2-3).

    Used only to size error 4 of the amendment's section A: the original covariate-shift
    weights with per-event test weights in place of one averaged weight.
    """

    w: np.ndarray

    def _q(self, n: int, scores, alpha, weights) -> np.ndarray:
        w = np.asarray(self.w, dtype=float)
        if w.shape != (n,):
            raise ValueError(f"one test weight per scored event required: {w.shape} for {n} events")
        vals, inv = np.unique(w, return_inverse=True)
        return np.array([conformal_quantile(scores, alpha, weights=weights, test_weight=v) for v in vals])[inv]

    def upper(self, ref, scores, alpha, weights) -> Interval:
        ref = np.asarray(ref, dtype=float)
        return Interval(lo=np.full_like(ref, -np.inf), hi=ref + self._q(ref.size, scores, alpha, weights))

    def band(self, ref_lo, ref_hi, scores, alpha, weights) -> Interval:
        ref_lo, ref_hi = np.asarray(ref_lo, dtype=float), np.asarray(ref_hi, dtype=float)
        q = self._q(ref_lo.size, scores, alpha, weights)
        return Interval(lo=ref_lo - q, hi=ref_hi + q)

    def describe(self, scores, alpha, weights) -> dict:
        vals = np.unique(np.asarray(self.w, dtype=float))
        qs = [conformal_quantile(scores, alpha, weights=weights, test_weight=v) for v in vals]
        return {"quantile_high": max(qs), "quantile_low": min(qs),
                "test_weight_high": float(vals.max()), "test_weight_low": float(vals.min())}


def label_shift_weights(eligible, is_high, ratios: ClassRatios, *, threshold: float) -> WeightVector:
    """Calibration weights plus the candidate-label test weights, as one ``WeightVector``."""
    w = class_weights(eligible, is_high, ratios)
    return WeightVector(w=w, method=METHOD, supported=w > 0,
                        test_weight=ClassTestWeights(high=ratios.high, low=ratios.low, threshold=float(threshold)))
