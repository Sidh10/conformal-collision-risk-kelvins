"""Driver of the E11-LS re-runs: guards, relabelling, cached fits, and the scheme swap (no real data)."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from kelvins_conformal.config import REPO_ROOT, load_config
from kelvins_conformal.conformal.label_shift import ClassTestWeights, EventTestWeights, class_ratios
from kelvins_conformal.conformal.weights import WeightVector
from kelvins_conformal.models import conformal_runner as CR
from kelvins_conformal.models import decision_runner as DR
from kelvins_conformal.models import gbm as gbm_mod
from kelvins_conformal.models import label_shift_runner as LSR
from kelvins_conformal.models import threshold_runner as TR

RATIOS = class_ratios(n_test=10, n_test_high=5, n_pool=10, n_pool_high=1)


def _subset(y, recent, proxy):
    y = np.asarray(y, float)
    return {"y": y, "is_high_risk": y >= -6.0, "recency_ok": np.asarray(recent, bool), "risk_last": np.asarray(proxy, float)}


@pytest.fixture()
def data():
    s = _subset([-5, -7, -5, -9], [1, 1, 0, 1], [-9, -5, -5, -9])
    return SimpleNamespace(subsets={**dict.fromkeys(LSR.POOL, s), "official_test": _subset([-5, -8], [1, 1], [-5, -9])},
                           test_high_risk_prevalence=0.5, train_high_risk_prevalence=0.25)


def _bundle(_cfg, _data):
    rule = WeightVector(w=np.ones(4), method="rule", test_weight=1.0)
    return CR.WeightBundle(rule=rule, classifier=rule, gamma=1.0, classifier_auc=0.5)


def test_pool_ratios_count_only_eligible_training_events(data):
    r = LSR.pool_ratios(data)
    assert (r.n_pool, r.n_pool_high, r.n_test, r.n_test_high) == (12, 4, 2, 1)


def test_label_shift_weights_use_the_label_not_the_proxy(data):
    b = LSR.build_scheme_weights("label_shift", RATIOS, _bundle)(load_config(), data)
    np.testing.assert_allclose(b.rule.w, [5.0, 5 / 9, 0.0, 5 / 9])
    assert isinstance(b.rule.test_weight, ClassTestWeights) and b.rule.test_weight.threshold == -6.0


def test_event_scheme_keeps_the_original_calibration_weights(data):
    b = LSR.build_scheme_weights("rule_event", RATIOS, _bundle)(load_config(), data)
    np.testing.assert_array_equal(b.rule.w, np.ones(4))
    assert isinstance(b.rule.test_weight, EventTestWeights)
    np.testing.assert_allclose(b.rule.test_weight.w, [2.0, 0.5 / 0.75])


def test_rule_scheme_is_the_original_function():
    assert LSR.build_scheme_weights("rule", None, _bundle) is _bundle


def test_scheme_context_swaps_and_restores(tmp_path, data):
    before = (CR.build_weights, DR.build_weights, TR.self_test_selection_weights, gbm_mod.fit_point_model)
    with LSR.scheme_context("label_shift", RATIOS, tmp_path):
        assert DR.build_weights is not before[1]
        np.testing.assert_allclose(TR.self_test_selection_weights(None, data), [5.0, 5 / 9, 0.0, 5 / 9])
    assert before == (CR.build_weights, DR.build_weights, TR.self_test_selection_weights, gbm_mod.fit_point_model)


def test_fit_cache_returns_the_same_object_and_separates_inputs(tmp_path):
    calls = []
    fn = LSR._disk_cached(tmp_path, "t", LSR._content_key, lambda X, seed: calls.append(seed) or float(X["a"].sum()) + seed)
    X = pd.DataFrame({"a": [1.0, np.nan, 2.0]})
    assert fn(X, seed=1) == fn(X.copy(), seed=1) == 4.0 and calls == [1]
    X2 = X.copy()
    X2.loc[0, "a"] = np.nextafter(1.0, 2.0)
    fn(X, seed=2), fn(X2, seed=1)
    assert calls == [1, 2, 1]


def test_relabel_renames_the_weighted_arm_and_leaves_the_original_scheme_alone():
    df = pd.DataFrame({"method": ["E11_weighted_rule", "E10_naive_official", "E11_weighted_classifier"],
                       "structural_class": ["translation_of_point"] * 3, "v": [1.0, 2.0, 3.0]})
    assert LSR.relabel(df, "rule") is df
    out = LSR.relabel(df, "label_shift")
    assert out["method"].tolist() == ["E11_weighted_label_shift", "E10_naive_official"]
    assert out["structural_class"].tolist() == ["strictly_increasing_in_point", "translation_of_point"]


def test_refuses_to_write_in_the_repository_or_search_again(tmp_path, monkeypatch):
    with pytest.raises(ValueError):
        LSR.check_out_dir(REPO_ROOT / "reports")
    monkeypatch.setattr(LSR, "_search_cache_path", lambda *a: tmp_path / "absent.json")
    with pytest.raises(FileNotFoundError):
        LSR.require_search_caches(load_config())
