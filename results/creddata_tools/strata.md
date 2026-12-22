# Password recall by the strength of the real password

Scored by value.

| tool                          | real password is                          |   n |   repos |   published |   consistent |   faithful |   original |   original - published |   95% low |   95% high |
|:------------------------------|:------------------------------------------|----:|--------:|------------:|-------------:|-----------:|-----------:|-----------------------:|----------:|-----------:|
| CredSweeper 1.21 (rules + ML) | trivial (< 10^3 guesses, e.g. `password`) | 646 |     109 |       0.975 |        0.805 |      0.308 |      0.305 |                 -0.670 |    -0.783 |     -0.544 |
| CredSweeper 1.21 (rules + ML) | weak (10^3 to 10^6)                       | 934 |     130 |       0.982 |        0.936 |      0.609 |      0.375 |                 -0.607 |    -0.693 |     -0.510 |
| CredSweeper 1.21 (rules + ML) | medium (10^6 to 10^10)                    | 547 |     112 |       0.989 |        0.936 |      0.669 |      0.426 |                 -0.563 |    -0.696 |     -0.440 |
| CredSweeper 1.21 (rules + ML) | strong (> 10^10)                          | 442 |      85 |       0.986 |        0.955 |      0.885 |      0.783 |                 -0.204 |    -0.328 |     -0.127 |
| CredSweeper 1.21 (rules only) | trivial (< 10^3 guesses, e.g. `password`) | 646 |     109 |       0.995 |        0.834 |      0.653 |      0.653 |                 -0.342 |    -0.455 |     -0.253 |
| CredSweeper 1.21 (rules only) | weak (10^3 to 10^6)                       | 934 |     130 |       0.994 |        0.946 |      0.885 |      0.808 |                 -0.185 |    -0.252 |     -0.119 |
| CredSweeper 1.21 (rules only) | medium (10^6 to 10^10)                    | 547 |     112 |       0.996 |        0.978 |      0.945 |      0.837 |                 -0.159 |    -0.246 |     -0.092 |
| CredSweeper 1.21 (rules only) | strong (> 10^10)                          | 442 |      85 |       0.995 |        0.973 |      0.986 |      0.934 |                 -0.061 |    -0.113 |     -0.030 |
| detect-secrets                | trivial (< 10^3 guesses, e.g. `password`) | 646 |     109 |       0.376 |        0.358 |      0.020 |      0.020 |                 -0.356 |    -0.444 |     -0.283 |
| detect-secrets                | weak (10^3 to 10^6)                       | 934 |     130 |       0.476 |        0.471 |      0.128 |      0.055 |                 -0.422 |    -0.505 |     -0.342 |
| detect-secrets                | medium (10^6 to 10^10)                    | 547 |     112 |       0.574 |        0.590 |      0.243 |      0.088 |                 -0.486 |    -0.615 |     -0.341 |
| detect-secrets                | strong (> 10^10)                          | 442 |      85 |       0.665 |        0.676 |      0.459 |      0.400 |                 -0.265 |    -0.452 |     -0.101 |
| Gitleaks 8.30                 | trivial (< 10^3 guesses, e.g. `password`) | 646 |     109 |       0.011 |        0.009 |      0.011 |      0.011 |                  0.000 |     0.000 |      0.000 |
| Gitleaks 8.30                 | weak (10^3 to 10^6)                       | 934 |     130 |       0.003 |        0.009 |      0.009 |      0.000 |                 -0.003 |    -0.007 |      0.000 |
| Gitleaks 8.30                 | medium (10^6 to 10^10)                    | 547 |     112 |       0.086 |        0.099 |      0.157 |      0.095 |                  0.009 |    -0.136 |      0.159 |
| Gitleaks 8.30                 | strong (> 10^10)                          | 442 |      85 |       0.226 |        0.240 |      0.233 |      0.206 |                 -0.020 |    -0.070 |      0.021 |
| Betterleaks                   | trivial (< 10^3 guesses, e.g. `password`) | 646 |     109 |       0.607 |        0.537 |      0.680 |      0.686 |                  0.079 |    -0.002 |      0.152 |
| Betterleaks                   | weak (10^3 to 10^6)                       | 934 |     130 |       0.642 |        0.683 |      0.703 |      0.704 |                  0.062 |     0.023 |      0.116 |
| Betterleaks                   | medium (10^6 to 10^10)                    | 547 |     112 |       0.680 |        0.744 |      0.748 |      0.751 |                  0.071 |     0.036 |      0.110 |
| Betterleaks                   | strong (> 10^10)                          | 442 |      85 |       0.633 |        0.613 |      0.638 |      0.629 |                 -0.005 |    -0.035 |      0.017 |

