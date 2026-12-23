### Threshold-rule operating curves on the extended grid, 2- and 3-day lead times

| horizon_days | learner | method | sided | n_alerts | missed_high_risk | missed_high_risk_lo | missed_high_risk_hi | unnecessary_maneuvers | unnecessary_maneuvers_lo | unnecessary_maneuvers_hi | n_high_risk | deployable t (10:1) | deployable cost (10:1) | deployable cost lo | deployable cost hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | GBM | E10_naive_two_sided_upper_edge | two | 188.3 | 93.33 | 75 | 112.3 | 143.7 | 121.7 | 166.7 | 138 | -1.262 | 1272 | 1067 | 1491 |
| 2 | GBM | E10_naive_upper | upper | 45.33 | 123.3 | 103.3 | 145 | 30.67 | 20.33 | 42 | 138 | -4.483 | 1321 | 1114 | 1538 |
| 2 | GBM | E11_weighted_rule_two_sided_upper_edge | two | 293.3 | 62 | 47.99 | 77.67 | 217.3 | 190.7 | 245.3 | 138 | 2.866 | 1326 | 1119 | 1543 |
| 2 | GBM | E11_weighted_rule_upper | upper | 51 | 122.3 | 102.3 | 143.7 | 35.33 | 24.33 | 47 | 138 | -4.483 | 1299 | 1094 | 1519 |
| 2 | GBM | E12_cqr_weighted_rule_two_sided_upper_edge | two | 136.7 | 45.67 | 33 | 59.01 | 44.33 | 32.33 | 57.67 | 138 | -6 | 501 | 373.3 | 632.7 |
| 2 | GBM | E12_cqr_weighted_rule_upper | upper | 66.33 | 91.67 | 74 | 110.3 | 20 | 12 | 29 | 138 | -6.457 | 807.3 | 652.3 | 980.7 |
| 2 | GBM | point | point | 1.333 | 137.3 | 116 | 160 | 0.6667 | 0 | 2 | 138 | -8.387 | 1335 | 1127 | 1557 |
| 2 | GRU | E10_naive_two_sided_upper_edge | two | 249.7 | 71.33 | 55.67 | 88 | 183 | 159 | 208.3 | 138 | 1.49 | 1185 | 989 | 1396 |
| 2 | GRU | E10_naive_upper | upper | 133.7 | 92.33 | 74.67 | 111 | 88 | 70.33 | 106.7 | 138 | -4.483 | 1090 | 906.7 | 1287 |
| 2 | GRU | E11_weighted_rule_two_sided_upper_edge | two | 329.7 | 57.33 | 43 | 72.34 | 249 | 220.3 | 277.7 | 138 | 2.866 | 1100 | 915.3 | 1295 |
| 2 | GRU | E11_weighted_rule_upper | upper | 117.7 | 97.67 | 79.99 | 117.3 | 77.33 | 60.67 | 94.33 | 138 | -4.483 | 1118 | 931 | 1318 |
| 2 | GRU | point | point | 10.67 | 133 | 112 | 155.3 | 5.667 | 1.667 | 10.67 | 138 | -9.794 | 1137 | 946 | 1340 |
| 2 | MC-dropout | E10_naive_two_sided_upper_edge | two | 223 | 81.67 | 64.67 | 99.67 | 166.7 | 143 | 191.3 | 138 | -1.262 | 1155 | 962.6 | 1357 |
| 2 | MC-dropout | E10_naive_upper | upper | 106 | 103 | 84.33 | 122.3 | 71 | 54.99 | 87.67 | 138 | -5.494 | 1120 | 930.7 | 1312 |
| 2 | MC-dropout | E11_weighted_rule_two_sided_upper_edge | two | 295 | 65 | 49.99 | 80.67 | 222 | 195.7 | 250 | 138 | 2.866 | 1265 | 1061 | 1477 |
| 2 | MC-dropout | E11_weighted_rule_upper | upper | 95 | 106.3 | 87.33 | 126.3 | 63.33 | 48.33 | 78.69 | 138 | -4.989 | 1183 | 989.6 | 1387 |
| 2 | MC-dropout | E8_bayes_two_sided_upper_edge | two | 201.3 | 86.33 | 69 | 104.7 | 149.7 | 127.3 | 173.3 | 138 | -1.262 | 1210 | 1013 | 1414 |
| 2 | MC-dropout | E8_bayes_upper | upper | 126.7 | 97.67 | 79.66 | 116.7 | 86.33 | 69.33 | 104.7 | 138 | -3.409 | 1202 | 1006 | 1406 |
| 2 | MC-dropout | point | point | 2 | 138 | 117 | 160.7 | 2 | 0.3333 | 4.333 | 138 | -10.49 | 1219 | 1023 | 1423 |
| 2 | persistence | E10_naive_two_sided_upper_edge | two | 839 | 5 | 1 | 10 | 706 | 662.7 | 749 | 138 | 2.866 | 541 | 480.3 | 608 |
| 2 | persistence | E11_weighted_rule_two_sided_upper_edge | two | 907 | 4 | 1 | 8 | 773 | 731 | 816.7 | 138 | 2.866 | 699 | 639.6 | 765.7 |
| 2 | persistence | point | point | 166 | 30 | 19.67 | 41.01 | 58 | 43.67 | 72.67 | 138 | -6 | 358 | 255 | 472 |
| 3 | GBM | E10_naive_two_sided_upper_edge | two | 255.3 | 81.33 | 64.67 | 98.68 | 198.7 | 172.7 | 224.7 | 138 | 0.8024 | 1318 | 1112 | 1540 |
| 3 | GBM | E10_naive_upper | upper | 68.67 | 118.7 | 99.32 | 140 | 49.33 | 36 | 63.67 | 138 | -2.876 | 1332 | 1127 | 1556 |
| 3 | GBM | E11_weighted_rule_two_sided_upper_edge | two | 325 | 67 | 51.67 | 83 | 254 | 225.3 | 283.3 | 138 | 0.8024 | 1271 | 1071 | 1486 |
| 3 | GBM | E11_weighted_rule_upper | upper | 52.67 | 124.7 | 104.3 | 146.3 | 39.33 | 27.67 | 52 | 138 | -5.667 | 1293 | 1090 | 1512 |
| 3 | GBM | E12_cqr_weighted_rule_two_sided_upper_edge | two | 57 | 109.7 | 90.67 | 129.3 | 28.67 | 18.99 | 39.67 | 138 | -6 | 1125 | 933 | 1324 |
| 3 | GBM | E12_cqr_weighted_rule_upper | upper | 40.33 | 114 | 94 | 134.7 | 16.33 | 8.667 | 24.67 | 138 | -6.731 | 937.7 | 763.3 | 1120 |
| 3 | GBM | point | point | 1.333 | 137.3 | 116.3 | 160 | 0.6667 | 0 | 1.667 | 138 | -11.28 | 1296 | 1092 | 1514 |
| 3 | GRU | E10_naive_two_sided_upper_edge | two | 316 | 77 | 60.67 | 94.33 | 255 | 226.3 | 284 | 138 | 0.8024 | 1289 | 1085 | 1505 |
| 3 | GRU | E10_naive_upper | upper | 148 | 108.3 | 89 | 129 | 118.3 | 98.33 | 139.7 | 138 | -3.955 | 1262 | 1066 | 1476 |
| 3 | GRU | E11_weighted_rule_two_sided_upper_edge | two | 391 | 63.67 | 48.67 | 79.67 | 316.7 | 285 | 349 | 138 | 2.829 | 1287 | 1083 | 1501 |
| 3 | GRU | E11_weighted_rule_upper | upper | 96.33 | 119 | 99.32 | 140.3 | 77.33 | 61.33 | 95.33 | 138 | -4.283 | 1308 | 1104 | 1525 |
| 3 | GRU | point | point | 6 | 136.3 | 115.3 | 159 | 4.333 | 0.6667 | 9 | 138 | -11.01 | 1309 | 1107 | 1526 |
| 3 | MC-dropout | E10_naive_two_sided_upper_edge | two | 318 | 78.67 | 62 | 96 | 258.7 | 229.7 | 288.7 | 138 | 0.8024 | 1284 | 1086 | 1501 |
| 3 | MC-dropout | E10_naive_upper | upper | 149 | 108 | 89.33 | 128.7 | 119 | 98.67 | 140 | 138 | -2.876 | 1318 | 1115 | 1536 |
| 3 | MC-dropout | E11_weighted_rule_two_sided_upper_edge | two | 363.3 | 71.67 | 56.33 | 88.67 | 297 | 266.3 | 328.7 | 138 | 0.8024 | 1241 | 1048 | 1452 |
| 3 | MC-dropout | E11_weighted_rule_upper | upper | 90.33 | 121.7 | 102.3 | 143 | 74 | 58 | 91 | 138 | -5.667 | 1309 | 1107 | 1528 |
| 3 | MC-dropout | E8_bayes_two_sided_upper_edge | two | 262.3 | 89.33 | 71.99 | 107.7 | 213.7 | 187 | 242.3 | 138 | -0.4239 | 1341 | 1136 | 1560 |
| 3 | MC-dropout | E8_bayes_upper | upper | 160.3 | 106 | 87.33 | 126.7 | 128.3 | 107 | 150 | 138 | -3.751 | 1275 | 1077 | 1490 |
| 3 | MC-dropout | point | point | 6.333 | 137.3 | 116 | 159.7 | 5.667 | 1.667 | 10.33 | 138 | -11.16 | 1339 | 1135 | 1561 |
| 3 | persistence | E10_naive_two_sided_upper_edge | two | 1206 | 8 | 3 | 14 | 1076 | 1033 | 1120 | 138 | 6.882 | 829 | 755.3 | 908 |
| 3 | persistence | E11_weighted_rule_two_sided_upper_edge | two | 1250 | 8 | 3 | 14 | 1120 | 1077 | 1163 | 138 | 6.882 | 953 | 885.7 | 1027 |
| 3 | persistence | point | point | 222 | 28 | 18 | 38.67 | 112 | 92.33 | 132.7 | 138 | -6 | 392 | 292 | 500 |

