# creddata.csv: 9000 candidates (50.2% secrets), 309 repos (random sample; 209 of the full set dropped for length > 300)

Mean ± std over 10 repo-disjoint 50/50 splits. Thresholds and regressions are fit on the train half for F1 (Gitleaks and the shipped scanner use their fixed thresholds). Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (822 of 4517). precision@6% reweights to a 6% positive rate. LLM: Qwen/Qwen2.5-0.5B; the router sends 75% of candidates to it and its ms is estimated from parts.

|                                                      | precision     | recall        | F1            | precision@6%   | PR-AUC        | FPR@95R       |   ms/cand |
|:-----------------------------------------------------|:--------------|:--------------|:--------------|:---------------|:--------------|:--------------|----------:|
| Gitleaks generic-api-key                             | 0.970 ± 0.025 | 0.449 ± 0.152 | 0.599 ± 0.171 | 0.691 ± 0.126  | 0.739 ± 0.091 | 1.000 ± 0.000 |     0.242 |
| Shannon entropy                                      | 0.572 ± 0.078 | 0.935 ± 0.073 | 0.705 ± 0.052 | 0.075 ± 0.013  | 0.572 ± 0.081 | 0.805 ± 0.098 |     0.006 |
| token efficiency (cl100k)                            | 0.724 ± 0.136 | 0.911 ± 0.070 | 0.794 ± 0.054 | 0.172 ± 0.114  | 0.815 ± 0.034 | 0.527 ± 0.133 |     0.009 |
| token efficiency + word filter                       | 0.720 ± 0.125 | 0.894 ± 0.064 | 0.788 ± 0.047 | 0.161 ± 0.088  | 0.841 ± 0.028 | 0.825 ± 0.300 |     0.041 |
| LLM cost/char, no context                            | 0.798 ± 0.032 | 0.947 ± 0.024 | 0.866 ± 0.024 | 0.194 ± 0.034  | 0.714 ± 0.038 | 0.320 ± 0.102 |     8.272 |
| LLM cost/char, own line as context                   | 0.847 ± 0.027 | 0.954 ± 0.030 | 0.897 ± 0.020 | 0.253 ± 0.055  | 0.827 ± 0.038 | 0.179 ± 0.058 |     8.272 |
| LLM cost/char, 20 lines of context                   | 0.900 ± 0.034 | 0.965 ± 0.018 | 0.931 ± 0.018 | 0.363 ± 0.082  | 0.885 ± 0.028 | 0.103 ± 0.039 |    20.476 |
| Stage 0 + LLM cost/char, 20 lines                    | 0.907 ± 0.034 | 0.969 ± 0.015 | 0.936 ± 0.018 | 0.381 ± 0.083  | 0.898 ± 0.024 | 0.095 ± 0.036 |    20.476 |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.880 ± 0.031 | 0.991 ± 0.003 | 0.932 ± 0.018 | 0.313 ± 0.058  | 0.898 ± 0.024 | 0.095 ± 0.036 |    20.476 |
| same + Nostril word filter (old router)              | 0.960 ± 0.015 | 0.941 ± 0.014 | 0.950 ± 0.013 | 0.595 ± 0.086  | 0.941 ± 0.021 | 0.718 ± 0.455 |    15.432 |
| same + word filter only where slot <= 0              | 0.931 ± 0.024 | 0.966 ± 0.017 | 0.948 ± 0.017 | 0.458 ± 0.088  | 0.923 ± 0.021 | 0.068 ± 0.026 |   139.89  |
| LLM total surprisal, 20 lines                        | 0.922 ± 0.019 | 0.973 ± 0.010 | 0.947 ± 0.011 | 0.418 ± 0.044  | 0.953 ± 0.014 | 0.082 ± 0.015 |    20.476 |
| slot only (value-blind LLM)                          | 0.530 ± 0.069 | 0.888 ± 0.141 | 0.656 ± 0.060 | 0.063 ± 0.005  | 0.531 ± 0.081 | 0.929 ± 0.043 |   139.89  |
| logreg: name keywords + token eff + entropy (no LLM) | 0.713 ± 0.089 | 0.847 ± 0.071 | 0.769 ± 0.052 | 0.140 ± 0.056  | 0.811 ± 0.028 | 0.487 ± 0.119 |     0.041 |
| logreg: keywords + token eff + LLM value scores      | 0.959 ± 0.013 | 0.974 ± 0.013 | 0.966 ± 0.010 | 0.587 ± 0.073  | 0.968 ± 0.006 | 0.036 ± 0.010 |    20.517 |
| logreg: everything incl. slot                        | 0.957 ± 0.014 | 0.945 ± 0.047 | 0.951 ± 0.024 | 0.578 ± 0.080  | 0.966 ± 0.006 | 0.035 ± 0.011 |   139.931 |

## Recall by slice

