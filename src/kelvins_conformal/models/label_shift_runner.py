"""Driver for the E11-LS amendment: the existing experiments re-run under another weight scheme.

Serves DECISIONS.md, "PROPOSED AMENDMENT: E11-LS" (2026-12-26, approved the same day).

The experiment runners are NOT copied. Each one builds its weights by calling
``build_weights`` (and, for the E15c read-out, ``self_test_selection_weights``), so this
module swaps those two calls and lets the unchanged runner do the rest. Schemes:

  * ``rule``         the original covariate-shift weights (the section G.3 reproduction gate);
  * ``label_shift``  the amendment's class weights (S1-S6);
  * ``rule_event``   the original weights with each test event's own test weight (E11, E12 only).

Fits are cached on disk under the output folder. LightGBM fits are keyed by a hash of every
input array and parameter, and ``base_predictions`` by the config hash, seed and learners, so
every scheme is scored on the same fitted models. No hyperparameter search may run here: a
missing search cache is an error (section G.2).

Nothing is written inside the repository. Under ``label_shift`` and ``rule_event`` every
label that says "weighted_rule" is renamed on writing, and the wording that describes one
shared quantile is replaced, so a new table cannot be mistaken for an original one.
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import time
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
import pandas as pd

from ..config import REPO_ROOT, Config
from ..conformal import diagnostics as diag
from ..conformal.label_shift import (
    ClassRatios,
    EventTestWeights,
    class_ratios,
    class_weights,
    label_shift_weights,
)
from ..conformal.split import absolute_residual_scores, split_interval
from ..conformal.weighted import weighted_interval
from ..data import event_level_frame, load_events, official_test_target_cdms
from ..reporting import write_table_atomic
from . import conformal_runner as CR
from . import decision_runner as DR
from . import gbm as gbm_mod
from . import labelnoise_runner as LN
from . import robustness_runner as RR
from . import threshold_runner as TR
from .runner import _search_cache_path

SCHEMES: tuple[str, ...] = ("rule", "label_shift", "rule_event")
PARTS: tuple[str, ...] = ("e11", "e12", "e14c0", "e14c3a", "e15", "e15b", "e15c", "e17")
PARTS_BY_SCHEME = {"rule": PARTS, "label_shift": PARTS, "rule_event": ("e11", "e12")}
POOL: tuple[str, ...] = ("fit_inner", "val_inner", "calibration", "self_test")
SEARCHES: tuple[str, ...] = ("e6_gbm", "e7_sequence", "e8_mcdropout")
EMPTY_WIDTH = 1e-9      # an interval at most this wide (or crossed) covers nothing: an empty set


# --- weights -----------------------------------------------------------------------------
def pool_ratios(data) -> ClassRatios:
    """S2 from the data: official-test counts over the ELIGIBLE (recent) training-pool counts."""
    pool = [data.subsets[s] for s in POOL]
    high = np.concatenate([p["is_high_risk"] for p in pool])
    ok = np.concatenate([p["recency_ok"] for p in pool])
    test = data.subsets["official_test"]
    return class_ratios(n_test=test["y"].size, n_test_high=int(np.sum(test["is_high_risk"])),
                        n_pool=int(ok.sum()), n_pool_high=int((high & ok).sum()))


def build_scheme_weights(scheme: str, ratios: ClassRatios | None, original):
    """A replacement for ``build_weights`` that swaps only ``WeightBundle.rule``."""
    if scheme == "rule":
        return original

    def build(cfg: Config, data):
        bundle = original(cfg, data)
        cal, test = data.subsets["calibration"], data.subsets["official_test"]
        if scheme == "label_shift":
            rule = label_shift_weights(cal["recency_ok"], cal["is_high_risk"], ratios,
                                       threshold=cfg.high_risk_threshold)
        else:
            if not np.all(test["recency_ok"]):
                raise ValueError("rule_event needs every official-test event supported")
            hi = data.test_high_risk_prevalence / data.train_high_risk_prevalence
            lo = (1.0 - data.test_high_risk_prevalence) / (1.0 - data.train_high_risk_prevalence)
            w_x = np.where(np.asarray(test["risk_last"], float) >= cfg.high_risk_threshold, hi, lo)
            rule = replace(bundle.rule, method="rule_event", test_weight=EventTestWeights(w_x))
        return replace(bundle, rule=rule)

    return build


# --- cached fits ---------------------------------------------------------------------------
def _digest(obj, h) -> None:
    if isinstance(obj, pd.DataFrame):
        h.update(repr((list(obj.columns), [str(t) for t in obj.dtypes])).encode())
        h.update(pd.util.hash_pandas_object(obj, index=True).to_numpy().tobytes())
    elif isinstance(obj, np.ndarray):
        h.update(repr((obj.shape, str(obj.dtype))).encode())
        h.update(np.ascontiguousarray(obj).tobytes())
    elif isinstance(obj, dict):
        for k in sorted(obj, key=str):
            h.update(repr(k).encode())
            _digest(obj[k], h)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _digest(v, h)
    else:
        h.update(repr(obj).encode())


def _disk_cached(folder: Path, tag: str, key_of, fn):
    def call(*args, **kwargs):
        path = folder / f"{tag}_{key_of(args, kwargs)}.pkl"
        if path.exists():
            with path.open("rb") as fh:        # written by this module only, in the run folder
                return pickle.load(fh)
        out = fn(*args, **kwargs)
        folder.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        with tmp.open("wb") as fh:
            pickle.dump(out, fh, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, path)
        return out
    return call


def _content_key(args, kwargs) -> str:
    h = hashlib.sha256()
    _digest(args, h)
    _digest(kwargs, h)
    return h.hexdigest()[:24]


def _base_key(args, kwargs) -> str:
    cfg, _data, seed = args
    learners = kwargs.get("learners") or CR.BASE_LEARNERS
    return f"{cfg.config_hash[:16]}_s{seed}_{'-'.join(sorted(learners))}"


def _with_empty_count(fn):
    def call(y, interval, **kw):
        out = fn(y, interval, **kw)
        width = np.asarray(interval.width, dtype=float)
        out["n_empty"] = int(np.sum(width <= EMPTY_WIDTH))
        return out
    return call


@contextmanager
def scheme_context(scheme: str, ratios: ClassRatios | None, fits: Path):
    """Swap the weight builders for ``scheme`` and route the fits through the disk cache."""
    build = build_scheme_weights(scheme, ratios, CR.build_weights)
    base = _disk_cached(fits, "base", _base_key, CR.base_predictions)
    with ExitStack() as st:
        for name in ("fit_point_model", "fit_quantile_models"):
            st.enter_context(mock.patch.object(
                gbm_mod, name, _disk_cached(fits, name, _content_key, getattr(gbm_mod, name))))
        for mod in (CR, DR, LN, RR, TR):
            st.enter_context(mock.patch.object(mod, "build_weights", build))
            if hasattr(mod, "base_predictions"):
                st.enter_context(mock.patch.object(mod, "base_predictions", base))
        st.enter_context(mock.patch.object(CR, "coverage_with_ci", _with_empty_count(CR.coverage_with_ci)))
        if scheme == "label_shift":
            def selection(cfg, data):
                s = data.subsets["self_test"]
                return class_weights(s["recency_ok"], s["is_high_risk"], ratios)
            st.enter_context(mock.patch.object(TR, "self_test_selection_weights", selection))
        yield


# --- the parts: each returns {table name: frame} -----------------------------------------------
def paired_counts(cfg: Config, data, weights, seed: int) -> pd.DataFrame:
    """Persistence, two-sided, primary level: events covered by one arm only. Descriptive (R2)."""
    level = cfg.power.nominal_coverage_primary
    cal, test = data.subsets["calibration"], data.subsets["official_test"]
    s = absolute_residual_scores(cal["y"], cal["risk_last"])
    naive = split_interval(test["risk_last"], s, 1.0 - level).covers(test["y"])
    wtd = weighted_interval(test["risk_last"], s, weights.rule, 1.0 - level).interval.covers(test["y"])
    return pd.DataFrame([{"learner": "persistence", "nominal": level, "E10_coverage": float(naive.mean()),
                          "E11_coverage": float(wtd.mean()), "naive_only": int((naive & ~wtd).sum()),
                          "weighted_only": int((wtd & ~naive).sum())}])


def part_e11(cfg, ctx):
    res = CR.run_all(cfg)
    out = {k: res[k] for k in ("coverage", "coverage_raw", "diagnostics", "weights", "positivity")}
    out["paired_counts"] = paired_counts(cfg, ctx.data, CR.build_weights(cfg, ctx.data), cfg.seed)
    return {f"e9e11_{k}": v for k, v in out.items()}


def part_e12(cfg, ctx):
    res = CR.run_e12(cfg)
    return {f"e12_{k}": res[k] for k in ("coverage", "coverage_raw", "widths", "adaptivity")}


def _part_e14(cfg, prefix):
    res = LN.run_e14(cfg)
    keep = ("coverage", "coverage_raw", "trend", "representativeness", "anchor_agreement",
            "failure_check", "eligibility")
    return {f"{prefix}_{k}": res[k] for k in keep}


def part_e14c0(cfg, ctx):
    return _part_e14(cfg, "e14c0")


def part_e14c3a(cfg, ctx):
    """E14 with the label rows assembled under C3a; the frame comes from the tagged C3a code."""
    frame = pd.read_pickle(ctx.out / "c3a_target_frame.pkl")
    base = official_test_target_cdms(cfg)
    if list(frame.columns) != list(base.columns) or not (frame["event_uid"].to_numpy() == base["event_uid"].to_numpy()).all():
        raise ValueError("the C3a frame does not match the official-test target rows")
    with mock.patch.object(LN, "official_test_target_cdms", lambda _cfg: frame):
        return _part_e14(cfg, "e14c3a")


def part_e15(cfg, ctx):
    res = DR.run_e15(cfg)
    keep = ("decisions", "decisions_raw", "bound_coverage", "cqr_selftest", "paired_differences",
            "alert_identity", "budgets")
    return {f"e15_{k}": res[k] for k in keep}


def part_e15b(cfg, ctx):
    res = DR.run_rank_invariance_audit(cfg)
    return {f"e15b_{k}": v for k, v in res.items() if isinstance(v, pd.DataFrame)}


def part_e15c(cfg, ctx):
    res = TR.run_threshold_analysis(cfg)
    return {f"e15c_{k}": v for k, v in res.items() if isinstance(v, pd.DataFrame)}


def part_e17(cfg, ctx):
    """``run_e17`` step by step, with the restoration matrix read from THIS scheme's E11 and E12.

    ``run_h1`` also re-reads the recorded E11 McNemar table for its Holm check. That table
    belongs to the original pre-registered test, so the Holm output is kept for ``rule`` only.
    """
    e11, e12 = ctx.raw / "e9e11_coverage.csv", ctx.raw / "e12_coverage.csv"
    for p in (e11, e12):
        if not p.exists():
            raise FileNotFoundError(f"{p}: run parts e11 and e12 of this scheme first")
    events, data = ctx.events, ctx.data
    weights = CR.build_weights(cfg, data)
    levels = [cfg.power.nominal_coverage_primary, *cfg.power.nominal_coverage_secondary]
    heads = sorted({round(float(lv), 6) for lv in levels}
                   | {round(float(lv), 6) for lv in CR.cqr_quantile_levels(levels)})
    fitted = {s: (RR.base_predictions(cfg, data, s, learners=RR.H1_LEARNERS),
                  RR._fit_upper_heads(cfg, data, s, heads)) for s in cfg.train.seeds}
    h1 = RR.run_h1(cfg, data=data, weights=weights, fitted=fitted, events=events)
    h2 = RR.run_h2(cfg, data=data, weights=weights, fitted=fitted)
    h3 = RR.run_h3(cfg, data=data, weights=weights, fitted=fitted)
    split_tab, cqr_tab = pd.read_csv(e11, float_precision="round_trip"), pd.read_csv(e12, float_precision="round_trip")
    tables = {"e9e11_coverage.csv": e11, "e12_coverage_all.csv": e12}
    view = SimpleNamespace(power=cfg.power, path=lambda _key: None)
    with mock.patch.object(RR, "Path", lambda _p: _Lookup(tables)):
        matrix = RR.coverage_restoration_matrix(view, h2["coverage"])
    matrix = RR._restoration_verdict(cfg, matrix, split_tab, cqr_tab, h2["coverage"])
    out = {"h1_cluster_bootstrap": h1["cluster_bootstrap"], "h1_gate2_verdict": h1["gate2_verdict"],
           "h1_clipping": h1["clipping"], "h2_coverage": h2["coverage"], "h2_per_seed": h2["per_seed"],
           "coverage_restoration_matrix": matrix, "h3_association": h3["association"], "h3_overlap": h3["overlap"]}
    if ctx.scheme == "rule":
        out["h1_multiple_comparison"] = h1["multiple_comparison"]
    return {f"e17_{k}": v for k, v in out.items()}


class _Lookup:
    """``Path(tables_dir) / name`` for the two tables the restoration matrix reads."""

    def __init__(self, tables: dict):
        self._tables = tables

    def __truediv__(self, name: str) -> Path:
        return self._tables[name]


PART_FUNCS = {"e11": part_e11, "e12": part_e12, "e14c0": part_e14c0, "e14c3a": part_e14c3a, "e15": part_e15,
              "e15b": part_e15b, "e15c": part_e15c, "e17": part_e17}


# --- writing ---------------------------------------------------------------------------------------
def relabel(df: pd.DataFrame, scheme: str) -> pd.DataFrame:
    """Rename the weighted arm for a non-original scheme, and drop text that describes the old one."""
    if scheme == "rule":
        return df
    out = df.copy()
    for c in out.columns:
        if not (out[c].dtype == object or pd.api.types.is_string_dtype(out[c])):
            continue
        def fix(v):
            if not isinstance(v, str):
                return v
            if v == "rule":
                return scheme
            if v == "selected_on_self_test_rule_weighted":
                return f"selected_on_self_test_{scheme}_weighted"
            return v.replace("weighted_rule", f"weighted_{scheme}")
        out[c] = out[c].map(fix)
    if scheme == "label_shift" and {"structural_class", "method"} <= set(out.columns):
        new = out["method"].str.contains("weighted_label_shift")
        out["structural_class"] = np.where(
            new, out["structural_class"].str.replace("translation_of", "strictly_increasing_in"),
            out["structural_class"])
        if "construction" in out.columns:
            out["construction"] = np.where(
                new, "reference + Q_high where that reaches the threshold, else reference + Q_low (S4, S5)",
                out["construction"])
    if "method" in out.columns:                       # the classifier arm belongs to the original record
        out = out[~out["method"].astype(str).str.contains("weighted_classifier")].reset_index(drop=True)
    return out


def check_out_dir(out_dir: str | Path) -> Path:
    p, root = Path(out_dir).resolve(), REPO_ROOT.resolve()
    if p == root or root in p.parents:
        raise ValueError(f"--out-dir {p} is inside the repository; this command writes nothing under it")
    return p


def require_search_caches(cfg: Config) -> dict:
    """Section G.2: every search both horizons need must already be cached. Returns their SHA-256."""
    out = {}
    for h in cfg.threshold_analysis.horizons_days:
        hc = TR.horizon_config(cfg, float(h))
        for exp in SEARCHES:
            p = _search_cache_path(hc, exp, hc.seed)
            if not p.exists():
                raise FileNotFoundError(f"search cache missing: {p.name}; no new search is allowed (G.2)")
            out[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def warm_fits(cfg: Config, fits: Path, horizon: float, seed: int) -> None:
    """Fit one horizon and seed into the cache, so that independent jobs can run side by side."""
    base_cfg = cfg if float(horizon) == float(cfg.cutoff.cutoff_days_before_tca) else None
    levels = [cfg.power.nominal_coverage_primary, *cfg.power.nominal_coverage_secondary]
    heads = sorted({round(float(lv), 6) for lv in levels}
                   | {round(float(lv), 6) for lv in CR.cqr_quantile_levels(levels)})
    events = load_events(cfg)
    with scheme_context("rule", None, fits):
        # The threshold run keys its fits by the derived config; the 2-day runs by the base one.
        cfgs = {c.config_hash: c for c in (base_cfg, TR.horizon_config(cfg, float(horizon))) if c is not None}
        for c in cfgs.values():
            data = CR.prepare_conformal_data(c, events)
            CR.base_predictions(c, data, seed)
            DR._fit_upper_heads(c, data, seed, heads)


def within_class_checks(cfg: Config, data, events: pd.DataFrame) -> pd.DataFrame:
    """R6: eligible training pool against official test, inside each label class. Descriptive."""
    from scipy import stats

    mission = event_level_frame(events).set_index("event_uid")["mission_id"]
    pool = {k: np.concatenate([data.subsets[s][k] for s in POOL])
            for k in ("uids", "y", "risk_last", "last_ttc", "recency_ok", "is_high_risk")}
    test = data.subsets["official_test"]
    rows = []
    for cls, want in (("high", True), ("low", False)):
        a = pool["recency_ok"] & (pool["is_high_risk"] == want)
        b = np.asarray(test["is_high_risk"]) == want
        for name in ("y", "risk_last", "last_ttc"):
            x, z = np.asarray(pool[name], float)[a], np.asarray(test[name], float)[b]
            ks = stats.ks_2samp(x, z)
            rows.append({"label_class": cls, "variable": name, "n_pool": x.size, "n_test": z.size,
                         "pool_median": np.median(x), "test_median": np.median(z),
                         "statistic": "KS", "value": ks.statistic, "p_descriptive": ks.pvalue})
        ma = mission.loc[pool["uids"][a]].value_counts()
        mb = mission.loc[np.asarray(test["uids"])[b]].value_counts()
        idx = ma.index.union(mb.index)
        tab = np.vstack([ma.reindex(idx, fill_value=0), mb.reindex(idx, fill_value=0)])
        share = tab / tab.sum(axis=1, keepdims=True)
        chi = stats.chi2_contingency(tab)
        rows.append({"label_class": cls, "variable": "mission_id", "n_pool": int(tab[0].sum()),
                     "n_test": int(tab[1].sum()), "statistic": "total variation distance (p: chi-square)",
                     "value": 0.5 * float(np.abs(share[0] - share[1]).sum()), "p_descriptive": float(chi.pvalue)})
    return pd.DataFrame(rows)


def calibration_summary(cfg: Config, data, ratios: ClassRatios) -> pd.DataFrame:
    """S7: how much calibration support the class weights leave."""
    cal = data.subsets["calibration"]
    w = class_weights(cal["recency_ok"], cal["is_high_risk"], ratios)
    k = diag.pareto_khat(w)
    return pd.DataFrame([{**asdict(ratios), "n_calibration": w.size, "n_positive": int((w > 0).sum()),
                          "n_high_positive": int(np.sum((w > 0) & cal["is_high_risk"])),
                          "n_effective": diag.effective_sample_size(w), "khat": k, "khat_band": diag.khat_band(k),
                          "clipped": bool(diag.conditional_clip(w).clipped),
                          "max_over_min_positive_weight": float(w.max() / w[w > 0].min()),
                          "asmd_risk_last": diag.asmd(np.asarray(cal["risk_last"], float), w)}])


# --- entry point ---------------------------------------------------------------------------------------
def run_part(cfg: Config, *, scheme: str, part: str, out_dir: str | Path) -> dict:
    """Run one part under one scheme and write its tables to ``out_dir/<scheme>``."""
    if part not in PARTS_BY_SCHEME[scheme]:
        raise ValueError(f"part {part!r} is not defined for scheme {scheme!r}")
    out = check_out_dir(out_dir)
    caches = require_search_caches(cfg)
    t0 = time.time()
    events = load_events(cfg)
    data = CR.prepare_conformal_data(cfg, events)
    ratios = pool_ratios(data)              # S6: the 2-day class counts serve both horizons
    raw = out / "_raw" / scheme             # unrenamed copies, read back by part e17 only
    ctx = SimpleNamespace(scheme=scheme, out=out, raw=raw, events=events, data=data, ratios=ratios)
    with scheme_context(scheme, ratios, out / "fits"):
        tables = PART_FUNCS[part](cfg, ctx)
    if scheme == "label_shift" and part == "e11":
        tables["weights_summary"] = calibration_summary(cfg, data, ratios)
        tables["within_class_checks"] = within_class_checks(cfg, data, events)
    written = {}
    for name, df in tables.items():
        write_table_atomic(df, raw / f"{name}.csv")
        prefix = "" if scheme == "rule" else ("e11ls_" if scheme == "label_shift" else "e11ev_")
        p = write_table_atomic(relabel(df, scheme), out / scheme / f"{prefix}{name}.csv")
        written[p.name] = hashlib.sha256(Path(p).read_bytes()).hexdigest()
    facts = {"scheme": scheme, "part": part, "config_hash": cfg.config_hash, "ratios": asdict(ratios),
             "search_caches": caches, "seconds": round(time.time() - t0, 1), "tables": written}
    (out / scheme / f"facts_{part}.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    return facts
