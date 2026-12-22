# Off-the-shelf scanners on four versions of the same 65859 labeled rows (14981 true)

## Scored by value

| tool                          | tree       |   precision |   recall |    F1 |   recall, passwords |   recall, other |   flagged non-secrets |
|:------------------------------|:-----------|------------:|---------:|------:|--------------------:|----------------:|----------------------:|
| Betterleaks                   | published  |       0.704 |    0.576 | 0.633 |               0.639 |           0.563 |                 0.071 |
| Betterleaks                   | consistent |       0.700 |    0.589 | 0.640 |               0.647 |           0.577 |                 0.074 |
| Betterleaks                   | faithful   |       0.700 |    0.597 | 0.644 |               0.695 |           0.576 |                 0.075 |
| Betterleaks                   | original   |       0.699 |    0.593 | 0.642 |               0.696 |           0.572 |                 0.075 |
| CredSweeper 1.21 (rules + ML) | published  |       0.970 |    0.989 | 0.980 |               0.982 |           0.991 |                 0.009 |
| CredSweeper 1.21 (rules + ML) | consistent |       0.961 |    0.976 | 0.968 |               0.905 |           0.990 |                 0.012 |
| CredSweeper 1.21 (rules + ML) | faithful   |       0.966 |    0.894 | 0.929 |               0.593 |           0.957 |                 0.009 |
| CredSweeper 1.21 (rules + ML) | original   |       0.969 |    0.850 | 0.905 |               0.438 |           0.935 |                 0.008 |
| CredSweeper 1.21 (rules only) | published  |       0.411 |    0.994 | 0.582 |               0.994 |           0.994 |                 0.419 |
| CredSweeper 1.21 (rules only) | consistent |       0.408 |    0.983 | 0.577 |               0.929 |           0.995 |                 0.420 |
| CredSweeper 1.21 (rules only) | faithful   |       0.402 |    0.959 | 0.567 |               0.856 |           0.980 |                 0.420 |
| CredSweeper 1.21 (rules only) | original   |       0.397 |    0.939 | 0.558 |               0.797 |           0.968 |                 0.420 |
| Gitleaks 8.30                 | published  |       0.854 |    0.468 | 0.604 |               0.061 |           0.552 |                 0.024 |
| Gitleaks 8.30                 | consistent |       0.840 |    0.475 | 0.607 |               0.068 |           0.559 |                 0.027 |
| Gitleaks 8.30                 | faithful   |       0.840 |    0.473 | 0.605 |               0.079 |           0.555 |                 0.027 |
| Gitleaks 8.30                 | original   |       0.836 |    0.479 | 0.609 |               0.058 |           0.566 |                 0.028 |
| detect-secrets                | published  |       0.795 |    0.206 | 0.327 |               0.504 |           0.144 |                 0.016 |
| detect-secrets                | consistent |       0.794 |    0.210 | 0.332 |               0.503 |           0.149 |                 0.016 |
| detect-secrets                | faithful   |       0.736 |    0.140 | 0.235 |               0.182 |           0.131 |                 0.015 |
| detect-secrets                | original   |       0.707 |    0.119 | 0.204 |               0.112 |           0.121 |                 0.015 |

## Scored by line

| tool                          | tree       |   precision |   recall |    F1 |   recall, passwords |   recall, other |   flagged non-secrets |
|:------------------------------|:-----------|------------:|---------:|------:|--------------------:|----------------:|----------------------:|
| Betterleaks                   | published  |       0.718 |    0.576 | 0.639 |               0.639 |           0.563 |                 0.067 |
| Betterleaks                   | consistent |       0.717 |    0.566 | 0.633 |               0.596 |           0.560 |                 0.066 |
| Betterleaks                   | faithful   |       0.716 |    0.573 | 0.637 |               0.634 |           0.560 |                 0.067 |
| Betterleaks                   | original   |       0.715 |    0.569 | 0.634 |               0.635 |           0.556 |                 0.067 |
| CredSweeper 1.21 (rules + ML) | published  |       0.975 |    0.989 | 0.982 |               0.982 |           0.991 |                 0.008 |
| CredSweeper 1.21 (rules + ML) | consistent |       0.966 |    0.973 | 0.970 |               0.902 |           0.988 |                 0.010 |
| CredSweeper 1.21 (rules + ML) | faithful   |       0.972 |    0.890 | 0.929 |               0.582 |           0.953 |                 0.007 |
| CredSweeper 1.21 (rules + ML) | original   |       0.975 |    0.847 | 0.906 |               0.427 |           0.934 |                 0.006 |
| CredSweeper 1.21 (rules only) | published  |       0.413 |    0.994 | 0.583 |               0.994 |           0.994 |                 0.417 |
| CredSweeper 1.21 (rules only) | consistent |       0.409 |    0.981 | 0.578 |               0.926 |           0.993 |                 0.417 |
| CredSweeper 1.21 (rules only) | faithful   |       0.402 |    0.953 | 0.566 |               0.833 |           0.978 |                 0.417 |
| CredSweeper 1.21 (rules only) | original   |       0.397 |    0.932 | 0.557 |               0.767 |           0.967 |                 0.416 |
| Gitleaks 8.30                 | published  |       0.856 |    0.468 | 0.605 |               0.061 |           0.552 |                 0.023 |
| Gitleaks 8.30                 | consistent |       0.856 |    0.465 | 0.603 |               0.065 |           0.548 |                 0.023 |
| Gitleaks 8.30                 | faithful   |       0.856 |    0.464 | 0.601 |               0.074 |           0.544 |                 0.023 |
| Gitleaks 8.30                 | original   |       0.852 |    0.469 | 0.605 |               0.053 |           0.555 |                 0.024 |
| detect-secrets                | published  |       0.836 |    0.206 | 0.330 |               0.504 |           0.144 |                 0.012 |
| detect-secrets                | consistent |       0.777 |    0.139 | 0.236 |               0.289 |           0.108 |                 0.012 |
| detect-secrets                | faithful   |       0.725 |    0.099 | 0.174 |               0.111 |           0.097 |                 0.011 |
| detect-secrets                | original   |       0.699 |    0.086 | 0.153 |               0.067 |           0.090 |                 0.011 |

