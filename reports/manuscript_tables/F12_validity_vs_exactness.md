### Two questions, two forms: validity under shift vs exactness on exchangeable data

| question | case | nominal | n | coverage [95% CP CI] | one-sided form (CI upper ≥ nominal) | containment form (CI contains nominal) | correct form for the question | forms disagree | CI wholly above nominal |
|---|---|---|---|---|---|---|---|---|---|
| validity under shift | weighted · persistence · 2-sided | 0.9 | 2167 | 0.9262 [0.9143, 0.9368] | True | False | one-sided | True | True |
| validity under shift | weighted · GBM · 2-sided | 0.9 | 2167 | 0.8957 [0.8821, 0.9083] | True | True | one-sided | False | False |
| validity under shift | naive · GBM · 2-sided | 0.9 | 2167 | 0.8363 [0.8201, 0.8517] | False | False | one-sided | False | False |
| exactness (exchangeable) | self-split · GBM · 2-sided | 0.9 | 2388 | 0.9080 [0.8957, 0.9193] | True | True | containment | False | False |
| exactness (exchangeable) | self-split · persistence · 1-sided | 0.8 | 2388 | 0.9376 [0.9271, 0.9470] | True | False | containment | True | True |

**Figure 12.** Two questions, two forms. *Validity under shift* asks whether a method meets its guarantee, coverage ≥ 1 − α — a one-sided bound for one-sided bounds and two-sided intervals alike — so it is tested as CI upper bound ≥ nominal, and over-coverage passes. *Exactness on exchangeable data* asks whether the implementation is right: unweighted split-conformal coverage lies in [1 − α, 1 − α + 1/(n + 1)] (n = 2,391: slack 0.042 pp), so a deviation in either direction signals a defect, and it is tested as CI contains nominal. The two forms can disagree only when the interval lies wholly above nominal (first and last rows). In the first, the containment form would fail a valid, conservative method — the error found and corrected in E17's restoration criterion. In the last, the containment form correctly flags a defect (persistence's degenerate one-sided scores) that the one-sided form would pass.
