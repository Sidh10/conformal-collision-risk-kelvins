"""E11-LS2 (DECISIONS.md, 2026-12-26): how far the label-shift correction can be trusted. Exploratory.

Uses saved fits only: a missing fit is an error, never a new fit. Nothing is written inside the
repository. Parts: ``cells`` (reproduction gate, items 2a, 2c, 2d, 5 and the residual and mission
checks of item 3), ``redraw`` (item 2b), ``classifier_high`` and ``classifier_low`` (item 3).
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
from scipy import stats

from ..conformal.class_thresholds import (
    class_thresholds,
    count_thresholds,
    share_thresholds,
    two_class_interval,
)
from ..conformal.cqr import enforce_monotone_quantiles
from ..conformal.split import conformal_quantile
from ..data import event_level_frame, load_events
from ..decision import matched_budget_alerts
from ..reporting import write_table_atomic
from . import conformal_runner as CR
from . import decision_runner as DR
from . import gbm as gbm_mod
from . import label_shift_runner as LSR

PARTS = ("cells", "redraw", "classifier_high", "classifier_low")
SHARE_FACTORS = (0.5, 0.75, 1.25, 1.5, 2.0)
N_REDRAWS, N_PERMUTATIONS, BUDGET, RISK_RANGE = 1000, 200, 150, (-30.0, 0.0)
KEYS = ["learner", "sided", "nominal"]


def scores(y, lo, hi, sided):
    y = np.asarray(y, float)
    return y - hi if sided == "upper" else np.maximum(lo - y, y - hi)


def _refuse(*_a, **_k):
    raise RuntimeError("a saved fit is missing; E11-LS2 allows no new fit (section C)")


def load_cells(cfg, data, fits: Path) -> list[dict]:
    """Every (seed, learner, sided, level) with its reference values on the three splits."""
    levels = [cfg.power.nominal_coverage_primary, *cfg.power.nominal_coverage_secondary]
    two = CR.cqr_quantile_levels(levels)
    every = sorted({round(float(lv), 6) for lv in levels} | {round(float(q), 6) for q in two})
    splits = ("calibration", "self_test", "official_test")
    cells = []
    with (mock.patch.object(gbm_mod, "fit_quantile_models", _refuse), mock.patch.object(gbm_mod, "fit_point_model", _refuse),
          mock.patch.object(CR, "base_predictions", _refuse), LSR.scheme_context("rule", None, fits)):
        for seed in cfg.train.seeds:
            preds = CR.base_predictions(cfg, data, seed)
            h2, h1 = DR._fit_upper_heads(cfg, data, seed, two), DR._fit_upper_heads(cfg, data, seed, every)
            for lv in levels:
                for lrn in CR.BASE_LEARNERS:
                    ref = {s: (np.asarray(preds[lrn][s], float),) * 2 for s in splits}
                    cells += [{"seed": seed, "learner": lrn, "sided": sd, "nominal": lv, "ref": ref,
                               "point": ref["official_test"][1]} for sd in ("two", "upper")]
                a = 1.0 - lv
                lo, hi = h2[round(a / 2, 6)], h2[round(1.0 - a / 2, 6)]
                point = np.asarray(preds["gbm"]["official_test"], float)
                cells.append({"seed": seed, "learner": "cqr", "sided": "two", "nominal": lv, "point": point,
                              "ref": {s: enforce_monotone_quantiles(lo[s], hi[s]) for s in splits}})
                cells.append({"seed": seed, "learner": "cqr", "sided": "upper", "nominal": lv, "point": point,
                              "ref": {s: (h1[round(float(lv), 6)][s],) * 2 for s in splits}})
    return cells


def clopper_pearson(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    a = (1.0 - level) / 2
    return (0.0 if k == 0 else float(stats.beta.ppf(a, k, n - k + 1)),
            1.0 if k == n else float(stats.beta.ppf(1 - a, k + 1, n - k)))


def describe(iv, y, is_high, point, sided, threshold) -> dict:
    """Coverage with its cost, over all events and inside each class (R4)."""
    cov = iv.covers(y)
    cut = np.maximum(np.minimum(iv.hi, RISK_RANGE[1]) - np.maximum(iv.lo, RISK_RANGE[0]), 0.0)
    out = {}
    for name, m in (("all", np.ones(y.size, bool)), ("high", is_high), ("low", ~is_high)):
        k, n = int(cov[m].sum()), int(m.sum())
        lo, hi = clopper_pearson(k, n)
        out |= {f"n_{name}": n, f"covered_{name}": k, f"coverage_{name}": k / n, f"cp_lo_{name}": lo, f"cp_hi_{name}": hi,
                f"median_width_{name}": float(np.median(iv.width[m])), f"median_width_cut_{name}": float(np.median(cut[m]))}
        if sided == "upper":
            out[f"share_reaching_threshold_{name}"] = float(np.mean(iv.hi[m] >= threshold))
    if sided == "upper":
        a, b = matched_budget_alerts(iv.hi, BUDGET), matched_budget_alerts(point, BUDGET)
        out |= {"max_alert_difference": float(np.abs(a - b).max()), "missed_high": float((1 - a)[is_high].sum()),
                "missed_high_point": float((1 - b)[is_high].sum())}
    return out


def estimated_share(pool_high, pool_proxy, test_proxy) -> float:
    """Item 2c: test share from an unlabelled indicator, corrected by its error rates in the pool."""
    tpr, fpr = float(np.mean(pool_proxy[pool_high])), float(np.mean(pool_proxy[~pool_high]))
    return (float(np.mean(test_proxy)) - fpr) / (tpr - fpr)


def _aggregate(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    num = [c for c in df.columns if c not in by and c != "seed" and pd.api.types.is_numeric_dtype(df[c])]
    return df.groupby(by, sort=False)[num].mean().reset_index()


def run_cells(cfg, data, events, cells, reference: Path) -> dict:
    thr = cfg.high_risk_threshold
    cal, selft, test = (data.subsets[s] for s in ("calibration", "self_test", "official_test"))
    y, high = np.asarray(test["y"], float), np.asarray(test["is_high_risk"], bool)
    ok = np.asarray(cal["recency_ok"], bool)
    ch = np.asarray(cal["is_high_risk"], bool)[ok]
    cal_uid = np.asarray(cal["uids"])[ok]
    r = LSR.pool_ratios(data)
    p, q = r.n_test_high / r.n_test, r.n_pool_high / r.n_pool
    left = [np.concatenate([np.asarray(s[k], bool) for s in (cal, selft)]) for k in ("recency_ok", "is_high_risk")]
    n_high, n_low = int((left[0] & left[1]).sum()), int((left[0] & ~left[1]).sum())
    pool = {k: np.concatenate([np.asarray(data.subsets[s][k]) for s in LSR.POOL]) for k in ("recency_ok", "is_high_risk", "risk_last")}
    pok = pool["recency_ok"].astype(bool)
    p_hat = estimated_share(pool["is_high_risk"].astype(bool)[pok], pool["risk_last"][pok] >= thr,
                            np.asarray(test["risk_last"], float) >= thr)
    shares = {f"share_x{f}": f * p for f in SHARE_FACTORS} | {"share_estimated": p_hat}
    ratio = lambda s: (s / q, (1.0 - s) / (1.0 - q))  # noqa: E731

    rows, loo = [], []
    for c in cells:
        sd, a = c["sided"], 1.0 - c["nominal"]
        sc = scores(cal["y"], *c["ref"]["calibration"], sd)
        s = sc[ok]
        naive = conformal_quantile(sc, a)
        th = {"naive": (naive, naive), "label_shift": share_thresholds(s, ch, a, r.high, r.low),
              "count_based": count_thresholds(s, ch, a, n_high=n_high, n_low=n_low, test_share=p),
              "class_by_class": class_thresholds(s, ch, a)}
        th |= {k: share_thresholds(s, ch, a, *ratio(v)) for k, v in shares.items()}
        key = {k: c[k] for k in ("seed", *KEYS)}
        ref = c["ref"]["official_test"]
        base = None
        for name, (qh, ql) in th.items():
            iv = two_class_interval(*ref, qh, ql, thr, sided=sd)
            cov = iv.covers(y)
            base = cov if name == "label_shift" else base
            rows.append({**key, "scheme": name, "q_high": qh, "q_low": ql, **describe(iv, y, high, c["point"], sd, thr),
                         "changed_vs_label_shift": np.nan if base is None else int((cov != base).sum())})
        for i in np.flatnonzero(ch):
            keep = np.arange(ch.size) != i
            qh, ql = share_thresholds(s[keep], ch[keep], a, r.high, r.low)
            cov = two_class_interval(*ref, qh, ql, thr, sided=sd).covers(y)
            loo.append({**key, "dropped": cal_uid[i], "q_high": qh, "q_low": ql, "coverage_all": cov.mean(), "coverage_high": cov[high].mean()})
    per_seed = pd.DataFrame(rows)
    gate = reproduction_gate(per_seed, reference)
    loo = pd.DataFrame(loo)
    per_drop = _aggregate(loo, [*KEYS, "dropped"])
    loo_range = per_drop.groupby(KEYS, sort=False)[["q_high", "q_low", "coverage_all", "coverage_high"]].agg(["min", "max"])
    loo_range.columns = ["_".join(c) for c in loo_range.columns]

    ks = []
    pool_ok, pool_high = left
    for c in cells:
        if c["sided"] != "two" or c["nominal"] != cfg.power.nominal_coverage_primary or c["learner"] == "cqr":
            continue
        res = np.concatenate([np.asarray(x["y"], float) - c["ref"][n][0] for x, n in ((cal, "calibration"), (selft, "self_test"))])
        rt = y - c["ref"]["official_test"][0]
        for cls, want in (("high", True), ("low", False)):
            u, v = res[pool_ok & (pool_high == want)], rt[high == want]
            t = stats.ks_2samp(u, v)
            ks.append({"seed": c["seed"], "learner": c["learner"], "label_class": cls, "n_pool": u.size, "n_test": v.size,
                       "pool_median": np.median(u), "test_median": np.median(v), "ks": t.statistic, "p_descriptive": t.pvalue})
    mission = event_level_frame(events).set_index("event_uid")["mission_id"]
    uid = np.concatenate([np.asarray(data.subsets[s]["uids"]) for s in LSR.POOL])
    ph = pool["is_high_risk"].astype(bool)
    counts = pd.DataFrame({f"{c}_{n}": mission.loc[u].value_counts() for c, n, u in (
        ("high", "pool", uid[pok & ph]), ("high", "test", np.asarray(test["uids"])[high]),
        ("low", "pool", uid[pok & ~ph]), ("low", "test", np.asarray(test["uids"])[~high]))}).fillna(0).astype(int).sort_index()
    meta = pd.DataFrame([{"test_share": p, "pool_share": q, "estimated_share": p_hat, "n_high_left": n_high, "n_low_left": n_low,
                          "cal_high": int(ch.sum()), "cal_low": int((~ch).sum())}])
    return {"gate": gate, "cells_per_seed": per_seed, "cells": _aggregate(per_seed, ["scheme", *KEYS]), "leave_one_out": loo,
            "leave_one_out_range": loo_range.reset_index(), "residual_ks": pd.DataFrame(ks),
            "mission_counts": counts.reset_index(), "meta": meta}


def reproduction_gate(per_seed: pd.DataFrame, reference: Path) -> pd.DataFrame:
    """Section G.2: covered counts of the naive and E11-LS arms must equal the recorded ones."""
    parts = []
    for f, names in (("e11ls_e9e11_coverage_raw.csv", {"E10_naive_official": "naive", "E11_weighted_label_shift": "label_shift"}),
                     ("e11ls_e12_coverage_raw.csv", {"E12_cqr_naive": "naive", "E12_cqr_weighted_label_shift": "label_shift"}),
                     ("e11ls_e17_h2_per_seed.csv", {"E17_cqr_upper_naive": "naive", "E17_cqr_upper_weighted_label_shift": "label_shift"})):
        d = pd.read_csv(Path(reference) / f, index_col=0, float_precision="round_trip")
        d = d[d["method"].isin(names)].assign(scheme=lambda x, m=names: x["method"].map(m))
        parts.append(d.assign(learner="cqr") if "e9e11" not in f else d)
    ref = pd.concat(parts)[["seed", *KEYS, "scheme", "n_covered"]]
    new = per_seed[per_seed["scheme"].isin(["naive", "label_shift"])][["seed", *KEYS, "scheme", "covered_all"]]
    for d in (ref, new):
        d["nominal"] = d["nominal"].round(6)
    m = ref.merge(new, on=["seed", *KEYS, "scheme"], how="outer")
    m["equal"] = m["n_covered"] == m["covered_all"]
    if len(m) != len(new) or not m["equal"].all():
        raise ValueError(f"reproduction gate failed:\n{m[~m['equal']]}")
    return m


def sorted_quantiles(cum: np.ndarray, s: np.ndarray, wt: float, alpha: float) -> np.ndarray:
    """``conformal_quantile`` for many weight rows over one sorted score vector."""
    total = cum[:, -1:] + wt
    out = s[np.minimum((cum / total < 1.0 - alpha - 1e-12).sum(axis=1), s.size - 1)]
    return np.where(wt / total[:, 0] > alpha + 1e-12, np.inf, out)


def run_redraw(cfg, data, cells) -> dict:
    """Item 2b: redraw the calibration set from calibration plus self-test, and resample the test events."""
    thr, r = cfg.high_risk_threshold, LSR.pool_ratios(data)
    cal, selft, test = (data.subsets[s] for s in ("calibration", "self_test", "official_test"))
    y, high = np.asarray(test["y"], float), np.asarray(test["is_high_risk"], bool)
    both = lambda k: np.concatenate([np.asarray(cal[k]), np.asarray(selft[k])])  # noqa: E731
    ok, ph, py = both("recency_ok").astype(bool), both("is_high_risk").astype(bool), both("y").astype(float)
    n_cal = cal["y"].size
    rng = np.random.default_rng(cfg.seed)
    pick = np.zeros((N_REDRAWS, ok.size), dtype=bool)
    boot = np.empty((N_REDRAWS, y.size), dtype=np.int16)
    for b in range(N_REDRAWS):
        pick[b, rng.permutation(ok.size)[:n_cal]] = True
        boot[b] = np.bincount(rng.integers(0, y.size, y.size), minlength=y.size)
    n15 = (pick & ok & ph).sum(axis=1)
    w0 = np.where(ok, np.where(ph, r.high, r.low), 0.0)
    acc: dict = {}
    for c in cells:
        sd, a = c["sided"], 1.0 - c["nominal"]
        lo, hi = (np.concatenate([c["ref"]["calibration"][i], c["ref"]["self_test"][i]]) for i in (0, 1))
        s = scores(py, lo, hi, sd)
        o = np.argsort(s, kind="mergesort")
        o = o[ok[o]]
        cum = np.cumsum(np.where(pick[:, o], w0[o], 0.0), axis=1)
        qh, ql = (sorted_quantiles(cum, s[o], w, a) for w in (r.high, r.low))
        out = np.empty((N_REDRAWS, 6))
        for b in range(N_REDRAWS):
            cov = two_class_interval(*c["ref"]["official_test"], qh[b], ql[b], thr, sided=sd).covers(y)
            m = boot[b]
            out[b] = (qh[b], ql[b], cov.mean(), cov[high].mean(), (cov * m).sum() / m.sum(), (cov * m)[high].sum() / m[high].sum())
        acc.setdefault(tuple(c[k] for k in KEYS), []).append(out)
    names = ("q_high", "q_low", "coverage_all", "coverage_high", "coverage_all_test_resampled", "coverage_high_test_resampled")
    rows = []
    for key, v in acc.items():
        m = np.mean(v, axis=0)                      # seeds share the redraws, so average inside each draw
        for j, name in enumerate(names):
            x = m[:, j]
            rows.append({**dict(zip(KEYS, key, strict=True)), "quantity": name, "mean": x.mean(), "sd": x.std(ddof=1) if np.isfinite(x).all() else np.nan,
                         "p2_5": np.quantile(x, 0.025, method="nearest"), "median": np.median(x), "p97_5": np.quantile(x, 0.975, method="nearest"),
                         "share_below_nominal": float(np.mean(x < key[2])) if "coverage" in name else np.nan})
    cnt = pd.Series(n15).value_counts().sort_index()
    return {"redraw": pd.DataFrame(rows), "redraw_high_counts": pd.DataFrame({"n_high_in_calibration": cnt.index, "draws": cnt.to_numpy()})}


def run_classifier(cfg, data, which: str) -> dict:
    """Item 3: can a classifier tell eligible pool events from test events inside one class?"""
    import lightgbm as lgb
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold

    want = which == "high"
    X, z = [], []
    for s in (*LSR.POOL, "official_test"):
        d = data.subsets[s]
        m = (np.asarray(d["is_high_risk"], bool) == want) & (np.asarray(d["recency_ok"], bool) | (s == "official_test"))
        X.append(d["tab_X"][m])
        z.append(np.full(int(m.sum()), int(s == "official_test")))
    X, z = pd.concat(X, ignore_index=True), np.concatenate(z)

    def auc(lab):
        out = np.empty(lab.size)
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=cfg.seed).split(X, lab):
            m = lgb.LGBMClassifier(random_state=cfg.seed, n_jobs=4, verbose=-1).fit(X.iloc[tr], lab[tr])
            out[te] = m.predict_proba(X.iloc[te])[:, 1]
        return float(roc_auc_score(lab, out))

    obs = auc(z)
    rng = np.random.default_rng(cfg.seed)
    null = np.array([auc(rng.permutation(z)) for _ in range(N_PERMUTATIONS)])
    return {f"classifier_{which}": pd.DataFrame([{
        "label_class": which, "n_pool": int((z == 0).sum()), "n_test": int(z.sum()), "auc": obs,
        "null_mean": null.mean(), "null_p95": np.quantile(null, 0.95), "p_permutation": (1 + int((null >= obs).sum())) / (1 + null.size)}])}


def run_part(cfg, *, part: str, out_dir, fits, reference) -> dict:
    if part not in PARTS:
        raise ValueError(f"unknown part {part!r}")
    out, t0 = LSR.check_out_dir(out_dir), time.time()
    LSR.require_search_caches(cfg)
    events = load_events(cfg)
    data = CR.prepare_conformal_data(cfg, events)
    if part.startswith("classifier_"):
        tables = run_classifier(cfg, data, part.removeprefix("classifier_"))
    else:
        cells = load_cells(cfg, data, Path(fits))
        tables = run_cells(cfg, data, events, cells, Path(reference)) if part == "cells" else run_redraw(cfg, data, cells)
    sha = {}
    for name, df in tables.items():
        p = write_table_atomic(df, out / f"e11ls2_{name}.csv")
        sha[p.name] = hashlib.sha256(Path(p).read_bytes()).hexdigest()
    facts = {"part": part, "config_hash": cfg.config_hash, "seconds": round(time.time() - t0, 1), "tables": sha}
    (out / f"facts_{part}.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    return facts