# Robustness of the overall password drop

| tool                          | passwords                                      |    n |   published |   consistent |   faithful |   original |   original - published |   95% low |   95% high |
|:------------------------------|:-----------------------------------------------|-----:|------------:|-------------:|-----------:|-----------:|-----------------------:|----------:|-----------:|
| CredSweeper 1.21 (rules + ML) | all rows                                       | 2569 |       0.982 |        0.906 |      0.594 |      0.438 |                 -0.544 |    -0.623 |     -0.478 |
| CredSweeper 1.21 (rules + ML) | each repository weighted equally               | 2569 |       0.971 |        0.910 |      0.565 |      0.399 |                 -0.572 |    -0.628 |     -0.515 |
| CredSweeper 1.21 (rules + ML) | values never labeled non-secret in these files | 2088 |       0.985 |        0.943 |      0.677 |      0.515 |                 -0.469 |    -0.545 |     -0.407 |
| CredSweeper 1.21 (rules only) | all rows                                       | 2569 |       0.995 |        0.930 |      0.857 |      0.797 |                 -0.198 |    -0.248 |     -0.151 |
| CredSweeper 1.21 (rules only) | each repository weighted equally               | 2569 |       0.991 |        0.934 |      0.817 |      0.766 |                 -0.225 |    -0.270 |     -0.183 |
| CredSweeper 1.21 (rules only) | values never labeled non-secret in these files | 2088 |       0.995 |        0.964 |      0.906 |      0.841 |                 -0.155 |    -0.208 |     -0.105 |
| detect-secrets                | all rows                                       | 2569 |       0.504 |        0.503 |      0.183 |      0.112 |                 -0.392 |    -0.476 |     -0.319 |
| detect-secrets                | each repository weighted equally               | 2569 |       0.499 |        0.464 |      0.157 |      0.096 |                 -0.403 |    -0.459 |     -0.349 |
| detect-secrets                | values never labeled non-secret in these files | 2088 |       0.527 |        0.539 |      0.216 |      0.137 |                 -0.390 |    -0.492 |     -0.303 |
| Gitleaks 8.30                 | all rows                                       | 2569 |       0.061 |        0.068 |      0.079 |      0.058 |                 -0.003 |    -0.037 |      0.032 |
| Gitleaks 8.30                 | each repository weighted equally               | 2569 |       0.065 |        0.063 |      0.070 |      0.057 |                 -0.008 |    -0.025 |      0.007 |
| Gitleaks 8.30                 | values never labeled non-secret in these files | 2088 |       0.073 |        0.081 |      0.095 |      0.070 |                 -0.002 |    -0.039 |      0.039 |
| Betterleaks                   | all rows                                       | 2569 |       0.640 |        0.647 |      0.696 |      0.697 |                  0.057 |     0.028 |      0.088 |
| Betterleaks                   | each repository weighted equally               | 2569 |       0.670 |        0.640 |      0.680 |      0.686 |                  0.017 |    -0.001 |      0.034 |
| Betterleaks                   | values never labeled non-secret in these files | 2088 |       0.645 |        0.677 |      0.691 |      0.690 |                  0.045 |     0.021 |      0.076 |
