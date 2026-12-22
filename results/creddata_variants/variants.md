# Same 26510 candidates (50.7% true), true credentials written 7 ways

Thresholds tuned for F1 on `published` and applied everywhere (Gitleaks and the shipped scanner use their fixed ones).

## ROC-AUC

| method                                                                     |   published |   consistent |   faithful |   original |   consistent, first |   faithful, first |   original, first |
|:---------------------------------------------------------------------------|------------:|-------------:|-----------:|-----------:|--------------------:|------------------:|------------------:|
| Gitleaks generic-api-key                                                   |       0.722 |        0.721 |      0.720 |      0.715 |               0.714 |             0.713 |             0.709 |
| Shannon entropy                                                            |       0.612 |        0.612 |      0.606 |      0.591 |               0.612 |             0.606 |             0.591 |
| token efficiency (cl100k)                                                  |       0.880 |        0.879 |      0.791 |      0.764 |               0.879 |             0.791 |             0.764 |
| token efficiency + word filter                                             |       0.891 |        0.891 |      0.802 |      0.780 |               0.891 |             0.802 |             0.780 |
| LLM guesses, no context                                                    |       0.849 |        0.849 |      0.799 |      0.764 |               0.849 |             0.800 |             0.765 |
| LLM guesses, 20 lines of context                                           |       0.975 |        0.739 |      0.713 |      0.685 |               0.967 |             0.918 |             0.875 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |       0.988 |        0.754 |      0.719 |      0.685 |               0.983 |             0.937 |             0.890 |

## F1

| method                                                                     |   published |   consistent |   faithful |   original |   consistent, first |   faithful, first |   original, first |
|:---------------------------------------------------------------------------|------------:|-------------:|-----------:|-----------:|--------------------:|------------------:|------------------:|
| Gitleaks generic-api-key                                                   |       0.577 |        0.574 |      0.575 |      0.566 |               0.567 |             0.569 |             0.561 |
| Shannon entropy                                                            |       0.706 |        0.706 |      0.704 |      0.699 |               0.706 |             0.704 |             0.699 |
| token efficiency (cl100k)                                                  |       0.848 |        0.848 |      0.785 |      0.767 |               0.848 |             0.785 |             0.767 |
| token efficiency + word filter                                             |       0.855 |        0.857 |      0.792 |      0.775 |               0.857 |             0.792 |             0.775 |
| LLM guesses, no context                                                    |       0.814 |        0.813 |      0.784 |      0.760 |               0.814 |             0.784 |             0.761 |
| LLM guesses, 20 lines of context                                           |       0.941 |        0.701 |      0.651 |      0.592 |               0.931 |             0.879 |             0.827 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |       0.950 |        0.714 |      0.676 |      0.600 |               0.933 |             0.893 |             0.831 |

## recall, passwords

| method                                                                     |   published |   consistent |   faithful |   original |   consistent, first |   faithful, first |   original, first |
|:---------------------------------------------------------------------------|------------:|-------------:|-----------:|-----------:|--------------------:|------------------:|------------------:|
| Gitleaks generic-api-key                                                   |       0.055 |        0.062 |      0.071 |      0.047 |               0.053 |             0.065 |             0.052 |
| Shannon entropy                                                            |       0.824 |        0.825 |      0.811 |      0.772 |               0.825 |             0.811 |             0.772 |
| token efficiency (cl100k)                                                  |       0.664 |        0.646 |      0.251 |      0.185 |               0.646 |             0.251 |             0.185 |
| token efficiency + word filter                                             |       0.588 |        0.573 |      0.182 |      0.116 |               0.573 |             0.182 |             0.116 |
| LLM guesses, no context                                                    |       0.419 |        0.409 |      0.222 |      0.120 |               0.418 |             0.225 |             0.120 |
| LLM guesses, 20 lines of context                                           |       0.894 |        0.619 |      0.364 |      0.166 |               0.891 |             0.498 |             0.222 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |       0.996 |        0.696 |      0.502 |      0.277 |               0.984 |             0.683 |             0.398 |

## Distance from the original values (mean absolute gap over the methods above)

| variant           | compared with   |   ROC-AUC gap |   F1 gap |   largest F1 gap |
|:------------------|:----------------|--------------:|---------:|-----------------:|
| published         | original        |         0.133 |    0.133 |            0.350 |
| consistent        | original        |         0.066 |    0.065 |            0.114 |
| faithful          | original        |         0.024 |    0.030 |            0.077 |
| consistent, first | original, first |         0.074 |    0.062 |            0.105 |
| faithful, first   | original, first |         0.028 |    0.027 |            0.062 |
