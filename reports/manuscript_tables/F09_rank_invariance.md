### Rank invariance at a matched alert budget (E15)

| method | learner | sided | structural_class | strictly_increasing_in_point_all | order_violations_vs_point_max | kendall_tau_vs_point_min | verdict | missed_high_risk | missed_high_risk_point | max_abs_alert_difference_vs_point |
|---|---|---|---|---|---|---|---|---|---|---|
| E10_naive_upper | persistence | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 50 | 50 | 0 |
| E11_weighted_rule_upper | persistence | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 50 | 50 | 0 |
| E10_naive_two_sided_upper_edge | persistence | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 50 | 50 | 0 |
| E11_weighted_rule_two_sided_upper_edge | persistence | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 50 | 50 | 0 |
| E10_naive_upper | GBM | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 113 | 113 | 0 |
| E11_weighted_rule_upper | GBM | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 113 | 113 | 0 |
| E10_naive_two_sided_upper_edge | GBM | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 113 | 113 | 0 |
| E11_weighted_rule_two_sided_upper_edge | GBM | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 113 | 113 | 0 |
| E10_naive_upper | GRU | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101 | 101 | 0 |
| E11_weighted_rule_upper | GRU | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101 | 101 | 0 |
| E10_naive_two_sided_upper_edge | GRU | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101 | 101 | 0 |
| E11_weighted_rule_two_sided_upper_edge | GRU | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101 | 101 | 0 |
| E10_naive_upper | MC-dropout | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101.7 | 101.7 | 0 |
| E11_weighted_rule_upper | MC-dropout | upper | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101.7 | 101.7 | 0 |
| E10_naive_two_sided_upper_edge | MC-dropout | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101.7 | 101.7 | 0 |
| E11_weighted_rule_two_sided_upper_edge | MC-dropout | two | translation_of_point | True | 0 | 1 | CONFIRMED - rank-identical to its point prediction | 101.7 | 101.7 | 0 |
| E12_cqr_weighted_rule_upper | GBM | upper | translation_of_quantile_head | False | 1126 | 0.6592 | CONFIRMED - rank-identical to its quantile head, not to the point prediction | 71.33 | 113 | 1 |
| E12_cqr_weighted_rule_two_sided_upper_edge | GBM | two | translation_of_quantile_head | False | 1095 | 0.6526 | CONFIRMED - rank-identical to its quantile head, not to the point prediction | 49.67 | 113 | 1 |
| E8_bayes_upper | MC-dropout | upper | event_specific_dispersion | False | 992 | 0.9711 | EMPIRICAL - NOT rank-identical to its point prediction | 101.3 | 101.7 | 1 |
| E8_bayes_two_sided_upper_edge | MC-dropout | two | event_specific_dispersion | False | 1006 | 0.965 | EMPIRICAL - NOT rank-identical to its point prediction | 101.3 | 101.7 | 1 |

**Figure 9.** Rank invariance (Proposition 1). At a matched alert budget, a bound that is a strictly increasing function of the point prediction — here, the point plus one shared conformal quantile — raises exactly the point prediction's alerts, so calibrating it cannot change the decision. Empirically, all 16 translation-class arms (split and rule-weighted conformal, one-sided and two-sided, four learners) reproduce their point prediction's alert set exactly in all 192 budget × level comparisons (their markers line up with the point prediction's). Only constructions that re-rank events change the decision: CQR's quantile head (GBM: 71.3 vs 113.0 missed) and E8's event-specific dispersion (MC-dropout: 101.3 vs 101.7). Persistence's ranking misses the fewest (50.0 of 150): the ranking score decides, not the calibration. Of the 20 classified methods none contradicts Proposition 1. K = 150 alerts (the official high-risk count), nominal 90%, one-sided bounds, 3 seeds, 95% event-level bootstrap intervals.
