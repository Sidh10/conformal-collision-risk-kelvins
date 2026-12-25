### Rank invariance at a matched alert budget (E15) (matched_budget)

| method | learner | K | missed_high_risk | missed_high_risk_lo | missed_high_risk_hi |
|---|---|---|---|---|---|
| E10_naive_upper | GBM | 150 | 113 | 92.67 | 133.3 |
| E10_naive_upper | GRU | 150 | 101 | 82.33 | 120.7 |
| E10_naive_upper | MC-dropout | 150 | 101.7 | 83 | 121 |
| E10_naive_upper | persistence | 150 | 50 | 36.66 | 63.67 |
| E11_weighted_rule_upper | GBM | 150 | 113 | 92.67 | 133.3 |
| E11_weighted_rule_upper | GRU | 150 | 101 | 82.33 | 120.7 |
| E11_weighted_rule_upper | MC-dropout | 150 | 101.7 | 83 | 121 |
| E11_weighted_rule_upper | persistence | 150 | 50 | 36.66 | 63.67 |
| E12_cqr_weighted_rule_upper | GBM | 150 | 71.33 | 55.33 | 88.01 |
| E8_bayes_upper | MC-dropout | 150 | 101.3 | 83 | 120.7 |
| point | GBM | 150 | 113 | 92.67 | 133.3 |
| point | GRU | 150 | 101 | 82.33 | 120.7 |
| point | MC-dropout | 150 | 101.7 | 83 | 121 |
| point | persistence | 150 | 50 | 36.66 | 63.67 |

**Figure 9.** Rank invariance (Proposition 1). At a matched alert budget, a bound that is a strictly increasing function of the point prediction — here, the point plus one shared conformal quantile — raises exactly the point prediction's alerts, so calibrating it cannot change the decision. Empirically, all 16 translation-class arms (split and rule-weighted conformal, one-sided and two-sided, four learners) reproduce their point prediction's alert set exactly in all 192 budget × level comparisons (their markers line up with the point prediction's). Only constructions that re-rank events change the decision: CQR's quantile head (GBM: 71.3 vs 113.0 missed) and E8's event-specific dispersion (MC-dropout: 101.3 vs 101.7). Persistence's ranking misses the fewest (50.0 of 150): the ranking score decides, not the calibration. Of the 20 classified methods none contradicts Proposition 1. K = 150 alerts (the official high-risk count), nominal 90%, one-sided bounds, 3 seeds, 95% event-level bootstrap intervals.
