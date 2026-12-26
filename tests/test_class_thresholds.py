"""E11-LS2: thresholds, hull and sets, against hand cases, brute force and simulation (no real data)."""

from __future__ import annotations

import itertools
from fractions import Fraction as F

import numpy as np
import pandas as pd
import pytest

from kelvins_conformal.conformal.class_thresholds import (
    class_thresholds,
    count_thresholds,
    count_weights,
    share_thresholds,
    two_class_interval,
)
from kelvins_conformal.conformal.label_shift import ClassTestWeights
from kelvins_conformal.conformal.split import conformal_quantile
from kelvins_conformal.models import label_shift_checks as LSC

THR = -6.0


def test_count_weights_by_hand():
    w = count_weights(24, 3300, 15, 1658, 150 / 2167)
    p = 150 / 2167
    assert w["high"] == (pytest.approx(p / 9), pytest.approx((1 - p) / 1643))
    assert w["low"] == (pytest.approx(p / 10), pytest.approx((1 - p) / 1642))
    with pytest.raises(ValueError):
        count_weights(15, 3300, 15, 1658, p)


@pytest.mark.parametrize("alpha,rank", [(0.2, 13), (0.1, 15), (0.05, None)])
def test_fifteen_high_events_give_these_ranks(alpha, rank):
    s = np.concatenate([np.arange(1.0, 16.0), np.zeros(100)])
    qh, ql = class_thresholds(s, np.arange(115) < 15, alpha)
    assert qh == (np.inf if rank is None else rank) and ql == 0.0


@pytest.mark.parametrize("sided", ["two", "upper"])
def test_hull_equals_brute_force_for_either_order(sided):
    grid = np.round(np.arange(-14, 6, 0.25), 2)
    for lo, hi, qh, ql in itertools.product((-9.0, -6.0), (-6.0, -3.0), (-1.0, 0.5, 4.0, np.inf), (-2.0, 0.5, 5.0, np.inf)):
        iv = two_class_interval([lo], [hi], qh, ql, THR, sided=sided)
        v = LSC.scores(grid, lo, hi, sided)
        kept = grid[v <= np.where(grid >= THR, qh, ql)]
        got = grid[iv.covers(grid)]
        if kept.size == 0:
            assert got.size == 0
        else:
            np.testing.assert_array_equal(got, grid[(grid >= kept.min()) & (grid <= kept.max())])


@pytest.mark.parametrize("sided", ["two", "upper"])
def test_same_interval_as_e11ls_when_high_is_larger(sided):
    rng = np.random.default_rng(3)
    s, h = rng.normal(size=300) + 1.5, rng.random(300) < 0.05
    ref = rng.normal(-8, 5, 200)
    tw = ClassTestWeights(high=8.7, low=0.94, threshold=THR)
    w = np.where(h, 8.7, 0.94)
    old = tw.band(ref, ref, s, 0.1, w) if sided == "two" else tw.upper(ref, s, 0.1, w)
    new = two_class_interval(ref, ref, *share_thresholds(s, h, 0.1, 8.7, 0.94), THR, sided=sided)
    np.testing.assert_array_equal(old.lo, new.lo)
    np.testing.assert_array_equal(old.hi, new.hi)


def test_count_and_class_guarantees_by_enumeration():
    """T2 and T3 with every split listed: at least nominal, in exact arithmetic."""
    vh, vl, share = [3.0, 8.0, 5.0], [1.0, 2.0, 4.0, 6.0, 7.0], F(1, 4)
    for alpha in (F(1, 5), F(2, 5), F(3, 5)):
        hit, n = {"count": [F(0), F(0)], "class": [F(0), F(0)]}, 0
        for a, b in itertools.product(range(3), range(5)):                 # one test event per class
            rest = [(v, True) for i, v in enumerate(vh) if i != a] + [(v, False) for i, v in enumerate(vl) if i != b]
            for cal in itertools.combinations(rest, 4):
                s, h = np.array([v for v, _ in cal]), np.array([c for _, c in cal])
                n += 1
                if 0 < h.sum():
                    qc = class_thresholds(s, h, float(alpha)) if (~h).any() else (0.0, np.inf)
                else:
                    qc = (np.inf, conformal_quantile(s, float(alpha)))
                try:
                    q = count_thresholds(s, h, float(alpha), n_high=2, n_low=4, test_share=float(share))
                except ValueError:                                          # a class is used up: keep everything
                    q = (np.inf, np.inf)
                for name, (qh, ql) in (("count", q), ("class", qc)):
                    hit[name][0] += vh[a] <= qh
                    hit[name][1] += vl[b] <= ql
        assert (share * hit["count"][0] + (1 - share) * hit["count"][1]) / n >= 1 - alpha
        assert min(hit["class"]) / n >= 1 - alpha


