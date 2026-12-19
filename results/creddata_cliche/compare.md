# data.csv: 9000 candidates (50.2% secrets), 309 repos (random sample; 0 of the full set dropped for length > 300)

Mean ± std over 10 repo-disjoint 50/50 splits. Thresholds and regressions are fit on the train half for F1 (Gitleaks and the shipped scanner use their fixed thresholds). Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (822 of 4517). precision@6% reweights to a 6% positive rate. LLM: Qwen/Qwen2.5-0.5B; the router sends 69% of candidates to it and its ms is estimated from parts.

|                                                      | precision     | recall        | F1            | precision@6%   | PR-AUC        | FPR@95R       |   ms/cand |
|:-----------------------------------------------------|:--------------|:--------------|:--------------|:---------------|:--------------|:--------------|----------:|
| Gitleaks generic-api-key                             | 0.969 ± 0.025 | 0.448 ± 0.152 | 0.598 ± 0.171 | 0.690 ± 0.126  | 0.737 ± 0.092 | 1.000 ± 0.000 |     0.242 |
| Shannon entropy                                      | 0.570 ± 0.078 | 0.931 ± 0.077 | 0.701 ± 0.052 | 0.074 ± 0.013  | 0.568 ± 0.081 | 0.829 ± 0.091 |     0.006 |
| token efficiency (cl100k)                            | 0.826 ± 0.082 | 0.748 ± 0.060 | 0.779 ± 0.034 | 0.239 ± 0.072  | 0.765 ± 0.044 | 0.930 ± 0.047 |     0.009 |
| token efficiency + word filter                       | 0.772 ± 0.147 | 0.761 ± 0.080 | 0.752 ± 0.048 | 0.221 ± 0.130  | 0.790 ± 0.040 | 1.000 ± 0.000 |     0.041 |
| LLM cost/char, no context                            | 0.695 ± 0.020 | 0.895 ± 0.083 | 0.780 ± 0.033 | 0.121 ± 0.025  | 0.659 ± 0.049 | 0.576 ± 0.124 |     8.272 |
| LLM cost/char, own line as context                   | 0.730 ± 0.040 | 0.904 ± 0.105 | 0.803 ± 0.036 | 0.143 ± 0.045  | 0.768 ± 0.053 | 0.458 ± 0.111 |     8.272 |
| LLM cost/char, 20 lines of context                   | 0.853 ± 0.034 | 0.946 ± 0.038 | 0.897 ± 0.030 | 0.263 ± 0.041  | 0.844 ± 0.043 | 0.194 ± 0.051 |    20.476 |
| Stage 0 + LLM cost/char, 20 lines                    | 0.858 ± 0.037 | 0.954 ± 0.025 | 0.903 ± 0.025 | 0.272 ± 0.050  | 0.859 ± 0.039 | 0.186 ± 0.049 |    20.476 |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.874 ± 0.035 | 0.935 ± 0.021 | 0.903 ± 0.028 | 0.301 ± 0.059  | 0.859 ± 0.039 | 0.186 ± 0.049 |    20.476 |
| same + Nostril word filter (old router)              | 0.937 ± 0.022 | 0.836 ± 0.049 | 0.884 ± 0.035 | 0.484 ± 0.072  | 0.875 ± 0.047 | 1.000 ± 0.000 |    14.128 |
| same + word filter only where slot <= 0              | 0.894 ± 0.030 | 0.939 ± 0.021 | 0.916 ± 0.024 | 0.342 ± 0.051  | 0.883 ± 0.036 | 0.836 ± 0.346 |   139.89  |
| LLM total surprisal, 20 lines                        | 0.874 ± 0.067 | 0.884 ± 0.069 | 0.875 ± 0.031 | 0.326 ± 0.107  | 0.936 ± 0.021 | 0.312 ± 0.061 |    20.476 |
| slot only (value-blind LLM)                          | 0.530 ± 0.069 | 0.888 ± 0.141 | 0.656 ± 0.060 | 0.063 ± 0.005  | 0.531 ± 0.081 | 0.929 ± 0.043 |   139.89  |
| logreg: name keywords + token eff + entropy (no LLM) | 0.675 ± 0.064 | 0.695 ± 0.114 | 0.679 ± 0.078 | 0.113 ± 0.024  | 0.737 ± 0.031 | 0.869 ± 0.062 |     0.041 |
| logreg: keywords + token eff + LLM value scores      | 0.892 ± 0.027 | 0.932 ± 0.026 | 0.912 ± 0.024 | 0.338 ± 0.053  | 0.915 ± 0.023 | 0.188 ± 0.037 |    20.517 |
| logreg: everything incl. slot                        | 0.886 ± 0.017 | 0.791 ± 0.108 | 0.832 ± 0.062 | 0.320 ± 0.043  | 0.906 ± 0.015 | 0.145 ± 0.032 |   139.931 |

## Recall by slice