**Figure 10.** The threshold rule (alert when the score exceeds t) on the extended grid, at 2- and 3-day lead times, common population (n = 2,045 events, 138 high-risk), nominal 90%. Lines: each ranking score's full operating curve; markers: the grid thresholds (37 and 38 per horizon, 3 and 4 above t = -6); diamonds: the operational t = -6. A conformal bound that translates the point prediction moves along the point prediction's own curve (Proposition 1: P1a = P1b = P1c = 0 on all 168 translation-class rows) — calibration changes the operating point, not the curve — while CQR and the Bayesian bound trace curves of their own. Persistence is cheapest at both lead times and every cost ratio, deployable and oracle alike; the lowest deployable cost at 10:1 is persistence's point prediction at t = -6, 358 [255, 472] at 2 d and 392 [292, 500] at 3 d; every learner's best achievable (oracle) point-arm cost is higher at the longer lead time. The learned point predictions sit below the operational threshold (GBM at 2 d: 1.3 alerts at t = -6, missing 137.3 of 138), which is why the original grid, built from them, topped out at t = -6. Extending it with the bounds' own percentiles un-pinned the primary self-test read-out (26.9% of bound selections now at the grid maximum), but 69.4% of the rule-weighted read-out's bound selections still sit there: residual censoring, disclosed as a finding. Costs: 95% event-level bootstrap intervals, 3 seeds.