def test_simulated_coverage_of_the_three_constructions():
    """A larger check: 3,000 made-up splits with very different score laws in the two classes."""
    rng, alpha, share, reps = np.random.default_rng(0), 0.2, 0.3, 3000
    hits = {"share": np.zeros(2), "count": np.zeros(2), "class": np.zeros(2)}
    for _ in range(reps):
        vh, vl = rng.exponential(4.0, 41), rng.exponential(1.0, 361)
        idx = rng.permutation(400)[:200]                                     # calibration: half of the 40 + 360 pool
        h = idx < 40
        s = np.concatenate([vh[:40], vl[:360]])[idx]
        q = {"share": share_thresholds(s, h, alpha, share / 0.1, (1 - share) / 0.9),
             "count": count_thresholds(s, h, alpha, n_high=40, n_low=360, test_share=share),
             "class": class_thresholds(s, h, alpha)}
        for k, (qh, ql) in q.items():
            hits[k] += (vh[40] <= qh, vl[360] <= ql)
    cov = {k: v / reps for k, v in hits.items()}
    for k in ("share", "count"):
        assert share * cov[k][0] + (1 - share) * cov[k][1] == pytest.approx(0.8, abs=0.025)
        assert cov[k][0] < 0.7                                              # marginal validity hides the high class
    assert cov["class"].min() > 0.78


def test_sorted_quantiles_match_the_primitive():
    rng = np.random.default_rng(1)
    s = np.sort(rng.normal(size=60))
    w = np.where(rng.random((50, 60)) < 0.5, rng.choice([8.7, 0.94], 60), 0.0)
    for wt, alpha in itertools.product((8.7, 0.94), (0.05, 0.1, 0.2, 0.4)):
        got = LSC.sorted_quantiles(np.cumsum(w, axis=1), s, wt, alpha)
        assert got.tolist() == [conformal_quantile(s, alpha, weights=x, test_weight=wt) for x in w]


def test_estimated_share_recovers_the_truth():
    ph = np.arange(100) < 20
    proxy = np.concatenate([np.arange(20) < 15, np.arange(80) < 8])          # rates 0.75 and 0.10
    test = np.arange(1000) < 0.3 * 750 + 0.7 * 100
    assert LSC.estimated_share(ph, proxy, test) == pytest.approx(0.3, abs=1e-3)


def test_describe_reports_cost_with_coverage(monkeypatch):
    monkeypatch.setattr(LSC, "BUDGET", 2)
    y, ref = np.array([-5.0, -3.0, -20.0, -30.0]), np.array([-10.0, -4.0, -12.0, -30.0])
    d = LSC.describe(two_class_interval(ref, ref, 5.0, 1.0, THR, sided="upper"), y, y >= THR, ref, "upper", THR)
    assert (d["covered_all"], d["covered_high"], d["covered_low"]) == (4, 2, 2)
    assert (d["share_reaching_threshold_high"], d["share_reaching_threshold_low"]) == (1.0, 0.0)


def test_gate_stops_on_a_one_event_difference(tmp_path):
    row = {"seed": 42, "learner": "gbm", "sided": "two", "nominal": 0.9, "n_covered": 10}
    for f, ms in (("e9e11_coverage_raw", ("E10_naive_official", "E11_weighted_label_shift")),
                  ("e12_coverage_raw", ("E12_cqr_naive", "E12_cqr_weighted_label_shift")),
                  ("e17_h2_per_seed", ("E17_cqr_upper_naive", "E17_cqr_upper_weighted_label_shift"))):
        pd.DataFrame([{**row, "method": m, "sided": "upper" if "h2" in f else "two"} for m in ms]).to_csv(tmp_path / f"e11ls_{f}.csv")
    new = pd.DataFrame([{**row, "learner": ln, "sided": sd, "scheme": sc, "covered_all": 10}
                        for ln, sd in (("gbm", "two"), ("cqr", "two"), ("cqr", "upper")) for sc in ("naive", "label_shift")])
    assert LSC.reproduction_gate(new, tmp_path)["equal"].all()
    new.loc[0, "covered_all"] = 11
    with pytest.raises(ValueError):
        LSC.reproduction_gate(new, tmp_path)
