# Off-the-shelf scanners on four versions of the same 10982 labeled rows (5487 true)

## Scored by value

| tool                          | tree       |   precision |   recall |    F1 |   recall, passwords |   recall, other |   flagged non-secrets |
|:------------------------------|:-----------|------------:|---------:|------:|--------------------:|----------------:|----------------------:|
| Betterleaks                   | published  |       0.935 |    0.560 | 0.700 |               0.526 |           0.561 |                 0.039 |
| Betterleaks                   | consistent |       0.935 |    0.560 | 0.700 |               0.526 |           0.561 |                 0.039 |
| Betterleaks                   | faithful   |       0.935 |    0.560 | 0.700 |               0.526 |           0.561 |                 0.039 |
| Betterleaks                   | original   |       0.941 |    0.613 | 0.743 |               0.509 |           0.618 |                 0.039 |
| CredSweeper 1.21 (rules + ML) | published  |       0.762 |    0.747 | 0.755 |               0.687 |           0.750 |                 0.233 |
| CredSweeper 1.21 (rules + ML) | consistent |       0.762 |    0.747 | 0.755 |               0.687 |           0.750 |                 0.233 |
| CredSweeper 1.21 (rules + ML) | faithful   |       0.761 |    0.744 | 0.753 |               0.643 |           0.749 |                 0.233 |
| CredSweeper 1.21 (rules + ML) | original   |       0.769 |    0.775 | 0.772 |               0.613 |           0.782 |                 0.233 |
| CredSweeper 1.21 (rules only) | published  |       0.727 |    0.781 | 0.753 |               0.717 |           0.784 |                 0.294 |
| CredSweeper 1.21 (rules only) | consistent |       0.727 |    0.781 | 0.753 |               0.717 |           0.784 |                 0.294 |
| CredSweeper 1.21 (rules only) | faithful   |       0.726 |    0.780 | 0.752 |               0.709 |           0.783 |                 0.294 |
| CredSweeper 1.21 (rules only) | original   |       0.733 |    0.807 | 0.768 |               0.691 |           0.812 |                 0.294 |
| Gitleaks 8.30                 | published  |       0.977 |    0.545 | 0.700 |               0.191 |           0.561 |                 0.013 |
| Gitleaks 8.30                 | consistent |       0.977 |    0.545 | 0.700 |               0.191 |           0.561 |                 0.013 |
| Gitleaks 8.30                 | faithful   |       0.977 |    0.546 | 0.700 |               0.187 |           0.561 |                 0.013 |
| Gitleaks 8.30                 | original   |       0.979 |    0.599 | 0.743 |               0.200 |           0.616 |                 0.013 |
| detect-secrets                | published  |       0.946 |    0.215 | 0.350 |               0.226 |           0.214 |                 0.012 |
| detect-secrets                | consistent |       0.946 |    0.214 | 0.349 |               0.217 |           0.214 |                 0.012 |
| detect-secrets                | faithful   |       0.946 |    0.213 | 0.348 |               0.165 |           0.215 |                 0.012 |
| detect-secrets                | original   |       0.953 |    0.250 | 0.396 |               0.165 |           0.253 |                 0.012 |

## Scored by line

| tool                          | tree       |   precision |   recall |    F1 |   recall, passwords |   recall, other |   flagged non-secrets |
|:------------------------------|:-----------|------------:|---------:|------:|--------------------:|----------------:|----------------------:|
| Betterleaks                   | published  |       0.935 |    0.560 | 0.700 |               0.526 |           0.561 |                 0.039 |
| Betterleaks                   | consistent |       0.935 |    0.560 | 0.700 |               0.526 |           0.561 |                 0.039 |
| Betterleaks                   | faithful   |       0.935 |    0.560 | 0.700 |               0.526 |           0.561 |                 0.039 |
| Betterleaks                   | original   |       0.941 |    0.613 | 0.743 |               0.509 |           0.618 |                 0.039 |
| CredSweeper 1.21 (rules + ML) | published  |       0.762 |    0.747 | 0.755 |               0.687 |           0.750 |                 0.233 |
| CredSweeper 1.21 (rules + ML) | consistent |       0.762 |    0.747 | 0.755 |               0.687 |           0.750 |                 0.233 |
| CredSweeper 1.21 (rules + ML) | faithful   |       0.761 |    0.744 | 0.753 |               0.643 |           0.749 |                 0.233 |
| CredSweeper 1.21 (rules + ML) | original   |       0.769 |    0.775 | 0.772 |               0.613 |           0.782 |                 0.233 |
| CredSweeper 1.21 (rules only) | published  |       0.727 |    0.781 | 0.753 |               0.717 |           0.784 |                 0.294 |
| CredSweeper 1.21 (rules only) | consistent |       0.727 |    0.781 | 0.753 |               0.717 |           0.784 |                 0.294 |
| CredSweeper 1.21 (rules only) | faithful   |       0.726 |    0.780 | 0.752 |               0.709 |           0.783 |                 0.294 |
| CredSweeper 1.21 (rules only) | original   |       0.733 |    0.807 | 0.768 |               0.691 |           0.812 |                 0.294 |
| Gitleaks 8.30                 | published  |       0.977 |    0.545 | 0.700 |               0.191 |           0.561 |                 0.013 |
| Gitleaks 8.30                 | consistent |       0.977 |    0.545 | 0.700 |               0.191 |           0.561 |                 0.013 |
| Gitleaks 8.30                 | faithful   |       0.977 |    0.546 | 0.700 |               0.187 |           0.561 |                 0.013 |
| Gitleaks 8.30                 | original   |       0.979 |    0.599 | 0.743 |               0.200 |           0.616 |                 0.013 |
| detect-secrets                | published  |       0.946 |    0.215 | 0.350 |               0.226 |           0.214 |                 0.012 |
| detect-secrets                | consistent |       0.946 |    0.214 | 0.349 |               0.217 |           0.214 |                 0.012 |
| detect-secrets                | faithful   |       0.946 |    0.213 | 0.348 |               0.165 |           0.215 |                 0.012 |
| detect-secrets                | original   |       0.953 |    0.250 | 0.396 |               0.165 |           0.253 |                 0.012 |

