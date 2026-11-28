| method                       |       ms |   ROC-AUC |   FPR@95R |   to_llm | pareto   |
|:-----------------------------|---------:|----------:|----------:|---------:|:---------|
| entropy                      |    0.003 |     0.760 |     0.642 |  nan     | False    |
| Stage 0 + entropy            |    0.003 |     0.808 |     0.592 |  nan     | True     |
| gibberish                    |    0.003 |     0.847 |     0.433 |  nan     | False    |
| Stage 0 + gibberish          |    0.003 |     0.877 |     0.396 |  nan     | True     |
| nostril                      |    0.012 |     0.840 |     0.346 |  nan     | False    |
| Stage 0 + nostril            |    0.012 |     0.873 |     0.333 |  nan     | True     |
| router                       |    6.259 |     0.963 |     0.188 |    0.639 | True     |
| router (batch 1)             |   19.716 |     0.963 |     0.188 |    0.639 | False    |
| canonical_per_char           |   30.071 |     0.905 |     0.287 |  nan     | False    |
| Stage 0 + canonical_per_char |   30.071 |     0.931 |     0.275 |  nan     | False    |
| Stage 0 + yes_no             |   32.550 |     0.676 |     0.708 |  nan     | False    |
| yes_no                       |   32.550 |     0.533 |     0.883 |  nan     | False    |
| Stage 0 + dp_per_char        | 2325.470 |     0.937 |     0.271 |  nan     | False    |
| dp_per_char                  | 2325.470 |     0.910 |     0.283 |  nan     | False    |
