| method                       |       ms |   ROC-AUC |   FPR@95R | pareto   |
|:-----------------------------|---------:|----------:|----------:|:---------|
| entropy                      |    0.003 |     0.760 |     0.642 | False    |
| Stage 0 + entropy            |    0.003 |     0.808 |     0.592 | True     |
| gibberish                    |    0.003 |     0.847 |     0.433 | False    |
| Stage 0 + gibberish          |    0.003 |     0.877 |     0.396 | True     |
| nostril                      |    0.013 |     0.840 |     0.346 | False    |
| Stage 0 + nostril            |    0.013 |     0.873 |     0.333 | True     |
| Stage 0 + canonical_per_char |   30.294 |     0.931 |     0.275 | True     |
| canonical_per_char           |   30.294 |     0.905 |     0.287 | False    |
| Stage 0 + yes_no             |   32.047 |     0.676 |     0.708 | False    |
| yes_no                       |   32.047 |     0.533 |     0.883 | False    |
| dp_per_char                  | 2325.470 |     0.910 |     0.283 | False    |
| Stage 0 + dp_per_char        | 2325.470 |     0.937 |     0.271 | True     |