## Change in recall when true credentials get their original values back

Scored by value; intervals resample whole repositories.

| tool                          | from       | rows      |   recall there |   recall on original |   change |   95% low |   95% high |
|:------------------------------|:-----------|:----------|---------------:|---------------------:|---------:|----------:|-----------:|
| Betterleaks                   | published  | all true  |          0.560 |                0.613 |    0.054 |     0.040 |      0.069 |
| Betterleaks                   | published  | passwords |          0.526 |                0.509 |   -0.017 |    -0.036 |     -0.004 |
| Betterleaks                   | consistent | all true  |          0.560 |                0.613 |    0.054 |     0.040 |      0.069 |
| Betterleaks                   | consistent | passwords |          0.526 |                0.509 |   -0.017 |    -0.036 |     -0.004 |
| Betterleaks                   | faithful   | all true  |          0.560 |                0.613 |    0.054 |     0.040 |      0.069 |
| Betterleaks                   | faithful   | passwords |          0.526 |                0.509 |   -0.017 |    -0.036 |     -0.004 |
| CredSweeper 1.21 (rules + ML) | published  | all true  |          0.747 |                0.775 |    0.028 |     0.019 |      0.038 |
| CredSweeper 1.21 (rules + ML) | published  | passwords |          0.687 |                0.613 |   -0.074 |    -0.115 |     -0.034 |
| CredSweeper 1.21 (rules + ML) | consistent | all true  |          0.747 |                0.775 |    0.028 |     0.019 |      0.038 |
| CredSweeper 1.21 (rules + ML) | consistent | passwords |          0.687 |                0.613 |   -0.074 |    -0.115 |     -0.034 |
| CredSweeper 1.21 (rules + ML) | faithful   | all true  |          0.744 |                0.775 |    0.031 |     0.022 |      0.041 |
| CredSweeper 1.21 (rules + ML) | faithful   | passwords |          0.643 |                0.613 |   -0.030 |    -0.067 |      0.004 |
| CredSweeper 1.21 (rules only) | published  | all true  |          0.781 |                0.807 |    0.026 |     0.019 |      0.035 |
| CredSweeper 1.21 (rules only) | published  | passwords |          0.717 |                0.691 |   -0.026 |    -0.053 |      0.000 |
| CredSweeper 1.21 (rules only) | consistent | all true  |          0.781 |                0.807 |    0.026 |     0.019 |      0.035 |
| CredSweeper 1.21 (rules only) | consistent | passwords |          0.717 |                0.691 |   -0.026 |    -0.053 |      0.000 |
| CredSweeper 1.21 (rules only) | faithful   | all true  |          0.780 |                0.807 |    0.027 |     0.020 |      0.036 |
| CredSweeper 1.21 (rules only) | faithful   | passwords |          0.709 |                0.691 |   -0.017 |    -0.042 |      0.004 |
| Gitleaks 8.30                 | published  | all true  |          0.545 |                0.599 |    0.054 |     0.040 |      0.069 |
| Gitleaks 8.30                 | published  | passwords |          0.191 |                0.200 |    0.009 |    -0.018 |      0.040 |
| Gitleaks 8.30                 | consistent | all true  |          0.545 |                0.599 |    0.054 |     0.041 |      0.069 |
| Gitleaks 8.30                 | consistent | passwords |          0.191 |                0.200 |    0.009 |    -0.018 |      0.040 |
| Gitleaks 8.30                 | faithful   | all true  |          0.546 |                0.599 |    0.053 |     0.040 |      0.068 |
| Gitleaks 8.30                 | faithful   | passwords |          0.187 |                0.200 |    0.013 |    -0.013 |      0.044 |
| detect-secrets                | published  | all true  |          0.215 |                0.250 |    0.035 |     0.025 |      0.048 |
| detect-secrets                | published  | passwords |          0.226 |                0.165 |   -0.061 |    -0.102 |     -0.022 |
| detect-secrets                | consistent | all true  |          0.214 |                0.250 |    0.035 |     0.025 |      0.048 |
| detect-secrets                | consistent | passwords |          0.217 |                0.165 |   -0.052 |    -0.094 |     -0.013 |
| detect-secrets                | faithful   | all true  |          0.213 |                0.250 |    0.037 |     0.026 |      0.049 |
| detect-secrets                | faithful   | passwords |          0.165 |                0.165 |    0.000 |    -0.030 |      0.031 |
