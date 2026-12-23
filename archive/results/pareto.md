| method                       |       ms |   ROC-AUC |   FPR@95R | pareto   |
|:-----------------------------|---------:|----------:|----------:|:---------|
| entropy                      |    0.005 |     0.760 |     0.642 | False    |
| Stage 0 + entropy            |    0.005 |     0.808 |     0.592 | True     |
| token_eff_cl100k             |    0.006 |     0.798 |     0.479 | False    |
| Stage 0 + token_eff_cl100k   |    0.006 |     0.849 |     0.471 | True     |
| Stage 0 + gibberish          |    0.006 |     0.877 |     0.396 | True     |
| gibberish                    |    0.006 |     0.847 |     0.433 | False    |
| Stage 0 + nostril            |    0.020 |     0.873 |     0.333 | True     |
| nostril                      |    0.020 |     0.840 |     0.346 | False    |
| Stage 0 + token_eff_qwen     |    0.071 |     0.722 |     0.487 | False    |
| token_eff_qwen               |    0.071 |     0.634 |     0.496 | False    |
| Stage 0 + gitleaks_generic   |    0.112 |     0.871 |     1.000 | False    |
| gitleaks_generic             |    0.112 |     0.855 |     1.000 | False    |
| llmdp-scan as shipped        |    2.505 |     0.953 |     0.125 | True     |
| canonical_per_char           |   51.167 |     0.905 |     0.287 | False    |
| Stage 0 + canonical_per_char |   51.167 |     0.931 |     0.275 | False    |
| yes_no                       |   52.155 |     0.533 |     0.883 | False    |
| Stage 0 + yes_no             |   52.155 |     0.676 |     0.708 | False    |
| dp_per_char                  | 2325.470 |     0.910 |     0.283 | False    |
| Stage 0 + dp_per_char        | 2325.470 |     0.937 |     0.271 | False    |
