"""Paper figures under the E11-LS label-shift weights (DECISIONS.md 2026-12-26).

Responsibility: redraw the five paper figures that depend on the selection correction
(F04, F07, F08, F09, F11) from the ``e11ls_*`` tables, with the style of ``manuscript``.
The builders for the original weights are unchanged and still build the original record.
Nothing here recomputes a result. Every statement the paper makes from a figure is checked
with ``_require`` before the figure is drawn, so a figure cannot be built on tables that do
not show it.

Inputs:  a folder of ``e11ls_*.csv`` tables written by ``kc label-shift --scheme label_shift``.
Outputs: five figures (PDF + PNG) and ``figures_manifest.json`` (SHA-256 of each source table).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .manuscript import (
    CRITICAL,
    GOOD_TEXT,
    GRID,
    INK2,
    LEARNER_LABEL,
    LEARNERS,
    MARK,
    S1,
    S2,
    S3,
    S5,
    SURFACE,
    TEXT_IN,
    _git,
    _interval,
    _lvl,
    _nominal_line,
    _panel_title,
    _require,
    _row,
    _style,
    _write_text,
)
from .robustness import RESTORED, restoration_verdict

NAIVE, SPLIT, CQR = "E10_naive_official", "E11_weighted_label_shift", "E12_cqr_weighted_label_shift"


class Figures:
    def __init__(self, cfg: Config, tables: Path, out: Path):
        self.prim, self.tables, self.out = float(cfg.power.nominal_coverage_primary), Path(tables), Path(out)
        self.sources: dict[str, dict[str, str]] = {}
        self.plt = _style()
        self._now: dict[str, str] = {}

    def table(self, name: str) -> pd.DataFrame:
        path = self.tables / f"e11ls_{name}.csv"
        self._now[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        return pd.read_csv(path, index_col=0, float_precision="round_trip")

    def save(self, ident: str, fig) -> None:
        self.out.mkdir(parents=True, exist_ok=True)
        for ext, meta in (("pdf", {"CreationDate": None}), ("png", {"Software": None})):
            tmp = self.out / f"{ident}.tmp.{ext}"
            fig.savefig(tmp, bbox_inches="tight", metadata=meta)
            tmp.replace(self.out / f"{ident}.{ext}")
        self.plt.close(fig)
        self.sources[ident], self._now = self._now, {}


def f04(b: Figures) -> None:
    """Two-sided coverage at the primary level, and its robustness to mission clustering."""
    c, cb, vd = b.table("e9e11_coverage"), b.table("e17_h1_cluster_bootstrap"), b.table("e17_h1_gate2_verdict")
    p = c[(c["sided"] == "two") & np.isclose(c["nominal"], b.prim)]
    rb = cb[(cb["sided"] == "two") & np.isclose(cb["nominal"], b.prim)]
    _require(len(vd) == 24 and bool((vd["verdict"] == RESTORED).all()), "restored in all 12 cells under both schemes")
    fig, (a, bb) = b.plt.subplots(1, 2, figsize=(TEXT_IN, 2.85), sharey=True, gridspec_kw={"width_ratios": [1, 1.25]})
    for j, (meth, colour, mk, lab) in enumerate(((NAIVE, S1, MARK[0], "Naive"), (SPLIT, S2, MARK[1], "Weighted"))):
        g = p[p["method"] == meth].set_index("learner").reindex(LEARNERS)
        _interval(a, np.arange(len(LEARNERS)) + (j - 0.5) * 0.26, g["coverage_mean"], g["cp_lo_mean"], g["cp_hi_mean"],
                  axis="y", colour=colour, marker=mk)
        h = rb[rb["method"] == meth].set_index("learner").reindex(LEARNERS)
        _require(bool(np.allclose(h["coverage"], g["coverage_mean"], atol=1e-9)), "both panels show the same coverage")
        for k, scheme in enumerate(("iid", "cluster")):
            _interval(bb, np.arange(len(LEARNERS)) + (j - 0.5) * 0.42 + (k - 0.5) * 0.19, h["coverage"],
                      h[f"{scheme}_lo"], h[f"{scheme}_hi"], axis="y", colour=colour, marker=mk,
                      hollow=scheme == "cluster", label=lab if scheme == "iid" else f"{lab}, resampled by mission")
    for ax in (a, bb):
        _nominal_line(ax, b.prim)
        ax.set_xticks(np.arange(len(LEARNERS)))
        ax.set_xticklabels([LEARNER_LABEL[x].replace("persistence", "Persistence") for x in LEARNERS])
        ax.set_xlim(-0.5, len(LEARNERS) - 0.5)
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", length=0)
    a.set_ylabel(f"Coverage (nominal {_lvl(b.prim)} dashed)")
    _panel_title(a, "(a) 95% Clopper–Pearson intervals")
    _panel_title(bb, "(b) 95% bootstrap intervals, by event and by mission")
    fig.tight_layout(w_pad=1.5, rect=(0, 0.13, 1, 1))
    fig.legend(*bb.get_legend_handles_labels(), frameon=False, loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.0),
               columnspacing=2.5)
    b.save("F04_gate2_headline", fig)


def f07(b: Figures) -> None:
    """Coverage as the covariance behind the labels is rescaled (convention C0)."""
    cov, trend = b.table("e14c0_coverage"), b.table("e14c0_trend")
    c9 = cov[np.isclose(cov["nominal"], b.prim)]
    curve = c9[(c9["population"] == "m7_high_risk") & (c9["method"] == SPLIT) & (c9["learner"] == "persistence")]
    _require(curve["coverage_mean"].nunique() == 1 and len(curve) == 14, "the primary curve is flat in both label arms")
    whole = c9[(c9["arm"] == "direct") & (c9["population"] == "m7_all")]
    tr = trend[(trend["arm"] == "direct") & (trend["population"] == "m7_all") & np.isclose(trend["nominal"], b.prim)]
    series = [(SPLIT, "persistence", "Weighted, persistence", S5, MARK[3]), (SPLIT, "gbm", "Weighted, GBM", S2, MARK[1]),
              (CQR, "gbm", "Weighted CQR, GBM", S3, MARK[2]), (NAIVE, "gbm", "Naive, GBM", S1, MARK[0])]
    for meth, lrn, *_ in series[1:]:
        _require(float(_row(tr, method=meth, learner=lrn).spearman_rho) == -1.0, f"{meth}/{lrn} monotone decreasing")
    fig, (a, c) = b.plt.subplots(1, 2, figsize=(TEXT_IN, 3.0), sharey=True, gridspec_kw={"width_ratios": [1, 1.25]})
    for j, arm in enumerate(("direct", "anchored")):
        g = curve[curve["arm"] == arm].sort_values("scale")
        _interval(a, g["scale"] + (j - 0.5) * 0.07, g["coverage_mean"], g["cp_lo_mean"], g["cp_hi_mean"], axis="y",
                  colour=S5, marker=MARK[3], hollow=arm == "anchored", label=f"{arm.capitalize()} labels")
    a.text(0.5, 0.46, f"{curve['coverage_mean'].iloc[0]:.3f} at all {curve['scale'].nunique()} scales,\n"
           "identical for both label sets", transform=a.transAxes, ha="center", va="top", fontsize=7.5, color=INK2,
           linespacing=1.35)
    _panel_title(a, f"(a) High-risk events (n = {int(curve['n'].iloc[0])})")
    for j, (meth, lrn, lab, colour, mk) in enumerate(series):
        g = whole[(whole["method"] == meth) & (whole["learner"] == lrn)].sort_values("scale")
        _interval(c, g["scale"] + (j - 1.5) * 0.02, g["coverage_mean"], g["cp_lo_mean"], g["cp_hi_mean"], axis="y",
                  colour=colour, marker=mk, line="-", ms=5, label=lab)
    _panel_title(c, f"(b) All events (n = {int(whole['n'].iloc[0]):,}), direct labels")
    for ax in (a, c):
        _nominal_line(ax, b.prim)
        ax.set_xlabel("Covariance scale s")
        ax.set_xticks(sorted(whole["scale"].unique()))
        ax.grid(axis="x", visible=False)
    a.set_ylabel(f"Coverage (nominal {_lvl(b.prim)} dashed)")
    a.set_ylim(0.76, 1.0)
    fig.tight_layout(w_pad=1.5, rect=(0, 0.13, 1, 1))
    for ax, ncol in ((a, 1), (c, 2)):
        box = ax.get_position()
        fig.legend(*ax.get_legend_handles_labels(), frameon=False, loc="upper center", ncol=ncol,
                   bbox_to_anchor=((box.x0 + box.x1) / 2, 0.145), columnspacing=1.5)
    b.save("F07_label_noise_sensitivity", fig)


def f08(b: Figures) -> None:
    """Coverage over all events against coverage on the high-risk events."""
    cov = b.table("e14c0_coverage")
    get = lambda arm, pop, m, lrn: _row(cov, arm=arm, population=pop, method=m, learner=lrn, nominal=b.prim, scale=1.0)   # noqa: E731
    methods = [(SPLIT, "persistence", "Weighted\npersistence"), (SPLIT, "gbm", "Weighted\nGBM"),
               (CQR, "gbm", "Weighted\nCQR (GBM)")]
    series = [("All events", INK2, MARK[3], False, "direct", "m7_all"),
              ("High-risk, anchored labels", S5, MARK[0], False, "anchored", "m7_high_risk"),
              ("High-risk, direct labels", S5, MARK[0], True, "direct", "m7_high_risk")]
    for arm in ("anchored", "direct"):
        hi = max(get(arm, "m7_high_risk", m, x).boot_hi_mean for m, x, _ in methods[1:])
        _require(hi < min(b.prim, get(arm, "m7_high_risk", *methods[0][:2]).boot_lo_mean),
                 "the learned models' high-risk intervals lie below nominal and below persistence's")
    fig, ax = b.plt.subplots(figsize=(TEXT_IN * 0.75, 2.75))
    y = np.arange(len(methods))[::-1]
    for j, (lab, colour, mk, hollow, arm, pop) in enumerate(series):
        rs = [get(arm, pop, m, x) for m, x, _ in methods]
        _interval(ax, [r.coverage_mean for r in rs], y + (1 - j) * 0.24, [r.boot_lo_mean for r in rs],
                  [r.boot_hi_mean for r in rs], axis="x", colour=colour, marker=mk, hollow=hollow, label=lab,
                  ms=5 if mk == MARK[3] else 6.5)
    _nominal_line(ax, b.prim, horizontal=False)
    for edge in y[:-1] - 0.5:
        ax.axhline(edge, color=GRID, lw=0.8, zorder=0)
    ax.set_yticks(y)
    ax.set_yticklabels([m[2] for m in methods])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set(xlabel=f"Coverage (nominal {_lvl(b.prim)} dashed)", xlim=(0, 1.02), ylim=(-0.5, len(methods) - 0.5))
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.0),
               columnspacing=1.4, handletextpad=0.5)
    b.save("F08_high_risk_conditional_coverage", fig)


def f09(b: Figures) -> None:
    """Missed high-risk events at a matched alert budget."""
    dec, cls, alerts, bud = b.table("e15_decisions"), b.table("e15b_classification"), b.table("e15b_alerts"), b.table("e15b_budgets")
    K = int(bud.loc[bud["primary"], "K"].iloc[0])
    s = dec[(dec["budget"] == "prevalence_matched") & np.isclose(dec["nominal"], b.prim)]
    inc = cls[cls["structural_class"].isin(["translation_of_point", "strictly_increasing_in_point"])]
    _require(len(inc) == 16 and bool(inc["strictly_increasing_in_point_all"].all())
             and int(inc[["order_violations_vs_point_max", "tie_violations_vs_point_max"]].to_numpy().sum()) == 0,
             "all 16 split-conformal arms are strictly increasing in the point prediction")
    ta = alerts[alerts["method"].isin(set(inc["method"]))]
    _require(len(ta) == 192 and bool((ta["max_abs_alert_difference_vs_point"] == 0).all()), "192 identical alert sets")
    klass = {"point": ("Point prediction", INK2, MARK[3], True), "E10_naive_upper": ("Naive conformal bound", S1, MARK[0], False),
             f"{SPLIT}_upper": ("Weighted conformal bound", S2, MARK[1], False),
             f"{CQR}_upper": ("Weighted CQR bound", S3, MARK[2], False), "E8_bayes_upper": ("Bayesian bound", S5, "v", False)}
    fig, ax = b.plt.subplots(figsize=(TEXT_IN * 0.75, 3.7))
    pos, ticks, edges, handles = 0.0, [], [], {}
    for lrn in LEARNERS:
        g = s[s["learner"] == lrn].set_index("method")
        present = [m for m in klass if m in g.index]
        ys = pos - np.arange(len(present))
        for yy, meth in zip(ys, present, strict=True):
            lab, colour, mk, hollow = klass[meth]
            r = g.loc[meth]
            handles.setdefault(lab, _interval(ax, r.missed_high_risk, yy, r.missed_high_risk_lo, r.missed_high_risk_hi,
                                              axis="x", colour=colour, marker=mk, hollow=hollow))
        ticks.append(float(ys.mean()))
        pos = ys[-1] - 2.0
        edges.append(ys[-1] - 1.0)
    _require(set(handles) == {k[0] for k in klass.values()}, "every construction is drawn")
    for edge in edges[:-1]:
        ax.axhline(edge, color=GRID, lw=0.8, zorder=0)
    ax.set_yticks(ticks)
    ax.set_yticklabels([LEARNER_LABEL[x].replace("persistence", "Persistence") for x in LEARNERS])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    nhr = int(s["n_high_risk"].iloc[0])
    ax.set(xlabel=f"High-risk events missed at K = {K} alerts (of {nhr})", xlim=(0, nhr), ylim=(edges[-1], 1.0))
    fig.tight_layout(rect=(0, 0.115, 1, 1))
    order = [k[0] for k in klass.values()]
    fig.legend([handles[k] for k in order], order, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.0),
               columnspacing=1.4, handletextpad=0.5)
    b.save("F09_rank_invariance", fig)


def f11(b: Figures) -> None:
    """Naive against weighted coverage: {split, CQR} x {two-sided, one-sided}, GBM."""
    mx = b.table("e17_coverage_restoration_matrix")
    for r in mx.itertuples():
        v = restoration_verdict(r.naive_lo, r.naive_hi, r.weighted_lo, r.weighted_hi, r.nominal)["verdict"]
        _require(v == r.verdict == RESTORED, f"{r.family}/{r.sided} restored")
    fig, axes = b.plt.subplots(2, 2, figsize=(TEXT_IN * 0.8, 3.4), sharex=True, sharey=True)
    for i, f in enumerate(("split conformal", "CQR")):
        for j, s in enumerate(("two", "upper")):
            ax, r = axes[i, j], _row(mx, family=f, sided=s)
            for k, (arm, colour, mk) in enumerate((("naive", S1, MARK[0]), ("weighted", S2, MARK[1]))):
                v = r[f"{arm}_coverage"]
                _interval(ax, v, 1 - k, r[f"{arm}_lo"], r[f"{arm}_hi"], axis="x", colour=colour, marker=mk, ms=6)
                ax.annotate(f"{v:.3f}", (v, 1 - k), xytext=(0, 6), textcoords="offset points", ha="center", va="bottom",
                            fontsize=7.5, color=INK2, zorder=4, bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 0.8})
            _nominal_line(ax, b.prim, horizontal=False)
            ax.set_yticks([1, 0])
            ax.set_yticklabels(["Naive", "Weighted"])
            ax.set_ylim(-0.5, 2.15)
            ax.tick_params(axis="y", length=0)
            ax.grid(axis="y", visible=False)
            _panel_title(ax, f"{'Split conformal' if i == 0 else 'CQR'}, {'two-sided' if s == 'two' else 'one-sided'}")
            ok = r.verdict == RESTORED
            ax.text(0.02, 0.98, ("✓ " if ok else "✗ ") + r.verdict.capitalize(), transform=ax.transAxes, va="top",
                    ha="left", fontsize=7.5, color=GOOD_TEXT if ok else CRITICAL)
    axes[1, 0].set_xlim(mx["naive_lo"].min() - 0.008, mx["weighted_hi"].max() + 0.008)
    for ax in axes[1]:
        ax.set_xlabel(f"Coverage (nominal {_lvl(b.prim)} dashed)")
    fig.tight_layout(w_pad=1.8, h_pad=1.4)
    b.save("F11_restoration_matrix", fig)


def build(cfg: Config, tables: Path, out: Path) -> dict:
    """Draw the five figures and write the manifest that names each figure's source tables."""
    b = Figures(cfg, tables, out)
    for f in (f04, f07, f08, f09, f11):
        f(b)
    manifest = {"command": "kc manuscript-label-shift", "config_hash": cfg.config_hash,
                "builder_git_commit": _git("rev-parse", "HEAD"),
                "builder_tree_clean": _git("status", "--porcelain", "--untracked-files=no") == "",
                "source_sha256": b.sources}
    _write_text(Path(out) / "figures_manifest.json", json.dumps(manifest, indent=2) + "\n")
    return manifest