|                                                      | recall Password   | recall Key    | recall UUID   | recall, human-shaped passwords   |
|:-----------------------------------------------------|:------------------|:--------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                             | 0.050 ± 0.012     | 0.863 ± 0.071 | 0.015 ± 0.008 | 0.000 ± 0.000                    |
| Shannon entropy                                      | 0.723 ± 0.181     | 0.995 ± 0.015 | 1.000 ± 0.000 | 0.687 ± 0.199                    |
| token efficiency (cl100k)                            | 0.261 ± 0.042     | 0.863 ± 0.049 | 0.987 ± 0.006 | 0.009 ± 0.009                    |
| token efficiency + word filter                       | 0.214 ± 0.052     | 0.902 ± 0.069 | 0.982 ± 0.010 | 0.011 ± 0.009                    |
| LLM cost/char, no context                            | 0.657 ± 0.129     | 0.980 ± 0.034 | 0.997 ± 0.007 | 0.516 ± 0.172                    |
| LLM cost/char, own line as context                   | 0.720 ± 0.179     | 0.977 ± 0.042 | 0.994 ± 0.019 | 0.566 ± 0.249                    |
| LLM cost/char, 20 lines of context                   | 0.842 ± 0.077     | 0.985 ± 0.025 | 1.000 ± 0.000 | 0.729 ± 0.123                    |
| Stage 0 + LLM cost/char, 20 lines                    | 0.860 ± 0.058     | 0.988 ± 0.018 | 1.000 ± 0.000 | 0.754 ± 0.090                    |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.792 ± 0.015     | 0.983 ± 0.023 | 1.000 ± 0.000 | 0.646 ± 0.031                    |
| same + Nostril word filter (old router)              | 0.360 ± 0.046     | 0.973 ± 0.019 | 0.990 ± 0.004 | 0.176 ± 0.031                    |
| same + word filter only where slot <= 0              | 0.805 ± 0.024     | 0.991 ± 0.013 | 0.995 ± 0.003 | 0.676 ± 0.029                    |
| LLM total surprisal, 20 lines                        | 0.510 ± 0.204     | 0.992 ± 0.011 | 1.000 ± 0.000 | 0.349 ± 0.251                    |
| slot only (value-blind LLM)                          | 0.953 ± 0.072     | 0.964 ± 0.075 | 0.741 ± 0.262 | 0.934 ± 0.085                    |
| logreg: name keywords + token eff + entropy (no LLM) | 0.281 ± 0.096     | 0.817 ± 0.242 | 0.947 ± 0.036 | 0.129 ± 0.078                    |
| logreg: keywords + token eff + LLM value scores      | 0.718 ± 0.053     | 0.989 ± 0.021 | 0.993 ± 0.012 | 0.624 ± 0.064                    |
| logreg: everything incl. slot                        | 0.795 ± 0.046     | 0.618 ± 0.292 | 0.976 ± 0.021 | 0.718 ± 0.074                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM cost/char, no context |   LLM cost/char, own line as context |   llmdp-scan as shipped (same, fixed threshold 0.65) |   same + Nostril word filter (old router) |   logreg: keywords + token eff + LLM value scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|----------------------------:|-------------------------------------:|-----------------------------------------------------:|------------------------------------------:|--------------------------------------------------:|
| Key             | secret (recall)        | 1219 |                       0.9  |                             0.98 |                        0.99 |                                 1    |                                                 0.99 |                                      0.98 |                                              1    |
| Key             | non-secret (flag rate) | 1115 |                       0.01 |                             0.58 |                        0.64 |                                 0.7  |                                                 0.12 |                                      0.05 |                                              0.13 |
| UUID            | secret (recall)        |  444 |                       0.02 |                             0.99 |                        1    |                                 1    |                                                 1    |                                      0.99 |                                              1    |
| UUID            | non-secret (flag rate) |  923 |                       0.02 |                             0.99 |                        0.04 |                                 0.03 |                                                 0.01 |                                      0.03 |                                              0.02 |
| Password        | secret (recall)        |  476 |                       0.06 |                             0.28 |                        0.72 |                                 0.83 |                                                 0.78 |                                      0.39 |                                              0.68 |
| Password        | non-secret (flag rate) |  565 |                       0    |                             0.13 |                        0.45 |                                 0.38 |                                                 0.17 |                                      0.07 |                                              0.12 |
| Secret          | secret (recall)        |  373 |                       0.87 |                             0.94 |                        0.95 |                                 0.98 |                                                 0.97 |                                      0.94 |                                              0.98 |
| Secret          | non-secret (flag rate) |  102 |                       0    |                             0.03 |                        0.34 |                                 0.25 |                                                 0.13 |                                      0.03 |                                              0.1  |
| Auth            | secret (recall)        |  128 |                       0.28 |                             0.78 |                        0.91 |                                 0.94 |                                                 0.91 |                                      0.82 |                                              0.95 |
| Auth            | non-secret (flag rate) |  196 |                       0.01 |                             0.15 |                        0.59 |                                 0.52 |                                                 0.34 |                                      0.1  |                                              0.27 |
| Token           | secret (recall)        |  135 |                       0.75 |                             0.97 |                        0.96 |                                 0.99 |                                                 0.98 |                                      0.96 |                                              0.99 |
| Token           | non-secret (flag rate) |  138 |                       0.02 |                             0.15 |                        0.68 |                                 0.54 |                                                 0.28 |                                      0.08 |                                              0.18 |
| API             | secret (recall)        |   38 |                       0.13 |                             0.95 |                        0.97 |                                 1    |                                                 1    |                                      0.95 |                                              1    |
| API             | non-secret (flag rate) |  137 |                       0.02 |                             0.23 |                        0.61 |                                 0.37 |                                                 0.2  |                                      0.13 |                                              0.21 |
| URL Credentials | secret (recall)        |   28 |                       0    |                             0.46 |                        1    |                                 0.68 |                                                 0.64 |                                      0.5  |                                              0.86 |
| URL Credentials | non-secret (flag rate) |   20 |                       0    |                             0    |                        0.95 |                                 0.15 |                                                 0.05 |                                      0    |                                              0.05 |
| Credential      | non-secret (flag rate) |   36 |                       0.03 |                             0.14 |                        0.56 |                                 0.64 |                                                 0.39 |                                      0.06 |                                              0.39 |
| AWS Client ID   | secret (recall)        |   31 |                       0.06 |                             0.81 |                        0.9  |                                 1    |                                                 0.97 |                                      0.84 |                                              1    |