|                                                      | recall Password   | recall Key    | recall UUID   | recall, human-shaped passwords   |
|:-----------------------------------------------------|:------------------|:--------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                             | 0.052 ± 0.012     | 0.863 ± 0.071 | 0.015 ± 0.008 | 0.005 ± 0.003                    |
| Shannon entropy                                      | 0.739 ± 0.196     | 0.994 ± 0.015 | 1.000 ± 0.000 | 0.713 ± 0.209                    |
| token efficiency (cl100k)                            | 0.794 ± 0.139     | 0.942 ± 0.052 | 0.995 ± 0.007 | 0.776 ± 0.172                    |
| token efficiency + word filter                       | 0.719 ± 0.129     | 0.943 ± 0.051 | 0.987 ± 0.005 | 0.750 ± 0.147                    |
| LLM cost/char, no context                            | 0.999 ± 0.001     | 0.989 ± 0.007 | 0.965 ± 0.013 | 0.992 ± 0.005                    |
| LLM cost/char, own line as context                   | 0.999 ± 0.002     | 0.991 ± 0.008 | 0.985 ± 0.027 | 0.986 ± 0.009                    |
| LLM cost/char, 20 lines of context                   | 0.997 ± 0.002     | 0.989 ± 0.007 | 0.999 ± 0.002 | 0.986 ± 0.009                    |
| Stage 0 + LLM cost/char, 20 lines                    | 0.997 ± 0.002     | 0.989 ± 0.007 | 1.000 ± 0.000 | 0.986 ± 0.009                    |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 1.000 ± 0.000     | 0.994 ± 0.008 | 1.000 ± 0.000 | 0.992 ± 0.005                    |
| same + Nostril word filter (old router)              | 0.853 ± 0.032     | 0.981 ± 0.007 | 0.990 ± 0.004 | 0.896 ± 0.025                    |
| same + word filter only where slot <= 0              | 0.969 ± 0.009     | 0.990 ± 0.008 | 0.995 ± 0.003 | 0.962 ± 0.011                    |
| LLM total surprisal, 20 lines                        | 0.885 ± 0.030     | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.874 ± 0.039                    |
| slot only (value-blind LLM)                          | 0.953 ± 0.072     | 0.964 ± 0.075 | 0.741 ± 0.262 | 0.934 ± 0.085                    |
| logreg: name keywords + token eff + entropy (no LLM) | 0.801 ± 0.120     | 0.896 ± 0.125 | 0.977 ± 0.019 | 0.829 ± 0.139                    |
| logreg: keywords + token eff + LLM value scores      | 0.951 ± 0.022     | 0.988 ± 0.002 | 0.996 ± 0.007 | 0.975 ± 0.015                    |
| logreg: everything incl. slot                        | 0.962 ± 0.017     | 0.912 ± 0.110 | 0.993 ± 0.007 | 0.981 ± 0.017                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM cost/char, no context |   LLM cost/char, own line as context |   llmdp-scan as shipped (same, fixed threshold 0.65) |   same + Nostril word filter (old router) |   logreg: keywords + token eff + LLM value scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|----------------------------:|-------------------------------------:|-----------------------------------------------------:|------------------------------------------:|--------------------------------------------------:|
| Key             | secret (recall)        | 1219 |                       0.9  |                             0.99 |                        0.99 |                                 0.99 |                                                 1    |                                      0.98 |                                              0.99 |
| Key             | non-secret (flag rate) | 1115 |                       0.01 |                             0.58 |                        0.29 |                                 0.22 |                                                 0.12 |                                      0.03 |                                              0.03 |
| UUID            | secret (recall)        |  444 |                       0.02 |                             0.99 |                        0.97 |                                 1    |                                                 1    |                                      0.99 |                                              1    |
| UUID            | non-secret (flag rate) |  923 |                       0.02 |                             0.99 |                        0.01 |                                 0.01 |                                                 0.01 |                                      0.01 |                                              0.01 |
| Password        | secret (recall)        |  476 |                       0.06 |                             0.84 |                        1    |                                 1    |                                                 1    |                                      0.88 |                                              0.97 |
| Password        | non-secret (flag rate) |  565 |                       0    |                             0.12 |                        0.27 |                                 0.2  |                                                 0.17 |                                      0.06 |                                              0.04 |
| Secret          | secret (recall)        |  373 |                       0.87 |                             0.99 |                        0.97 |                                 0.97 |                                                 0.99 |                                      0.98 |                                              0.99 |
| Secret          | non-secret (flag rate) |  102 |                       0    |                             0.03 |                        0.21 |                                 0.15 |                                                 0.13 |                                      0.02 |                                              0.06 |
| Auth            | secret (recall)        |  128 |                       0.28 |                             0.95 |                        0.78 |                                 0.88 |                                                 0.98 |                                      0.94 |                                              0.98 |
| Auth            | non-secret (flag rate) |  196 |                       0.01 |                             0.15 |                        0.49 |                                 0.39 |                                                 0.34 |                                      0.08 |                                              0.1  |
| Token           | secret (recall)        |  135 |                       0.76 |                             1    |                        0.95 |                                 0.97 |                                                 0.99 |                                      0.98 |                                              1    |
| Token           | non-secret (flag rate) |  138 |                       0.02 |                             0.14 |                        0.48 |                                 0.37 |                                                 0.28 |                                      0.06 |                                              0.07 |
| API             | secret (recall)        |   38 |                       0.13 |                             0.95 |                        0.24 |                                 0.34 |                                                 1    |                                      0.97 |                                              1    |
| API             | non-secret (flag rate) |  137 |                       0.02 |                             0.23 |                        0.41 |                                 0.18 |                                                 0.2  |                                      0.08 |                                              0.09 |
| URL Credentials | secret (recall)        |   28 |                       0    |                             0.89 |                        1    |                                 1    |                                                 1    |                                      0.93 |                                              1    |
| URL Credentials | non-secret (flag rate) |   20 |                       0    |                             0    |                        0.45 |                                 0.05 |                                                 0.05 |                                      0    |                                              0.05 |
| Credential      | non-secret (flag rate) |   36 |                       0.03 |                             0.08 |                        0.47 |                                 0.44 |                                                 0.39 |                                      0.06 |                                              0.06 |
| AWS Client ID   | secret (recall)        |   31 |                       0.06 |                             1    |                        1    |                                 1    |                                                 1    |                                      1    |                                              1    |
