### One-sided upper bounds: naive vs rule-weighted split conformal (learned models)

| learner | nominal | n | naive coverage [95% CP CI] | weighted coverage [95% CP CI] | change (pp) | verdict (coverage ≥ nominal) | weighted arm meets coverage ≥ nominal |
|---|---|---|---|---|---|---|---|
| GBM | 0.8 | 2167 | 0.8210 [0.8041, 0.8369] | 0.7590 [0.7404, 0.7768] | -6.2 | no deficit to restore | False |
| GBM | 0.9 | 2167 | 0.8503 [0.8346, 0.8651] | 0.8542 [0.8386, 0.8688] | 0.38 | not restored | False |
| GBM | 0.95 | 2167 | 0.9008 [0.8874, 0.9131] | 0.9220 [0.9099, 0.9330] | 2.12 | not restored | False |
| GRU | 0.8 | 2167 | 0.8210 [0.8041, 0.8369] | 0.7631 [0.7446, 0.7809] | -5.78 | no deficit to restore | False |
| GRU | 0.9 | 2167 | 0.8759 [0.8612, 0.8895] | 0.8697 [0.8548, 0.8836] | -0.62 | not restored | False |
| GRU | 0.95 | 2167 | 0.9162 [0.9037, 0.9275] | 0.9263 [0.9145, 0.9370] | 1.02 | not restored | False |
| MC-dropout | 0.8 | 2167 | 0.8091 [0.7919, 0.8255] | 0.7623 [0.7438, 0.7801] | -4.68 | no deficit to restore | False |
| MC-dropout | 0.9 | 2167 | 0.8702 [0.8553, 0.8840] | 0.8657 [0.8506, 0.8798] | -0.45 | not restored | False |
| MC-dropout | 0.95 | 2167 | 0.9136 [0.9009, 0.9250] | 0.9216 [0.9094, 0.9325] | 0.8 | not restored | False |

**Figure 5.** Rule-derived weighting does not restore one-sided upper-bound coverage for any learned model (official test set, n = 2,167). Under the same criterion as Figure 4: at 90% and 95% the naive bound under-covers and the weighted bound still does (6 of 9 cells: GBM 0.850 → 0.854; GBM 0.901 → 0.922; GRU 0.876 → 0.870; GRU 0.916 → 0.926; MC-dropout 0.870 → 0.866; MC-dropout 0.914 → 0.922). At 80% the naive bound shows no deficit, and the weighted bound's interval lies wholly below nominal (GBM 0.821 → 0.759; GRU 0.821 → 0.763; MC-dropout 0.809 → 0.762): there, weighting creates a one-sided deficit where there was none. The same one-sided code path covers at nominal on the exchangeable self-split (Figure 3b), so this is an effect of the shift, not of the implementation. Persistence is excluded: its one-sided bound is degenerate (Figure 3). 95% Clopper–Pearson intervals, 3 seeds.
