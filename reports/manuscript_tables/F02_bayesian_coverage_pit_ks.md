### Bayesian baseline (E8): reliability on the official test set (pit_ks)

| method | seed | KS statistic | KS p |
|---|---|---|---|
| MC-dropout | 42 | 0.183 | 5.27e-64 |
| MC-dropout | 43 | 0.1597 | 1e-48 |
| MC-dropout | 44 | 0.167 | 2.71e-53 |
| deep ensemble | -1 | 0.1688 | 1.78e-54 |

**Figure 2.** The Bayesian baseline under-covers on the official test set, increasingly with the nominal level: MC-dropout (steelmanned — its hyperparameters were selected on validation coverage error) misses nominal by -0.41, -5.51 and -6.97 pp at 80/90/95% (3-seed mean), with mean 90% interval width 20.7 log-units; the deep ensemble behaves alike. PIT uniformity is rejected for every MC-dropout seed and for the ensemble (KS p between 5e-64 and 1e-48). Error bars: 95% Clopper–Pearson intervals (seed-averaged), n = 2,167 events. Figure 2b reproduces the E8 run's calibration audit as rendered.