## Change in recall when true credentials get their original values back

Scored by value; intervals resample whole repositories.

| tool                          | from       | rows      |   recall there |   recall on original |   change |   95% low |   95% high |
|:------------------------------|:-----------|:----------|---------------:|---------------------:|---------:|----------:|-----------:|
| Betterleaks                   | published  | all true  |          0.576 |                0.593 |    0.017 |     0.002 |      0.037 |
| Betterleaks                   | published  | passwords |          0.639 |                0.696 |    0.057 |     0.028 |      0.088 |
| Betterleaks                   | consistent | all true  |          0.589 |                0.593 |    0.004 |    -0.015 |      0.015 |
| Betterleaks                   | consistent | passwords |          0.647 |                0.696 |    0.049 |     0.017 |      0.085 |
| Betterleaks                   | faithful   | all true  |          0.597 |                0.593 |   -0.004 |    -0.024 |      0.008 |
| Betterleaks                   | faithful   | passwords |          0.695 |                0.696 |    0.001 |    -0.004 |      0.008 |
| CredSweeper 1.21 (rules + ML) | published  | all true  |          0.989 |                0.850 |   -0.140 |    -0.253 |     -0.076 |
| CredSweeper 1.21 (rules + ML) | published  | passwords |          0.982 |                0.438 |   -0.544 |    -0.623 |     -0.478 |
| CredSweeper 1.21 (rules + ML) | consistent | all true  |          0.976 |                0.850 |   -0.126 |    -0.228 |     -0.069 |
| CredSweeper 1.21 (rules + ML) | consistent | passwords |          0.905 |                0.438 |   -0.468 |    -0.532 |     -0.413 |
| CredSweeper 1.21 (rules + ML) | faithful   | all true  |          0.894 |                0.850 |   -0.045 |    -0.085 |     -0.022 |
| CredSweeper 1.21 (rules + ML) | faithful   | passwords |          0.593 |                0.438 |   -0.155 |    -0.202 |     -0.100 |
| CredSweeper 1.21 (rules only) | published  | all true  |          0.994 |                0.939 |   -0.056 |    -0.108 |     -0.029 |
| CredSweeper 1.21 (rules only) | published  | passwords |          0.994 |                0.797 |   -0.198 |    -0.248 |     -0.151 |
| CredSweeper 1.21 (rules only) | consistent | all true  |          0.983 |                0.939 |   -0.045 |    -0.088 |     -0.023 |
| CredSweeper 1.21 (rules only) | consistent | passwords |          0.929 |                0.797 |   -0.132 |    -0.183 |     -0.092 |
| CredSweeper 1.21 (rules only) | faithful   | all true  |          0.959 |                0.939 |   -0.021 |    -0.043 |     -0.009 |
| CredSweeper 1.21 (rules only) | faithful   | passwords |          0.856 |                0.797 |   -0.060 |    -0.093 |     -0.028 |
| Gitleaks 8.30                 | published  | all true  |          0.468 |                0.479 |    0.011 |    -0.014 |      0.040 |
| Gitleaks 8.30                 | published  | passwords |          0.061 |                0.058 |   -0.003 |    -0.037 |      0.032 |
| Gitleaks 8.30                 | consistent | all true  |          0.475 |                0.479 |    0.004 |    -0.026 |      0.034 |
| Gitleaks 8.30                 | consistent | passwords |          0.068 |                0.058 |   -0.009 |    -0.046 |      0.028 |
| Gitleaks 8.30                 | faithful   | all true  |          0.473 |                0.479 |    0.005 |    -0.023 |      0.036 |
| Gitleaks 8.30                 | faithful   | passwords |          0.079 |                0.058 |   -0.021 |    -0.052 |      0.001 |
| detect-secrets                | published  | all true  |          0.206 |                0.119 |   -0.087 |    -0.166 |     -0.046 |
| detect-secrets                | published  | passwords |          0.504 |                0.112 |   -0.392 |    -0.476 |     -0.318 |
| detect-secrets                | consistent | all true  |          0.210 |                0.119 |   -0.091 |    -0.172 |     -0.047 |
| detect-secrets                | consistent | passwords |          0.503 |                0.112 |   -0.391 |    -0.486 |     -0.306 |
| detect-secrets                | faithful   | all true  |          0.140 |                0.119 |   -0.021 |    -0.044 |     -0.009 |
| detect-secrets                | faithful   | passwords |          0.182 |                0.112 |   -0.070 |    -0.120 |     -0.020 |
