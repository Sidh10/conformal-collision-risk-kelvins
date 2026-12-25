### Marginal vs high-risk-conditional coverage (E14, s = 1)

| population | arm | method | learner | n | n_seeds | coverage [95% bootstrap CI] | 95% CP CI |
|---|---|---|---|---|---|---|---|
| high-risk | anchored | E11_weighted_rule | GBM | 150 | 3 | 0.467 [0.387, 0.544] | [0.385, 0.550] |
| high-risk | direct | E11_weighted_rule | GBM | 150 | 3 | 0.500 [0.420, 0.580] | [0.417, 0.583] |
| high-risk | anchored | E11_weighted_rule | persistence | 150 | 3 | 0.967 [0.933, 0.993] | [0.924, 0.989] |
| high-risk | direct | E11_weighted_rule | persistence | 150 | 3 | 0.967 [0.933, 0.993] | [0.924, 0.989] |
| high-risk | anchored | E12_cqr_weighted_rule | GBM | 150 | 3 | 0.200 [0.138, 0.262] | [0.139, 0.273] |
| high-risk | direct | E12_cqr_weighted_rule | GBM | 150 | 3 | 0.269 [0.200, 0.340] | [0.200, 0.347] |
| all events | direct | E11_weighted_rule | persistence | 2167 | 3 | 0.924 [0.912, 0.935] | [0.912, 0.935] |
| all events | direct | E11_weighted_rule | GBM | 2167 | 3 | 0.892 [0.879, 0.905] | [0.878, 0.905] |
| all events | direct | E12_cqr_weighted_rule | GBM | 2167 | 3 | 0.857 [0.842, 0.871] | [0.841, 0.871] |

**Figure 8.** Marginal coverage can hide subgroup failure, and here it does. At nominal 90% (s = 1, 3 seeds), coverage over all 2,167 official-test events is 0.924, 0.892, 0.857 for rule-weighted persistence, GBM and CQR respectively; conditional on the 150 truly high-risk events it is 0.467 [0.387, 0.544] for GBM and 0.200 [0.138, 0.262] for CQR (anchored labels; direct: 0.500 [0.420, 0.580] and 0.269 [0.200, 0.340]), against 0.967 [0.933, 0.993] for persistence's far wider intervals. Conformal prediction guarantees marginal, not conditional, coverage, and group-conditional claims were dropped at Gate 1 for lack of power, so the conditional shortfall is a disclosed and characterised limitation of the narrow, informative methods — a separate question from whether their marginal guarantee holds (it does for rule-weighted split conformal, Figure 4; it does not for rule-weighted CQR, Figures 6 and 11). 95% event-level percentile-bootstrap intervals (seed-averaged; for all events, about as wide as the marker); descriptive, not tested against nominal.
