### Threshold-rule operating curves on the extended grid, 2- and 3-day lead times (ceiling)

| readout | bound selections at the grid maximum |
|---|---|
| oracle_on_official_test_grid | 0.1019 |
| selected_on_self_test | 0.2685 |
| selected_on_self_test_rule_weighted | 0.6944 |
| unrestricted_oracle_on_official_test | 0 |

**Figure 10.** The threshold rule (alert when the score exceeds t) on the extended grid, at 2- and 3-day lead times, common population (n = 2,045 events, 138 high-risk), nominal 90%. Lines: each ranking score's full operating curve; markers: the grid thresholds (37 and 38 per horizon, 3 and 4 above t = -6); diamonds: the operational t = -6. A conformal bound that translates the point prediction moves along the point prediction's own curve (Proposition 1: P1a = P1b = P1c = 0 on all 168 translation-class rows) — calibration changes the operating point, not the curve — while CQR and the Bayesian bound trace curves of their own. Persistence is cheapest at both lead times and every cost ratio, deployable and oracle alike; the lowest deployable cost at 10:1 is persistence's point prediction at t = -6, 358 [255, 472] at 2 d and 392 [292, 500] at 3 d; every learner's best achievable (oracle) point-arm cost is higher at the longer lead time. The learned point predictions sit below the operational threshold (GBM at 2 d: 1.3 alerts at t = -6, missing 137.3 of 138), which is why the original grid, built from them, topped out at t = -6. Extending it with the bounds' own percentiles un-pinned the primary self-test read-out (26.9% of bound selections now at the grid maximum), but 69.4% of the rule-weighted read-out's bound selections still sit there: residual censoring, disclosed as a finding. Costs: 95% event-level bootstrap intervals, 3 seeds.
