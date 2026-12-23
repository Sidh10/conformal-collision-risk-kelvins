### Bayesian baseline (E8): reliability on the official test set

| method | nominal | runs | empirical coverage [95% CP CI] | gap (pp) | sd across seeds | mean width (log10) | n events |
|---|---|---|---|---|---|---|---|
| MC-dropout | 0.8 | 3 | 0.7959 [0.7783, 0.8127] | -0.41 | 0.0036 | 16.12 | 2167 |
| MC-dropout | 0.9 | 3 | 0.8449 [0.8290, 0.8599] | -5.51 | 0.0042 | 20.7 | 2167 |
| MC-dropout | 0.95 | 3 | 0.8803 [0.8659, 0.8937] | -6.97 | 0.0036 | 24.66 | 2167 |
| deep ensemble | 0.8 | 1 | 0.7882 [0.7704, 0.8052] | -1.18 | — | 14.55 | 2167 |
| deep ensemble | 0.9 | 1 | 0.8422 [0.8261, 0.8573] | -5.78 | — | 18.67 | 2167 |
| deep ensemble | 0.95 | 1 | 0.8842 [0.8699, 0.8973] | -6.58 | — | 22.25 | 2167 |

**Figure 2.** The Bayesian baseline under-covers on the official test set, increasingly with the nominal level: MC-dropout (steelmanned — its hyperparameters were selected on validation coverage error) misses nominal by -0.41, -5.51 and -6.97 pp at 80/90/95% (3-seed mean), with mean 90% interval width 20.7 log-units; the deep ensemble behaves alike. PIT uniformity is rejected for every MC-dropout seed and for the ensemble (KS p between 5e-64 and 1e-48). Error bars: 95% Clopper–Pearson intervals (seed-averaged), n = 2,167 events. Figure 2b reproduces the E8 run's calibration audit as rendered.
