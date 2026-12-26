"""Label-shift conformal core (E11-LS amendment): hand-computed cases, brute force, simulation."""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import pytest

from kelvins_conformal.conformal.cqr import (
    cqr_interval,
    cqr_scores,
    cqr_upper_bound,
    cqr_upper_scores,
)
from kelvins_conformal.conformal.label_shift import (
    ClassTestWeights,
    EventTestWeights,
    class_ratios,
    class_weights,
    label_shift_weights,
)
from kelvins_conformal.conformal.split import conformal_quantile, split_interval
from kelvins_conformal.conformal.weighted import weighted_interval
from kelvins_conformal.conformal.weights import WeightVector
from kelvins_conformal.decision import monotone_transform_check

THR = -6.0


def exact_quantile(scores, weights, test_weight, alpha):
    """The definition, in exact rational arithmetic and independent of the implementation."""
    ws = [Fraction(w) for w in weights]
    total = sum(ws) + Fraction(test_weight)
    acc = Fraction(0)
    for s, w in sorted(zip(scores, ws, strict=True)):
        acc += w / total
        if acc >= 1 - Fraction(alpha):
            return s
    return float("inf")


# --- S2: the ratios, by hand -------------------------------------------------------
def test_class_ratios_match_the_amendment():
    r = class_ratios(n_test=2167, n_test_high=150, n_pool=8293, n_pool_high=66)
    assert r.high == pytest.approx((150 * 8293) / (2167 * 66), rel=1e-14)
    assert (round(r.high, 4), round(r.low, 4), round(r.high / r.low, 3)) == (8.6976, 0.9382, 9.270)


def test_class_ratios_hand_case_and_guards():
    r = class_ratios(n_test=10, n_test_high=5, n_pool=10, n_pool_high=1)
    assert (r.high, r.low) == (pytest.approx(5.0), pytest.approx(5 / 9))
    for bad in ({"n_test_high": 0}, {"n_pool_high": 10}):
        with pytest.raises(ValueError):
            class_ratios(**{"n_test": 10, "n_test_high": 5, "n_pool": 10, "n_pool_high": 1, **bad})


def test_ineligible_events_get_zero():
    r = class_ratios(n_test=10, n_test_high=5, n_pool=10, n_pool_high=1)
    w = class_weights([True, True, False, False], [True, False, True, False], r)
    np.testing.assert_allclose(w, [5.0, 5 / 9, 0.0, 0.0])


# --- S3-S5: hand case. scores 1,2,3,4 with weights 1,1,1,3 and alpha = 0.6 ----------
# low candidate (weight 1, total 7): cumulative 1/7, 2/7, 3/7 >= 0.4 -> Q_low = 3
# high candidate (weight 3, total 9): cumulative 1/9, 2/9, 3/9, 6/9 >= 0.4 -> Q_high = 4
S, W, A = np.array([1.0, 2.0, 3.0, 4.0]), np.array([1.0, 1.0, 1.0, 3.0]), 0.6
TW = ClassTestWeights(high=3.0, low=1.0, threshold=THR)


def test_hand_quantiles():
    assert TW.quantiles(S, A, W) == (4.0, 3.0)


@pytest.mark.parametrize("mu, lo, hi", [
    (-20.0, -23.0, -17.0),     # all of it low class: mu -/+ 3
    (-9.5, -12.5, -5.5),       # low piece [-12.5, -6.5], high piece [-6, -5.5]: a gap, hull reported
    (-5.0, -8.0, -1.0),        # straddles the threshold
    (-2.5, -6.0, 1.5),         # low piece empty; high piece cut at the threshold
    (0.0, -4.0, 4.0),          # all of it high class: mu -/+ 4
])
def test_hand_two_sided_hull(mu, lo, hi):
    iv = split_interval(np.array([mu]), S, A, sided="two", weights=W, test_weight=TW)
    assert (iv.lo[0], iv.hi[0]) == (lo, hi)


@pytest.mark.parametrize("mu, hi", [(-20.0, -17.0), (-10.5, -7.5), (-10.0, -6.0), (0.0, 4.0)])
def test_hand_upper_bound(mu, hi):
    iv = split_interval(np.array([mu]), S, A, sided="upper", weights=W, test_weight=TW)
    assert (iv.lo[0], iv.hi[0]) == (-np.inf, hi)


def test_empty_cqr_set_covers_nothing_and_has_no_width():
    # y sits 5 inside a band of half-width 5, so every score is -5 and both quantiles are -5.
    scores = cqr_scores(np.zeros(20), np.full(20, -5.0), np.full(20, 5.0))
    iv = cqr_interval(np.array([-12.0]), np.array([-10.0]), scores, 0.5, weights=np.ones(20), test_weight=TW)
    assert not iv.covers(np.linspace(-40, 5, 4501)[:, None]).any()
    assert abs(iv.width[0]) < 1e-9


# --- against the definition, candidate label by candidate label ---------------------
def _cases(seed):
    rng = np.random.default_rng(seed)
    n = int(rng.integers(8, 40))
    high = rng.random(n) < 0.3
    r = class_ratios(n_test=10, n_test_high=int(rng.integers(3, 8)), n_pool=10, n_pool_high=2)
    w = class_weights(rng.random(n) < 0.8, high, r)
    w[0] = r.low
    return rng, n, w, ClassTestWeights(high=r.high, low=r.low, threshold=THR), float(rng.choice([0.2, 0.3, 0.5]))


