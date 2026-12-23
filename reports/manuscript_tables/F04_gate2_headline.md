### Gate 2 headline: naive vs rule-weighted two-sided coverage, and its robustness to clustering

| learner | nominal | n | naive coverage [95% CP CI] | weighted coverage [95% CP CI] | naive median width | weighted median width | verdict (coverage ≥ nominal) |
|---|---|---|---|---|---|---|---|
| persistence | 0.8 | 2167 | 0.7268 [0.7075, 0.7455] | 0.8246 [0.8080, 0.8404] | 15.8 | 31.9 | RESTORED |
| persistence | 0.9 | 2167 | 0.8579 [0.8425, 0.8723] | 0.9262 [0.9143, 0.9368] | 33.6 | 43.4 | RESTORED |
| persistence | 0.95 | 2167 | 0.9266 [0.9148, 0.9373] | 0.9815 [0.9749, 0.9868] | 43.5 | 48.3 | RESTORED |
| GBM | 0.8 | 2167 | 0.7204 [0.7009, 0.7392] | 0.7828 [0.7648, 0.8000] | 10.2 | 14.6 | not restored |
| GBM | 0.9 | 2167 | 0.8363 [0.8201, 0.8517] | 0.8957 [0.8821, 0.9083] | 18.6 | 23.6 | RESTORED |
| GBM | 0.95 | 2167 | 0.9149 [0.9024, 0.9263] | 0.9435 [0.9330, 0.9529] | 26 | 29.4 | RESTORED |
| GRU | 0.8 | 2167 | 0.7583 [0.7397, 0.7762] | 0.7991 [0.7816, 0.8158] | 11.8 | 15.1 | RESTORED |
| GRU | 0.9 | 2167 | 0.8586 [0.8433, 0.8730] | 0.9028 [0.8895, 0.9149] | 20.8 | 26.5 | RESTORED |
| GRU | 0.95 | 2167 | 0.9263 [0.9145, 0.9370] | 0.9574 [0.9480, 0.9655] | 29.4 | 35.2 | RESTORED |
| MC-dropout | 0.8 | 2167 | 0.7603 [0.7418, 0.7782] | 0.7979 [0.7803, 0.8146] | 13 | 15.8 | RESTORED |
| MC-dropout | 0.9 | 2167 | 0.8528 [0.8372, 0.8675] | 0.8963 [0.8827, 0.9088] | 21.1 | 25.5 | RESTORED |
| MC-dropout | 0.95 | 2167 | 0.9166 [0.9042, 0.9279] | 0.9479 [0.9376, 0.9568] | 28.3 | 32.6 | RESTORED |

**Figure 4.** Rule-derived weighting restores two-sided marginal coverage on the selection-biased official test set (n = 2,167). (a) At nominal 90%, naive split conformal's under-coverage is established for every base learner (interval wholly below nominal) and the rule-weighted version's is not. The pre-registered primary contrast (persistence) moves from 0.858 to 0.926 (McNemar exact p = 5.6e-45; 148 events uncovered → covered, 0 the reverse). (b) The headline is robust to clustering events by mission (18 missions): under both the iid and the mission-level cluster bootstrap, persistence's weighted interval lies wholly above nominal (lower bounds 0.9151 and 0.9087) and its naive interval wholly below. Across the 12 learner × level cells the two schemes agree in 11; the exception — GBM at 80% — is not an improvement in coverage: the weighted point estimate is below nominal under both schemes, and the cluster verdict passes only because its wider interval can no longer establish under-coverage. Verdict: RESTORED iff the naive interval's upper bound is below nominal and the weighted one's is not — the one-sided guarantee, coverage ≥ 1 − α, so over-coverage satisfies it.
