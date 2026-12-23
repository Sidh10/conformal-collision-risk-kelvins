### Machinery validation on the exchangeable self-split (E9), both sidednesses

| learner | sided | nominal | n | coverage [95% CP CI] | gap (pp) | CI contains nominal |
|---|---|---|---|---|---|---|
| GBM | two | 0.8 | 2388 | 0.7882 [0.7713, 0.8045] | -1.18 | True |
| GBM | two | 0.9 | 2388 | 0.9080 [0.8957, 0.9193] | 0.8 | True |
| GBM | two | 0.95 | 2388 | 0.9608 [0.9522, 0.9682] | 1.08 | False |
| GRU | two | 0.8 | 2388 | 0.7976 [0.7809, 0.8135] | -0.24 | True |
| GRU | two | 0.9 | 2388 | 0.9033 [0.8907, 0.9148] | 0.33 | True |
| GRU | two | 0.95 | 2388 | 0.9580 [0.9491, 0.9657] | 0.8 | True |
| MC-dropout | two | 0.8 | 2388 | 0.7919 [0.7750, 0.8080] | -0.81 | True |
| MC-dropout | two | 0.9 | 2388 | 0.9002 [0.8875, 0.9119] | 0.02 | True |
| MC-dropout | two | 0.95 | 2388 | 0.9552 [0.9461, 0.9631] | 0.52 | True |
| persistence | two | 0.8 | 2388 | 0.7998 [0.7832, 0.8157] | -0.02 | True |
| persistence | two | 0.9 | 2388 | 0.8982 [0.8854, 0.9101] | -0.18 | True |
| persistence | two | 0.95 | 2388 | 0.9539 [0.9447, 0.9620] | 0.39 | True |
| GBM | upper | 0.8 | 2388 | 0.8007 [0.7841, 0.8165] | 0.07 | True |
| GBM | upper | 0.9 | 2388 | 0.8918 [0.8787, 0.9040] | -0.82 | True |
| GBM | upper | 0.95 | 2388 | 0.9499 [0.9404, 0.9583] | -0.01 | True |
| GRU | upper | 0.8 | 2388 | 0.7970 [0.7803, 0.8130] | -0.3 | True |
| GRU | upper | 0.9 | 2388 | 0.8988 [0.8860, 0.9106] | -0.12 | True |
| GRU | upper | 0.95 | 2388 | 0.9481 [0.9384, 0.9566] | -0.19 | True |
| MC-dropout | upper | 0.8 | 2388 | 0.7942 [0.7775, 0.8103] | -0.58 | True |
| MC-dropout | upper | 0.9 | 2388 | 0.8929 [0.8798, 0.9051] | -0.71 | True |
| MC-dropout | upper | 0.95 | 2388 | 0.9506 [0.9411, 0.9589] | 0.06 | True |
| persistence | upper | 0.8 | 2388 | 0.9376 [0.9271, 0.9470] | 13.76 | False |
| persistence | upper | 0.9 | 2388 | 0.9376 [0.9271, 0.9470] | 3.76 | False |
| persistence | upper | 0.95 | 2388 | 0.9485 [0.9389, 0.9570] | -0.15 | True |

**Figure 3.** Machinery validation (E9) on the exchangeable self-split (n = 2,388 events, 3 seeds), where unweighted split conformal should cover at nominal. (a) Two-sided: largest |gap| 1.18 pp (GBM at 80%); the 95% Clopper–Pearson interval contains nominal in 11 of 12 cells — the exception, GBM at 95%, over-covers by 1.08 pp. (b) One-sided, learned models: largest |gap| 0.82 pp (GBM at 90%); the 95% Clopper–Pearson interval contains nominal in 9 of 9 cells. Persistence's one-sided bound is degenerate even here — coverage 0.9376 at both 80% and 90% — because a large share of its signed residuals are exactly zero (Gate 2 diagnosis); its one-sided bounds are excluded from every coverage claim. On exchangeable data a deviation in either direction indicates a defect, so exactness is a two-sided question (Figure 12). Error bars: 95% Clopper–Pearson intervals (seed-averaged).
