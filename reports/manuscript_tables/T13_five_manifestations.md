### One dataset property, five independently measured consequences (qualitative)

| # | what | experiment | measured by | evidence (from that experiment's own table) | source table |
|---|---|---|---|---|---|
| — | The property: the official test set is enriched for high-risk events, by construction | E1 (Phase 0) | event-level prevalence, two-sample tests | high-risk prevalence 2.77% (train) vs 6.92% (test), 2.49× | e1_high_risk_prevalence |
| 1 | Point-prediction collapse: learned models regress toward the low-risk mass | E6/E7 (Phase 2) | official-test challenge loss L, 3 seeds | L: GBM 53.46 ± 17.60, GRU 6.39 ± 0.82, vs persistence 0.694 | e678_final_comparison |
| 2 | Conditional-coverage collapse on the high-risk stratum, far below the same methods' marginal coverage | E14 (Phase 4) | coverage on truly high-risk events, bootstrap CIs | at 90%: GBM 0.467, CQR 0.200, persistence 0.967 (n = 150) | e14_conditional_coverage_anomaly_ci |
| 3 | Ranking-quality collapse: at a matched budget the ranking decides, and persistence ranks best | E15 (Phase 5) | missed high-risk events at K = 150 alerts | missed of 150: persistence 50.0, GBM 113.0, GRU 101.0, MC-dropout 101.7 | e15_decision_cost_summary |
| 4 | Instrument distortion: a threshold grid built from the learned predictions has no resolution above the operational threshold | E15 expanded (Phase 5) | the threshold grid's construction | original (point-percentile) grid maximum = -6 at 2 d, -6 at 3 d — the operational t = -6 itself | e15c_grid |
| 5 | The fix is only partly available: extending the grid repairs one read-out, not the other | E15 extended grid (Phase 5) | share of bound selections at the grid maximum | primary self-test read-out 26.9%; rule-weighted read-out 69.4% | e15c_selection, e15c_grid |

**Table 13.** One dataset property, five consequences. Each row is measured by a different experiment with its own method, and each stands on its own evidence. The rows are deliberately not linked by a shared per-event statistic: the attempted quantitative link (E17, H3) was circular by construction — its diagnostic was definitionally tied to the memberships it was meant to predict — and was closed as an honest null, so no association, overlap or correlation figure is reported. The pattern is a qualitative synthesis.
