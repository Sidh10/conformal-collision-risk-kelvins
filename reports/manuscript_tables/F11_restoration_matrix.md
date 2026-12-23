### Where the selection-bias correction works: {split, CQR} × {two-sided, one-sided}

| family | sided | nominal | n | naive_coverage | naive_lo | naive_hi | weighted_coverage | weighted_lo | weighted_hi | change_pp | verdict (coverage ≥ nominal) | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| split conformal | two | 0.9 | 2167 | 0.8363 | 0.8201 | 0.8517 | 0.8957 | 0.8821 | 0.9083 | 5.938 | RESTORED | E9/E11 |
| split conformal | upper | 0.9 | 2167 | 0.8503 | 0.8346 | 0.8651 | 0.8542 | 0.8386 | 0.8688 | 0.3846 | not restored | E9/E11 |
| CQR | two | 0.9 | 2167 | 0.8653 | 0.8502 | 0.8793 | 0.8593 | 0.844 | 0.8736 | -0.5999 | not restored | E12 |
| CQR | upper | 0.9 | 2167 | 0.8629 | 0.8477 | 0.8772 | 0.8486 | 0.8328 | 0.8635 | -1.431 | not restored | E17 (H2, new) |

**Figure 11.** Where the selection-bias correction works, nominal 90%, official test set (n = 2,167, GBM base learner). Rule-derived weighting restores coverage in 1 of 4 cells: two-sided split conformal (0.836 → 0.896). It does not restore one-sided split conformal (0.850 → 0.854), and it lowers CQR coverage in both sidednesses (two-sided 0.865 → 0.859; one-sided 0.863 → 0.849). Verdict: RESTORED iff the naive interval's upper bound is below nominal and the weighted one's is not (the one-sided guarantee coverage ≥ 1 − α). 95% Clopper–Pearson intervals, 3 seeds. Sources: split conformal E10/E11, two-sided CQR E12, one-sided CQR E17 (H2).
