"""Export the numbers the showcase site displays into public/data/showcase-data.json.

Rules this script follows (from the showcase plan):
  * It only READS saved result tables. It never runs a model, never writes to the
    research repository, and never computes a new result. Every number it emits is
    copied from a saved CSV, with a `source` naming that CSV.
  * The CSV tables are gitignored in the live repository (E:/EDI-1/repo), so the
    live checkout does not hold most of them. The complete set lives in the frozen
    copy at D:/D/College/Sem 3/EDI 1/Project/reports/tables. Before reading any of
    them, this script checks each one's SHA-256 against the `source_sha256` values
    recorded in the live repository's reports/manuscript_manifest.json (E18 Part B).
    A table whose hash does not match is not exported; its numbers become null and
    the mismatch is listed under meta.integrity.
  * Anything that cannot be found is null and listed under meta.missing. Nothing is
    guessed.

Run (from the showcase folder):
    python -I scripts/export_showcase_data.py
Only the Python standard library is used.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

LIVE_REPO = Path("E:/EDI-1/repo")
MANIFEST = LIVE_REPO / "reports" / "manuscript_manifest.json"
TABLES = Path("D:/D/College/Sem 3/EDI 1/Project/reports/tables")
MS_TABLES = Path("D:/D/College/Sem 3/EDI 1/Project/reports/manuscript_tables")
OUT = Path(__file__).resolve().parent.parent / "public" / "data" / "showcase-data.json"

LEARNER_LABEL = {"gbm": "GBM", "gru": "GRU", "mc_dropout": "MC-dropout", "persistence": "persistence"}

missing: list[dict] = []
integrity: dict[str, str] = {}
_expected: dict[str, str] = {}


def _load_manifest_hashes() -> str:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for art in m.get("artifacts", []):
        for name, h in (art.get("source_sha256") or {}).items():
            if "/" not in name:
                _expected[name] = h
    return m.get("builder_git_commit", "")


def table(name: str) -> list[dict] | None:
    """Read reports/tables/<name>.csv after checking its hash. None if absent or unverified."""
    path = TABLES / f"{name}.csv"
    src = f"reports/tables/{name}.csv"
    if not path.exists():
        integrity[src] = "missing"
        return None
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    exp = _expected.get(name)
    if exp is None:
        integrity[src] = "not listed in manifest (read, hash recorded below)"
        integrity[src + "#sha256"] = digest
    elif exp != digest:
        integrity[src] = "HASH MISMATCH, not exported"
        return None
    else:
        integrity[src] = "sha256 matches manuscript_manifest.json"
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(x: str | None):
    if x is None or x == "":
        return None
    try:
        v = float(x)
    except ValueError:
        return None
    if math.isinf(v) or math.isnan(v):
        return None
    return v


def r(v, nd=4):
    return None if v is None else round(v, nd)


def scalar(value, source: str, where: str, note: str | None = None):
    d = {"value": value, "source": source, "where": where}
    if note:
        d["note"] = note
    if value is None:
        missing.append({"item": where, "source": source})
    return d


def null_item(item: str, why: str):
    missing.append({"item": item, "why": why})
    return {"value": None, "source": None, "why": why}


# --------------------------------------------------------------------------- sections


def dataset_section():
    src_pub = "reports/tables/e1_published_statistics.csv"
    pub = table("e1_published_statistics")
    by = {row[""]: row for row in pub} if pub else {}

    def pub_val(key):
        row = by.get(key)
        return scalar(num(row["observed"]) if row else None, src_pub, f"row '{key}', column 'observed'")

    src_hr = "reports/tables/e1_high_risk_prevalence.csv"
    hr = table("e1_high_risk_prevalence")
    hr_by = {row["split"]: row for row in hr} if hr else {}

    def split(s):
        row = hr_by.get(s, {})
        return {
            "events": scalar(num(row.get("events")), src_hr, f"split={s}, events"),
            "high_risk_events": scalar(num(row.get("high-risk events")), src_hr, f"split={s}, high-risk events"),
            "high_risk_prevalence": scalar(r(num(row.get("prevalence")), 5), src_hr, f"split={s}, prevalence"),
            "prevalence_ci95": [r(num(row.get("95% CI lo")), 5), r(num(row.get("95% CI hi")), 5)],
            "enrichment_vs_train": scalar(r(num(row.get("enrichment vs train")), 4), src_hr, f"split={s}, enrichment vs train"),
        }

    src_cdm = "reports/tables/e1_cdms_per_event.csv"
    cdm = table("e1_cdms_per_event")
    cdm_by = {row["split"]: row for row in cdm} if cdm else {}

    src_mis = "reports/tables/e1_per_mission_counts.csv"
    mis = table("e1_per_mission_counts")
    missions = None
    if mis:
        missions = {
            "source": src_mis,
            "columns": ["mission_id", "train", "test", "high_risk_train", "high_risk_test"],
            "rows": [[int(num(m["mission_id"])), num(m["train"]), num(m["test"]), num(m["high_risk_train"]), num(m["high_risk_test"])] for m in mis],
        }

    src_f01 = "reports/manuscript_tables/F01_selection_bias.csv"
    recency = {}
    f01_path = MS_TABLES / "F01_selection_bias.csv"
    if f01_path.exists():
        with f01_path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                recency[row["split"]] = num(row["latest CDM within 1 d of TCA"])
    return {
        "train_events": pub_val("train events"),
        "test_events": pub_val("test events"),
        "features_per_cdm": pub_val("features (columns per CDM)"),
        "train": split("train"),
        "test": split("test"),
        "cdms_per_event": {
            s: {
                "mean": scalar(r(num(cdm_by.get(s, {}).get("mean")), 2), src_cdm, f"split={s}, mean"),
                "median": scalar(num(cdm_by.get(s, {}).get("50%")), src_cdm, f"split={s}, 50%"),
                "max": scalar(num(cdm_by.get(s, {}).get("max")), src_cdm, f"split={s}, max"),
            }
            for s in ("train", "test")
        },
        "latest_cdm_within_1d_of_tca": {
            s: scalar(recency.get(s), src_f01, f"split={s}, 'latest CDM within 1 d of TCA'") for s in ("train", "test")
        },
        "missions": missions,
        "n_missions": scalar(len(mis) if mis else None, src_mis, "row count"),
    }


def point_performance_section():
    src = "reports/tables/e678_final_comparison.csv"
    rows = table("e678_final_comparison")
    if not rows:
        return None
    return {
        "source": src,
        "note": "Kelvins challenge loss L on the official test set (lower is better); mean and sd over seeds.",
        "columns": ["model", "n_seeds", "L_mean", "L_sd", "MSE_HR_mean", "F2_mean"],
        "rows": [[x["model"], num(x["n_seeds"]), r(num(x["L mean"])), r(num(x["L sd"])), r(num(x["MSE_HR mean"])), r(num(x["F2 mean"]))] for x in rows],
    }


def coverage_section():
    src = "reports/tables/e9e11_coverage.csv"
    rows = table("e9e11_coverage")
    if not rows:
        return None
    out_rows = []
    for x in rows:
        out_rows.append([
            LEARNER_LABEL.get(x["learner"], x["learner"]),
            x["method"],
            x["sided"],
            num(x["nominal"]),
            r(num(x["coverage_mean"])),
            r(num(x["cp_lo_mean"])),
            r(num(x["cp_hi_mean"])),
            r(num(x["median_width_mean"]), 2),
            r(num(x["gap_pp"]), 2),
            int(num(x["n"])),
            int(num(x["n_seeds"])),
        ])
    verdicts = None
    f04 = MS_TABLES / "F04_gate2_headline.csv"
    if f04.exists():
        with f04.open(newline="", encoding="utf-8") as f:
            verdicts = {
                "source": "reports/manuscript_tables/F04_gate2_headline.csv",
                "note": "Gate-2 verdict per learner and nominal level, two-sided intervals; RESTORED means the weighted arm's coverage is at or above nominal.",
                "columns": ["learner", "nominal", "verdict"],
                "rows": [[v["learner"], num(v["nominal"]), v["verdict (coverage ≥ nominal)"]] for v in csv.DictReader(f)],
            }
    mc = table("e11_primary_mcnemar")
    primary = None
    if mc:
        m = mc[0]
        primary = {"source": "reports/tables/e11_primary_mcnemar.csv", "fields": {k: (num(v) if num(v) is not None else v) for k, v in m.items() if k}}
    return {
        "source": src,
        "note": "Marginal coverage on the official test set (n = 2,167), mean over 3 seeds; CP = Clopper-Pearson 95% CI averaged over seeds. "
        "E10_naive_official = plain split conformal; E11_weighted_rule / E11_weighted_classifier = weighted conformal; E9_selftest = machinery check on an exchangeable split. "
        "Median width null where the interval is one-sided (infinite width).",
        "columns": ["learner", "method", "sided", "nominal", "coverage", "cp_lo", "cp_hi", "median_width", "gap_pp", "n", "n_seeds"],
        "rows": out_rows,
        "gate2_verdicts": verdicts,
        "primary_contrast": primary,
    }


def high_risk_section():
    src = "reports/tables/e14_conditional_coverage_anomaly_ci.csv"
    rows = table("e14_conditional_coverage_anomaly_ci")
    if not rows:
        return None
    return {
        "source": src,
        "note": "Coverage of the 90% weighted intervals on the 150 truly high-risk test events (bootstrap and CP 95% CIs, mean over 3 seeds).",
        "columns": ["arm", "method", "learner", "coverage", "boot_lo", "boot_hi", "cp_lo", "cp_hi", "n", "n_seeds"],
        "rows": [[x["arm"], x["method"], LEARNER_LABEL.get(x["learner"], x["learner"]), r(num(x["coverage_mean"])), r(num(x["boot_lo_mean"])), r(num(x["boot_hi_mean"])),
                  r(num(x["cp_lo_mean"])), r(num(x["cp_hi_mean"])), int(num(x["n"])), int(num(x["n_seeds"]))] for x in rows],
    }


def label_noise_section():
    src = "reports/tables/e14_coverage.csv"
    rows = table("e14_coverage")
    trend_src = "reports/tables/e14_trend.csv"
    trend = table("e14_trend")
    if not rows:
        return None
    return {
        "source": src,
        "note": "E14 covariance-scale (label-noise) sweep: the recomputed collision probability uses the covariance scaled by s; coverage of intervals against the rescaled labels. "
        "arm 'direct' scores every test event; 'anchored' scores only events eligible for the recomputation. Mean over 3 seeds.",
        "columns": ["arm", "population", "method", "learner", "nominal", "scale", "coverage", "cp_lo", "cp_hi", "median_width", "n"],
        "rows": [[x["arm"], x["population"], x["method"], LEARNER_LABEL.get(x["learner"], x["learner"]), num(x["nominal"]), num(x["scale"]), r(num(x["coverage_mean"])),
                  r(num(x["cp_lo_mean"])), r(num(x["cp_hi_mean"])), r(num(x["median_width_mean"]), 2), int(num(x["n"]))] for x in rows],
        "trend": None if not trend else {
            "source": trend_src,
            "columns": ["arm", "population", "method", "learner", "nominal", "slope_per_unit_scale", "slope_lo", "slope_hi", "spearman_rho", "coverage_range_pp"],
            "rows": [[t["arm"], t["population"], t["method"], LEARNER_LABEL.get(t["learner"], t["learner"]), num(t["nominal"]), r(num(t["slope_per_unit_scale"]), 5),
                      r(num(t["slope_lo"]), 5), r(num(t["slope_hi"]), 5), num(t["spearman_rho"]), r(num(t["coverage_range_pp"]), 2)] for t in trend],
        },
    }


def decision_section():
    src = "reports/tables/e15_decision_cost_summary.csv"
    rows = table("e15_decision_cost_summary")
    summary = None
    if rows:
        cols = ["method", "learner", "nominal", "budget", "K", "missed_high_risk", "missed_high_risk_lo", "missed_high_risk_hi", "recall_high_risk", "unnecessary_maneuvers"]
        summary = {
            "source": src,
            "note": "Alert budget K per event-ranking method; missed = high-risk test events not among the K alerts (mean over 3 seeds with bootstrap CI).",
            "columns": cols,
            "rows": [[LEARNER_LABEL.get(x.get(c), x.get(c)) if c == "learner" else (x.get(c) if c in ("method", "budget") else r(num(x.get(c)), 3)) for c in cols] for x in rows],
        }
    curves_src = "reports/tables/e15_tradeoff_curves.csv"
    curves = table("e15_tradeoff_curves")
    tradeoff = None
    if curves:
        keep_k = set(range(1, 51)) | set(range(50, 401, 5)) | set(range(400, 2168, 25)) | {150, 2167}
        out = [[c["method"], LEARNER_LABEL.get(c["learner"], c["learner"]), int(num(c["K"])), r(num(c["missed_high_risk"]), 3), r(num(c["unnecessary_maneuvers"]), 3)]
               for c in curves if int(num(c["K"])) in keep_k]
        tradeoff = {
            "source": curves_src,
            "note": "Missed high-risk events and unnecessary manoeuvres as the alert budget K grows (subsampled K grid; every K up to 50, then coarser).",
            "columns": ["method", "learner", "K", "missed_high_risk", "unnecessary_maneuvers"],
            "rows": out,
        }
    matched = None
    f09 = MS_TABLES / "F09_rank_invariance_matched_budget.csv"
    if f09.exists():
        with f09.open(newline="", encoding="utf-8") as f:
            matched = {
                "source": "reports/manuscript_tables/F09_rank_invariance_matched_budget.csv",
                "note": "At a matched budget of K = 150 alerts (the number of truly high-risk test events).",
                "columns": ["method", "learner", "K", "missed_high_risk", "lo", "hi"],
                "rows": [[x["method"], x["learner"], int(num(x["K"])), r(num(x["missed_high_risk"]), 2), r(num(x["missed_high_risk_lo"]), 2), r(num(x["missed_high_risk_hi"]), 2)]
                         for x in csv.DictReader(f)],
            }
    return {"summary": summary, "tradeoff_curves": tradeoff, "matched_budget_k150": matched}


def definitions_section():
    """Thresholds and challenge rules: read from the live repo's config and the E1 tables."""
    import re

    cfg_src = "config/default.yaml (E:/EDI-1/repo)"
    cfg_text = (LIVE_REPO / "config" / "default.yaml").read_text(encoding="utf-8")

    def cfg_val(key):
        m = re.search(rf"^\s*{re.escape(key)}:\s*(-?[0-9.]+)", cfg_text, flags=re.M)
        return float(m.group(1)) if m else None

    cut_src = "reports/tables/e1_cutoff_rule_verification.csv"
    cut = table("e1_cutoff_rule_verification") or []

    def observed_number(rule_start):
        for row in cut:
            if row["rule"].startswith(rule_start):
                m = re.search(r"=\s*(-?[0-9.]+)\s*d", row["observed"])
                return float(m.group(1)) if m else None
        return None

    ks_src = "reports/tables/e1_two_sample_tests.csv"
    ks = {row["quantity"]: row for row in (table("e1_two_sample_tests") or [])}
    ttca = ks.get("time-to-TCA of latest CDM [d]", {})

    fl_src = "reports/tables/e1_floor_sentinel_mass.csv"
    fl = {row["split"]: row for row in (table("e1_floor_sentinel_mass") or [])}

    return {
        "high_risk_threshold_log10": scalar(cfg_val("high_risk_threshold"), cfg_src, "high_risk_threshold"),
        "floor_sentinel_log10": scalar(cfg_val("floor_sentinel_value"), cfg_src, "floor_sentinel_value"),
        "test_input_min_time_to_tca_days": scalar(
            observed_number("test input CDMs satisfy time_to_tca"), cut_src, "rule 'test input CDMs satisfy time_to_tca >= 2.0 d', observed min",
            note="The forecast must be made from CDMs at least 2 days before closest approach.",
        ),
        "test_final_cdm_max_time_to_tca_days": scalar(
            observed_number("test events' final CDM lies within"), cut_src, "rule 'test events final CDM within 1.0 d', observed max"
        ),
        "latest_cdm_time_to_tca_median_days": {
            "train": scalar(r(num(ttca.get("train median")), 4), ks_src, "quantity 'time-to-TCA of latest CDM [d]', train median"),
            "test": scalar(r(num(ttca.get("test median")), 4), ks_src, "quantity 'time-to-TCA of latest CDM [d]', test median"),
        },
        "fraction_events_at_floor": {
            s: scalar(r(num(fl.get(s, {}).get("fraction at floor")), 4), fl_src, f"split={s}, fraction at floor") for s in ("train", "test")
        },
    }


