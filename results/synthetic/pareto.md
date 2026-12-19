| method                       |       ms |   ROC-AUC |   FPR@95R |   to_llm | pareto   |
|:-----------------------------|---------:|----------:|----------:|---------:|:---------|
| Stage 0 + entropy            |    0.007 |     0.808 |     0.592 |  nan     | True     |
| entropy                      |    0.007 |     0.760 |     0.642 |  nan     | False    |
| Stage 0 + gibberish          |    0.008 |     0.877 |     0.396 |  nan     | True     |
| gibberish                    |    0.008 |     0.847 |     0.433 |  nan     | False    |
| Stage 0 + token_eff_cl100k   |    0.009 |     0.849 |     0.471 |  nan     | False    |
| token_eff_cl100k             |    0.009 |     0.798 |     0.479 |  nan     | False    |
| nostril                      |    0.034 |     0.840 |     0.346 |  nan     | False    |
| Stage 0 + nostril            |    0.034 |     0.873 |     0.333 |  nan     | True     |
| token_eff_qwen               |    0.088 |     0.634 |     0.496 |  nan     | False    |
| Stage 0 + token_eff_qwen     |    0.088 |     0.722 |     0.487 |  nan     | False    |
| gitleaks_generic             |    0.146 |     0.855 |     1.000 |  nan     | False    |
| Stage 0 + gitleaks_generic   |    0.146 |     0.871 |     1.000 |  nan     | False    |
| router + word filter         |    2.614 |     0.971 |     0.075 |    0.639 | True     |
| router (default)             |    3.043 |     0.938 |     0.142 |    0.807 | False    |
| Stage 0 + canonical_per_char |   66.212 |     0.931 |     0.275 |  nan     | False    |
| canonical_per_char           |   66.212 |     0.905 |     0.287 |  nan     | False    |
| Stage 0 + yes_no             |   66.895 |     0.676 |     0.708 |  nan     | False    |
| yes_no                       |   66.895 |     0.533 |     0.883 |  nan     | False    |
| dp_per_char                  | 2325.470 |     0.910 |     0.283 |  nan     | False    |
| Stage 0 + dp_per_char        | 2325.470 |     0.937 |     0.271 |  nan     | False    |
