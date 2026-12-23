### Label-noise sensitivity (E14) (trends)

| method | learner | nominal | slope_per_unit_scale | slope_lo | slope_hi | spearman_rho | n_grid | coverage_at_anchor | coverage_range_pp |
|---|---|---|---|---|---|---|---|---|---|
| E10_naive_official | GBM | 0.9 | -0.03689 | -0.041 | -0.03278 | -1 | 7 | 0.8286 | 4.369 |
| E10_naive_official | persistence | 0.9 | 0.02118 | 0.01809 | 0.02427 | 1 | 7 | 0.8533 | 2.584 |
| E11_weighted_rule | GBM | 0.9 | -0.03087 | -0.03407 | -0.02768 | -1 | 7 | 0.892 | 3.676 |
| E11_weighted_rule | persistence | 0.9 | 0.01318 | 0.01137 | 0.015 | 1 | 7 | 0.9239 | 1.707 |
| E12_cqr_weighted_rule | GBM | 0.9 | -0.05573 | -0.06571 | -0.04576 | -1 | 7 | 0.8566 | 6.522 |

**Figure 7.** Label-noise sensitivity (E14): coverage when the covariance behind each reported risk is rescaled by s ∈ [0.8, 2] and the labels recomputed (in the anchored arm, s = 1 reproduces the reported labels). (a) The pre-registered primary curve — rule-weighted conformal on persistence, truly high-risk events, nominal 90% — is flat at 0.9667 at all 7 scales, in both label arms. **This flatness reflects interval width, not robustness to label noise:** persistence's 90% intervals have median width 43.4 log-units (rule-weighted GBM 23.6, CQR 5.5), and (b) the methods with narrower intervals degrade monotonically under the same perturbation — rule-weighted, GBM 0.8965 → 0.8597 (slope -0.031 per unit s, 95% CI [-0.034, -0.028], Spearman ρ = -1.00); rule-weighted CQR, GBM 0.8696 → 0.8043 (slope -0.056 per unit s, 95% CI [-0.066, -0.046], Spearman ρ = -1.00); naive, GBM 0.8369 → 0.7933 (slope -0.037 per unit s, 95% CI [-0.041, -0.033], Spearman ρ = -1.00); persistence itself drifts slightly upward: 0.9197 → 0.9368 (slope +0.013 per unit s, 95% CI [+0.011, +0.015], Spearman ρ = +1.00). Error bars: 95% Clopper–Pearson intervals, 3 seeds; descriptive, no confirmatory test.