def per_event_section():
    src = "reports/tables/e12_adaptivity.csv"
    rows = table("e12_adaptivity")
    sample = None
    if rows:
        rng = random.Random(20261206)
        hi = [x for x in rows if x["is_high_risk"] == "True"]
        lo = [x for x in rows if x["is_high_risk"] != "True"]
        picked = hi + rng.sample(lo, min(350, len(lo)))
        rng.shuffle(picked)
        sample = {
            "source": src,
            "note": "Per-event interval widths on the official test set for a sample of events (all high-risk events plus 350 others, fixed seed). "
            "Row ids are re-numbered; no original event id is kept. risk_last = last observed log10 risk before the cut-off.",
            "columns": ["i", "risk_last", "cqr_width", "split_width", "is_high_risk"],
            "rows": [[i, r(num(x["risk_last"]), 3), r(num(x["cqr_width"]), 3), r(num(x["split_width"]), 3), x["is_high_risk"] == "True"] for i, x in enumerate(picked)],
        }
    scores = null_item(
        "per-event calibration and test nonconformity scores",
        "No saved table or artifact holds per-event nonconformity scores or per-event interval endpoints for the calibration and test sets; "
        "the E9-E11 pipeline saves only aggregates. A live coverage-level slider therefore cannot recompute intervals from saved data. "
        "Saved coverage exists at nominal 0.80, 0.90 and 0.95 (see coverage.rows), which a 3-stop slider can use.",
    )
    return {"interval_width_sample": sample, "nonconformity_scores": scores}


def main() -> int:
    builder_commit = _load_manifest_hashes()
    data = {
        "meta": {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "generator": "scripts/export_showcase_data.py",
            "tables_root": str(TABLES).replace("\\", "/"),
            "hash_reference": str(MANIFEST).replace("\\", "/"),
            "manuscript_builder_commit": builder_commit,
        },
        "definitions": definitions_section(),
        "dataset": dataset_section(),
        "point_performance": point_performance_section(),
        "coverage": coverage_section(),
        "high_risk_conditional_coverage": high_risk_section(),
        "label_noise_sweep": label_noise_section(),
        "decision_cost": decision_section(),
        "per_event": per_event_section(),
    }
    data["meta"]["integrity"] = integrity
    data["meta"]["missing"] = missing
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    OUT.write_text(text, encoding="utf-8")
    bad = [k for k, v in integrity.items() if "MISMATCH" in v or v == "missing"]
    print(f"wrote {OUT} ({len(text) / 1024:.0f} KiB); tables checked: {sum(1 for k in integrity if '#' not in k)}; problems: {bad or 'none'}; nulls: {len(missing)}")
    for m in missing:
        print("  null:", m)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
