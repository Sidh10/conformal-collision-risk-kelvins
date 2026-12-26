# Calibrated Collision Risk Forecasting for Satellite Conjunction Assessment

Coverage-valid uncertainty quantification for satellite conjunction risk, using conformal prediction on the ESA Kelvins Collision Avoidance Challenge dataset — explicitly correcting for the dataset's documented test-set selection bias and quantifying sensitivity to known label noise.

**Status:** release v1.3, the version behind the paper. It adds exploratory checks of the label-shift correction (E11-LS2): with redrawn calibration sets, coverage at 90% is close to nominal and usually slightly below it, and class-by-class calibration raises high-risk coverage at the cost of flagging many low-risk events. Since v1.2 it holds label-shift weights (E11-LS, post hoc), which replace the pre-registered covariate-shift weights as the reported correction; Gate 2 was decided again on 2026-12-26, for two-sided and one-sided intervals. Experiments E0–E12 and E14–E18 are run (E13 skipped at Gate 1), and Gates 1, 2 and 3 are passed: GO on marginal coverage, GO on weighted-conformal coverage, GO on the label-noise contribution. Assumption A4 is a PARTIAL HOLD. See `DECISIONS.md` for every decision and its rationale.

The evaluation harness is validated: our implementation of the official challenge metric reproduces the published LRP and CRP baseline scores to 4 decimal places (E5).

## What this is

Satellite operators receive a series of warning messages (CDMs) before a possible collision, each with an updated risk estimate. Existing machine-learning work on this problem predicts a single risk number, or an unverified confidence spread, without checking whether that confidence can be trusted. This project applies conformal prediction — a method with a distribution-free statistical guarantee — and addresses two flaws in the standard benchmark that all prior work has ignored: the test set was deliberately constructed to be non-random, and the risk labels themselves come from covariance estimates known to need correction.

Full context: `PROJECT_KNOWLEDGE.md` (what and why) → `SOFTWARE_ARCHITECTURE.md` (how it's built) → `EXPERIMENT_PLAN.md` (what gets run, in order) → `OPEN_QUESTIONS.md` (what's still undecided) → `CLAUDE.md` (operating rules for AI-assisted implementation) → `IMPLEMENTATION_PLAYBOOK.md` (phase-by-phase execution strategy) → `METRICS.md` (every evaluation quantity, precisely defined) → `REVIEWER_CHECKLIST.md` (adversarial pre-mortem against likely Q1/Q2 criticism).

## Quickstart

```bash
git clone https://github.com/Sidh10/conformal-collision-risk-kelvins
cd conformal-collision-risk-kelvins
uv sync --extra notebooks --extra dev --extra models
kc ingest          # E0: downloads + checksum-verifies the dataset, freezes it read-only
kc audit           # E1/E2/E3: renders reports/00_data_audit.html + 00b_pc_spike.html
kc baselines       # E5: validates the challenge metric vs published baseline scores
kc power           # E4: power analysis -> the Gate 1 decision table
kc baselines-phase2 # E6/E7/E8: train baselines + audit MC-dropout coverage (slow)
kc conformal       # E9-E11 (Gate 2 batch) and E12/CQR; --only gate2|cqr|all
kc labelnoise      # E14: label-noise sensitivity -> the Gate 3 input
kc decision        # E15: decision cost at matched alert budgets (slow; refits all learners)
                   #   --only rank-audit: Proposition 1 classification; --only threshold [--smoke]: expanded analysis
kc robustness      # E17: robustness and gap closure (--from-tables re-renders without recomputing)
kc label-shift     # E11-LS: weighted results again under label-shift weights
kc label-shift-checks # E11-LS2: stability, class shares, class-by-class calibration (--part)
kc manuscript-label-shift # the five paper figures drawn from the E11-LS tables
kc manuscript      # E18: builds the manuscript figures and tables from reports/tables
kc pc-validate     # independent check of the Pc engine, one pre-registered step at a time
kc labelnoise-convention # E14 re-run under covariance convention C3a
```

Prefix the commands with `uv run`, or activate the environment first. There is no single `kc reproduce-all` command yet, and no
clean-machine reproduction has been run.

