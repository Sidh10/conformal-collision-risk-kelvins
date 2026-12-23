### Gate 2 headline: naive vs rule-weighted two-sided coverage, and its robustness to clustering (robustness)

| learner | nominal | scheme | naive_coverage | weighted_coverage | naive_lo | naive_hi | weighted_lo | weighted_hi | verdict (coverage ≥ nominal) |
|---|---|---|---|---|---|---|---|---|---|
| GBM | 0.8 | iid | 0.7204 | 0.7828 | 0.7017 | 0.7387 | 0.7657 | 0.7997 | not restored |
| GBM | 0.8 | cluster | 0.7204 | 0.7828 | 0.6827 | 0.7556 | 0.752 | 0.8092 | RESTORED |
| GBM | 0.9 | iid | 0.8363 | 0.8957 | 0.8206 | 0.8513 | 0.8832 | 0.9076 | RESTORED |
| GBM | 0.9 | cluster | 0.8363 | 0.8957 | 0.8131 | 0.8567 | 0.8801 | 0.9082 | RESTORED |
| GBM | 0.95 | iid | 0.9149 | 0.9435 | 0.9037 | 0.9259 | 0.9339 | 0.9526 | RESTORED |
| GBM | 0.95 | cluster | 0.9149 | 0.9435 | 0.9018 | 0.9264 | 0.9311 | 0.952 | RESTORED |
| GRU | 0.8 | iid | 0.7583 | 0.7991 | 0.741 | 0.7759 | 0.7828 | 0.8146 | RESTORED |
| GRU | 0.8 | cluster | 0.7583 | 0.7991 | 0.73 | 0.7824 | 0.7726 | 0.8205 | RESTORED |
| GRU | 0.9 | iid | 0.8586 | 0.9028 | 0.8448 | 0.8719 | 0.8912 | 0.9143 | RESTORED |
| GRU | 0.9 | cluster | 0.8586 | 0.9028 | 0.8358 | 0.8756 | 0.8879 | 0.9128 | RESTORED |
| GRU | 0.95 | iid | 0.9263 | 0.9574 | 0.9159 | 0.9365 | 0.9499 | 0.9649 | RESTORED |
| GRU | 0.95 | cluster | 0.9263 | 0.9574 | 0.915 | 0.9345 | 0.952 | 0.9636 | RESTORED |
| MC-dropout | 0.8 | iid | 0.7603 | 0.7979 | 0.7442 | 0.7774 | 0.7826 | 0.8133 | RESTORED |
| MC-dropout | 0.8 | cluster | 0.7603 | 0.7979 | 0.7318 | 0.7849 | 0.7722 | 0.8191 | RESTORED |
| MC-dropout | 0.9 | iid | 0.8528 | 0.8963 | 0.8383 | 0.8663 | 0.8845 | 0.908 | RESTORED |
| MC-dropout | 0.9 | cluster | 0.8528 | 0.8963 | 0.8305 | 0.8705 | 0.8819 | 0.9092 | RESTORED |
| MC-dropout | 0.95 | iid | 0.9166 | 0.9479 | 0.906 | 0.9272 | 0.9395 | 0.9562 | RESTORED |
| MC-dropout | 0.95 | cluster | 0.9166 | 0.9479 | 0.9065 | 0.9253 | 0.9412 | 0.9537 | RESTORED |
| persistence | 0.8 | iid | 0.7268 | 0.8246 | 0.7079 | 0.7457 | 0.8085 | 0.8413 | RESTORED |
| persistence | 0.8 | cluster | 0.7268 | 0.8246 | 0.6664 | 0.7691 | 0.7761 | 0.8508 | RESTORED |
| persistence | 0.9 | iid | 0.8579 | 0.9262 | 0.8426 | 0.8736 | 0.9151 | 0.9372 | RESTORED |
| persistence | 0.9 | cluster | 0.8579 | 0.9262 | 0.8332 | 0.8776 | 0.9087 | 0.9397 | RESTORED |
| persistence | 0.95 | iid | 0.9266 | 0.9815 | 0.9156 | 0.9377 | 0.9755 | 0.9871 | RESTORED |
| persistence | 0.95 | cluster | 0.9266 | 0.9815 | 0.9087 | 0.9408 | 0.9719 | 0.9881 | RESTORED |

**Figure 4.** Rule-derived weighting restores two-sided marginal coverage on the selection-biased official test set (n = 2,167). (a) At nominal 90%, naive split conformal's under-coverage is established for every base learner (interval wholly below nominal) and the rule-weighted version's is not. The pre-registered primary contrast (persistence) moves from 0.858 to 0.926 (McNemar exact p = 5.6e-45; 148 events uncovered → covered, 0 the reverse). (b) The headline is robust to clustering events by mission (18 missions): under both the iid and the mission-level cluster bootstrap, persistence's weighted interval lies wholly above nominal (lower bounds 0.9151 and 0.9087) and its naive interval wholly below. Across the 12 learner × level cells the two schemes agree in 11; the exception — GBM at 80% — is not an improvement in coverage: the weighted point estimate is below nominal under both schemes, and the cluster verdict passes only because its wider interval can no longer establish under-coverage. Verdict: RESTORED iff the naive interval's upper bound is below nominal and the weighted one's is not — the one-sided guarantee, coverage ≥ 1 − α, so over-coverage satisfies it.