@pytest.mark.parametrize("seed", range(40))
def test_band_is_the_hull_of_the_definition(seed):
    rng, n, w, tw, alpha = _cases(seed)
    scores = np.round(rng.normal(1.0, 3.0, n), 2)          # negative scores occur, as for CQR
    q = {True: exact_quantile(scores, w, tw.high, alpha), False: exact_quantile(scores, w, tw.low, alpha)}
    ref_lo = np.round(rng.uniform(-14, 2, 25), 2)
    ref_hi = ref_lo + np.round(rng.uniform(0, 4, 25), 2)
    iv = cqr_interval(ref_lo, ref_hi, scores, alpha, weights=w, test_weight=tw)
    grid = np.unique(np.r_[np.arange(-40, 25, 0.01).round(2), THR, np.nextafter(THR, -99)])
    for i in range(25):
        v = np.maximum(ref_lo[i] - grid, grid - ref_hi[i])
        kept = grid[v <= np.where(grid >= THR, q[True], q[False]) + 1e-9]
        if kept.size == 0:
            assert iv.lo[i] > iv.hi[i]
            continue
        if np.isfinite(iv.lo[i]):
            assert iv.lo[i] == pytest.approx(kept.min(), abs=1e-6)
        if np.isfinite(iv.hi[i]):
            assert iv.hi[i] == pytest.approx(kept.max(), abs=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_upper_bound_matches_the_definition_and_keeps_the_ranking(seed):
    rng, n, w, tw, alpha = _cases(100 + seed)
    scores = rng.normal(0, 3, n)
    qh, ql = tw.quantiles(scores, alpha, w)
    ref = np.r_[rng.uniform(-30, 5, 300), rng.choice([-9.0, -7.0], 20)]
    if np.isfinite(qh):
        ref = np.r_[ref, THR - qh, np.nextafter(THR - qh, -99), THR - ql]
    hi = cqr_upper_bound(ref, scores, alpha, weights=w, test_weight=tw).hi
    assert not np.any((ref + qh >= THR) & (hi != ref + qh))
    assert not np.any((ref + qh < THR) & (hi != ref + ql))
    if np.isfinite(qh):
        far = np.unique(np.round(ref, 6))
        assert monotone_transform_check(far, cqr_upper_bound(far, scores, alpha, weights=w, test_weight=tw).hi)[
            "strictly_increasing"]


# --- reductions to what already existed ----------------------------------------------
def test_equal_class_weights_reduce_to_split_conformal():
    rng = np.random.default_rng(1)
    s, mu = np.abs(rng.normal(0, 3, 200)), rng.uniform(-30, 0, 50)
    tw = ClassTestWeights(high=1.0, low=1.0, threshold=THR)
    for sided in ("two", "upper"):
        a = split_interval(mu, s, 0.1, sided=sided)
        b = split_interval(mu, s, 0.1, sided=sided, weights=np.ones(200), test_weight=tw)
        np.testing.assert_array_equal(a.hi, b.hi)
        np.testing.assert_array_equal(a.lo, b.lo)


def test_event_weights_match_one_quantile_per_event():
    rng = np.random.default_rng(2)
    s, w, mu = np.abs(rng.normal(0, 3, 60)), rng.choice([0.9, 2.6], 60), rng.uniform(-30, 0, 9)
    tw = rng.choice([0.9, 2.6, 30.0], 9)
    iv = split_interval(mu, s, 0.1, sided="two", weights=w, test_weight=EventTestWeights(tw))
    want = [conformal_quantile(s, 0.1, weights=w, test_weight=t) for t in tw]
    np.testing.assert_allclose(iv.hi, mu + want)
    np.testing.assert_allclose(iv.lo, mu - np.array(want))
    with pytest.raises(ValueError):
        split_interval(mu[:3], s, 0.1, sided="two", weights=w, test_weight=EventTestWeights(tw))


def test_weighted_interval_delegates_and_reports_both_quantiles():
    wv = WeightVector(w=W, method="label_shift", test_weight=TW)
    res = weighted_interval(np.array([-9.5]), S, wv, A, sided="two")
    assert (res.interval.lo[0], res.interval.hi[0]) == (-12.5, -5.5)
    assert (res.diagnostics["quantile_high"], res.diagnostics["quantile_low"]) == (4.0, 3.0)
    assert not res.diagnostics["clipped"]


# --- coverage under a known label shift -----------------------------------------------
def test_restores_coverage_under_known_label_shift():
    """Classes drawn 1% high in calibration and 15% high in test; Y and X given the class are the same."""
    rng = np.random.default_rng(3)
    r = class_ratios(n_test=100, n_test_high=15, n_pool=100, n_pool_high=1)

    def draw(n, p):
        h = rng.random(n) < p
        y = np.where(h, rng.uniform(-6, -3, n), rng.uniform(-30, -6.001, n))
        return y, y + np.where(h, rng.normal(-6, 5, n), rng.normal(0, 3, n)), h

    cov = {k: [] for k in ("naive two", "ls two", "naive upper", "ls upper")}
    for _ in range(400):
        yc, mc, hc = draw(1500, 0.01)
        yt, mt, _ = draw(200, 0.15)
        wv = label_shift_weights(np.ones(1500, bool), hc, r, threshold=THR)
        for sided in ("two", "upper"):
            s = np.abs(yc - mc) if sided == "two" else cqr_upper_scores(yc, mc)
            cov[f"naive {sided}"].append(split_interval(mt, s, 0.1, sided=sided).covers(yt).mean())
            cov[f"ls {sided}"].append(split_interval(
                mt, s, 0.1, sided=sided, weights=wv.w, test_weight=wv.test_weight).covers(yt).mean())
    m = {k: float(np.mean(v)) for k, v in cov.items()}
    assert m["naive two"] < 0.87 and m["naive upper"] < 0.87
    assert 0.895 <= m["ls two"] <= 0.925 and 0.895 <= m["ls upper"] <= 0.925