No GPU required for the core pipeline; see `SOFTWARE_ARCHITECTURE.md` §9 for the full technology/compute breakdown.

## Data

ESA Kelvins Collision Avoidance Challenge dataset, Zenodo DOI [10.5281/zenodo.4463683](https://doi.org/10.5281/zenodo.4463683), licensed CC-BY 4.0 by the European Space Agency. Not redistributed in this repository; `kc ingest` downloads and checksum-verifies it directly from Zenodo. Some result tables under `reports/` hold per-event values derived from it (event identifiers, reported and recomputed risk). If you use this dataset, cite:

> Uriot, T., Izzo, D., Simões, L. F., et al. (2022). Spacecraft collision avoidance challenge: design and results of a machine learning competition. *Astrodynamics*, 6, 121–140.

## Current phase / gate status

_Updated at every gate. See `DECISIONS.md` for the authoritative log._

- [x] Blocking pre-Phase-0 questions resolved (Q-METH-01/02/03, Q-SEL-02)
- [x] Phase 0 — Foundation, audit, feasibility spikes *(E0–E3)*
- [x] Gate 0b — Assumption A4 (Pc recomputability) *(**PARTIAL HOLD**: 65.0% of the E3 sample within the pre-registered ±0.5 log10 tolerance, below the 80% bar but above the 50% fail floor; post hoc, 97 of 100 under the documented covariance-frame convention (C3a), disposition unchanged. Q-LBL-01 resolved as option (b), **scoped M7**; the E3 tolerance confirmed unrevised.)*
- [x] Gate 1 — Statistical power / go-no-go *(**GO** on marginal coverage; **PIVOT** dropping group-conditional analysis — E13 skipped. Decided by Sidh, see `DECISIONS.md`.)*
- [x] Phase 2 — Baselines *(E6 GBM, E7 sequence, E8 steelmanned MC-dropout coverage audit)*
- [x] Gate 2 — Weighted conformal (Contribution 1) *(**GO**, scoped to two-sided coverage: rule-derived weighting restores marginal coverage on the official test set. Weighting does **not** restore one-sided upper bounds, nor CQR coverage (E12) — both logged as honest secondary findings, outside the claim.)*
  - **Superseded on 2026-12-26 (E11-LS, post hoc).** Those weights assumed covariate shift, but the organisers selected on the label. Label-shift weights (`kc label-shift`) are now the reported correction: they bring coverage at 90% close to nominal, usually slightly below it, for two-sided and one-sided split conformal and for CQR. Exploratory checks (E11-LS2, `kc label-shift-checks`) cover stability and class-by-class calibration. The CQR upper bound at 95% stays below nominal, and coverage on high-risk events stays low. The original results are kept beside them. See the E11-LS entries in `DECISIONS.md`. Paper figures: `kc manuscript-label-shift`.
- [x] Phase 3 — Conformal prediction *(E9 machinery validation, E10 the bias problem, E11 the correction, E12 CQR: large efficiency gain but a genuine coverage negative)*
- [x] Gate 3 — Label-noise sensitivity / venue decision (Contribution 2) *(**GO** on Contribution 2; venue tier locked at **Q2**, not contingent on Phase 5. The flat persistence curve must be reported as interval-width insensitivity, not noise-robustness. High-risk conditional coverage is flagged forward to E15. Decided by Sidh, see `DECISIONS.md`.)*
- [ ] Phase 5 — Decision-cost, robustness, release (Contribution 3)
  - **E15 matched-budget run: done.** Design reviewed by Sidh (high-risk lens, one-sided bound, cost ratios 5/10/20:1, descriptive only) and pre-registered. Formally grounded by Proposition 1 (rank invariance): the classification is confirmed for all 20 method arms (`kc decision --only rank-audit`).
  - **E15 expanded threshold analysis (absorbs E16): pre-registered; design decisions resolved by Sidh (2026-09-19).**
    - Lead times {2-day, 3-day}, both on the official test set (Q-METH-04 revised; 1-day was infeasible).
    - A fresh hyperparameter search per horizon.
    - Two-sided arms retained.
    - The grid is built on the internal validation split.
    - **Full run complete** (`kc decision --only threshold`). Results are recorded in `DECISIONS.md`.
    - **Grid ceiling fixed and re-run (2026-09-20).** The original grid topped out at the operational −6, pinning 62.3% of bound
      threshold selections; the grid is now the union of point-prediction and validated-bound percentiles on `val_inner` plus −6,
      pre-registered before the re-run. Everything read at −6 is unchanged and P1a/P1b/P1c stay exactly 0; pinning on the primary
      deployable read-out fell to 26.9%, while the rule-weighted variant remains censored at 69.4% — disclosed, not corrected post hoc.
  - **E17 robustness & gap closure: CLOSED** (`kc robustness`; `--from-tables` re-renders without recomputing).
    - H1 covers persistence/GBM/GRU/MC-dropout. MC-dropout/E8 was first excluded (no hyperparameter cache under the current config hash) and was included on 2026-10-01 after a pre-registered check showed the search reproduces E8's hyperparameters exactly. The original rows were verified unchanged, and the scope history is disclosed in the report.
    - The coverage-restoration criterion was corrected to the one-sided guarantee (coverage ≥ nominal). Under it, the Gate-2 headline passes the mission-level cluster-bootstrap check.
    - Rule-weighting restores 1 of the 4 {split, CQR} × {two-, one-sided} cells.
    - H3's shared-mechanism test is circular by construction, so it falls back to the honest null.
    - A pre-E18 audit of every coverage verdict is logged as a standing methodological note in `DECISIONS.md`: validity under shift is one-sided, while exactness on exchangeable data is two-sided. The audit's one latent finding (E12) is fixed, and no verdict changed.
  - **E18 final consolidation: executed.**
    - The two deferred display fixes are done and verified: E15 re-rendered from its computed tables
      (all 10 byte-identical; the 8 display tables differ only in the caveat), and E12 recomputed under the
      current config hash after a snapshot check confirmed all five of its published tables reproduce
      **byte-for-byte**. No value changed in either.
    - `kc manuscript` builds all 13 manuscript figures and the qualitative five-manifestation table from the
      experiments' committed tables, with captions generated from the data, one definition per coverage
      criterion, and a provenance manifest (`reports/manuscript_manifest.json`) giving each artifact's source
      tables and the commit that computed them. A test rebuilds the whole set twice and requires identical bytes.
    - `REVIEWER_CHECKLIST.md` is substantively revised against the completed evidence, with a re-ranked triage
      list and four open vulnerabilities named (no `kc reproduce-all`; no clean-machine reproduction; no
      related-work table; no independent cross-validation of the Pc engine).
    - The final consistency audit found **no stale number in any manuscript-bound artifact**; seven findings in
      the record, the governing documents and the code are reported in `DECISIONS.md`, not fixed.

## Result tables

- `reports/tables/`: the tables every experiment produced, which the paper's numbers are read from.
- `reports/manuscript_tables/`: the paper's tables, built from them by `kc manuscript`.
- `reports/label_shift/`: the re-run of every weighted result under the label-shift weights (E11-LS), with the hashes behind the five paper figures drawn from it.
- `reports/label_shift_checks/`: the exploratory checks of that correction (E11-LS2), every cell, with hashes.
- `reports/e14_c3a/`: the E14 re-run under convention C3a, beside its C0 control.
- `reports/hashes/` and `reports/manuscript_manifest.json`: SHA-256 records the tables can be checked against.

## Reproducibility

Every reported number is produced by versioned code from immutable, checksummed raw data — no manually-edited figures or tables. See `CLAUDE.md` for the full set of operating invariants. Environment is pinned (`uv.lock`); a Docker image is built at each gate release for independent reproduction.

## License

Code: MIT (see `LICENSE`). Dataset: CC-BY 4.0 (ESA), used under attribution, not redistributed.

## Authors

Siddharth Raj, Sneha Karale, Vishakha Umap, Shubham Singh and Shubhangi Kamble. Department of Computer Science and Engineering (Artificial Intelligence), Vishwakarma Institute of Technology, Pune, India.

Implementation was assisted by AI tools under the operating rules in `CLAUDE.md`. To cite this software, see `CITATION.cff`.
