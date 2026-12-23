### CQR: adaptive widths, and the effect of rule-weighting on two- and one-sided coverage (widths)

| nominal | cqr_median_width | split_median_width | cqr_width_sd | split_width_sd | width_ratio_cqr_over_split |
|---|---|---|---|---|---|
| 0.8 | 3.78 | 14.58 | 8.77 | 2.55e-15 | 0.2592 |
| 0.9 | 5.512 | 23.64 | 9.167 | 3.96e-15 | 0.2332 |
| 0.95 | 6.903 | 29.35 | 9.136 | 4.46e-15 | 0.2352 |

**Figure 6.** Conformalized quantile regression (E12; GBM quantile heads). (a) CQR adapts: its widths vary from event to event (per-event sd 9.2 log-units at 90%) where split-conformal widths are constant, and are 4.3× narrower in the median (5.5 vs 23.6 log-units, rule-weighted; 3-seed means; the scatter shows the median seed). (b, c) Rule-derived weighting lowers CQR coverage in both arms at every level — two-sided -1.62/-0.60/-1.37 pp, one-sided -5.55/-1.43/-2.06 pp at 80%/90%/95% — and the one-sided decrease is larger at every level (one-sided: lower in 9 of 9 level × seed cells). Among the CQR arms, only one-sided CQR gains a deficit it did not have: at 80% its naive interval [0.7989, 0.8320] shows none and its weighted interval [0.7418, 0.7782] lies wholly below nominal; two-sided naive CQR already under-covers there, so weighting deepens an existing deficit. Both arms share one quantile head and differ only in the calibration quantile, and coverage is monotone in it, so lower coverage implies a lower weighted quantile; why the rule weights lower it is not claimed. The unweighted self-test covers at nominal in both sidednesses, so the machinery is not at fault. 95% Clopper–Pearson intervals, 3 seeds, n = 2,167 official-test events.
