"""Two-class prediction sets with any pair of thresholds (E11-LS2 amendment, DECISIONS.md 2026-12-26).

For a candidate value y in class k (high: y >= threshold) the set keeps y iff V(x, y) <= Q_k.
Three ways to get (Q_high, Q_low) live here:

  * ``share_thresholds``  E11-LS: one weight per class, w_k = test share / pool share (T1);
  * ``count_thresholds``  the same for a random split with fixed counts (T2);
  * ``class_thresholds``  each class calibrated on its own events (T3), which needs no class share.

``ClassTestWeights`` (E11-LS) relies on Q_high >= Q_low. That need not hold here, so
``two_class_interval`` handles either order. It returns the smallest interval holding the kept
set, which can only add coverage. Every threshold comes from ``split.conformal_quantile``.
"""

from __future__ import annotations

import numpy as np

from .split import Interval, conformal_quantile


def two_class_interval(ref_lo, ref_hi, q_high: float, q_low: float, threshold: float, *, sided: str) -> Interval:
    """Hull of {y >= t : V <= q_high} and {y < t : V <= q_low}, V = max(ref_lo - y, y - ref_hi) or y - ref_hi."""
    ref_lo, ref_hi = np.asarray(ref_lo, float), np.asarray(ref_hi, float)
    if sided not in ("two", "upper"):
        raise ValueError(f"sided must be 'two' or 'upper', got {sided!r}")
    if sided == "upper":
        low_lo = high_raw = np.full_like(ref_hi, -np.inf)
    else:
        low_lo, high_raw = ref_lo - q_low, ref_lo - q_high
    low_hi, high_hi = ref_hi + q_low, ref_hi + q_high
    high_lo = np.maximum(high_raw, threshold)
    low_kept = (low_lo <= low_hi) & (low_lo < threshold)
    high_kept = high_lo <= high_hi
    below = np.nextafter(threshold, -np.inf)
    hi = np.where(high_kept, high_hi, np.minimum(low_hi, below))
    lo = np.where(low_kept, low_lo, np.where(high_kept, high_lo, np.nextafter(hi, np.inf)))
    return Interval(lo=lo, hi=hi)


def share_thresholds(scores, is_high, alpha: float, w_high: float, w_low: float) -> tuple[float, float]:
    w = np.where(np.asarray(is_high, bool), w_high, w_low)
    return (conformal_quantile(scores, alpha, weights=w, test_weight=w_high),
            conformal_quantile(scores, alpha, weights=w, test_weight=w_low))


def count_weights(n_high: int, n_low: int, cal_high: int, cal_low: int, test_share: float) -> dict:
    """T2 weights {candidate class: (w_high, w_low)}: test share over (N_k - k_k + 1).

    N_k counts the eligible events the calibration set was drawn from, and k_k the class in
    calibration plus the candidate.
    """
    if not 0.0 < test_share < 1.0:
        raise ValueError(f"test_share must be in (0, 1), got {test_share}")
    out = {}
    for cand, (kh, kl) in {"high": (cal_high + 1, cal_low), "low": (cal_high, cal_low + 1)}.items():
        dh, dl = n_high - kh + 1, n_low - kl + 1
        if dh <= 0 or dl <= 0:
            raise ValueError("calibration uses every event of a class; the count-based weight is undefined")
        out[cand] = (test_share / dh, (1.0 - test_share) / dl)
    return out


def count_thresholds(scores, is_high, alpha: float, *, n_high: int, n_low: int, test_share: float) -> tuple[float, float]:
    is_high = np.asarray(is_high, bool)
    w = count_weights(n_high, n_low, int(is_high.sum()), int((~is_high).sum()), test_share)
    return tuple(conformal_quantile(scores, alpha, weights=np.where(is_high, *w[c]), test_weight=w[c][i])
                 for i, c in enumerate(("high", "low")))


def class_thresholds(scores, is_high, alpha: float) -> tuple[float, float]:
    """T3. A class too small for the level gives +inf, so that part of the set is the whole class."""
    scores, is_high = np.asarray(scores, float), np.asarray(is_high, bool)
    return conformal_quantile(scores[is_high], alpha), conformal_quantile(scores[~is_high], alpha)
