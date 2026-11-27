# synthetic.csv: 540 candidates, 300 secrets

Higher score = more secret-like. FPR@95R = false-positive rate at 95% recall.

|                     |       n |   PR-AUC |   ROC-AUC |   FPR@95R |
|:--------------------|--------:|---------:|----------:|----------:|
| entropy             | 540.000 |    0.702 |     0.760 |     0.642 |
| canonical_per_char  | 540.000 |    0.873 |     0.905 |     0.287 |
| yes_no              | 540.000 |    0.571 |     0.533 |     0.883 |
| dp_neutral_per_char | 540.000 |    0.880 |     0.899 |     0.350 |
| dp_per_char         | 540.000 |    0.895 |     0.910 |     0.283 |
| context_gain        | 540.000 |    0.611 |     0.535 |     0.850 |
| logreg              | 540.000 |    0.914 |     0.912 |     0.362 |
| pipeline            | 540.000 |    0.943 |     0.937 |     0.271 |

## ROC-AUC per category (category vs all rows of the other label)

|              |   entropy |   dp_per_char |   pipeline |
|:-------------|----------:|--------------:|-----------:|
| generic_b62  |     0.870 |         0.978 |      0.978 |
| generic_b64  |     0.884 |         0.977 |      0.977 |
| generic_hex  |     0.593 |         0.735 |      0.747 |
| hash         |     0.353 |         0.767 |      0.834 |
| identifier   |     0.834 |         1.000 |      1.000 |
| password     |     0.630 |         0.983 |      0.983 |
| placeholder  |     0.927 |         0.986 |      1.000 |
| provider     |     0.821 |         0.877 |      1.000 |
| uuid         |     0.801 |         1.000 |      1.000 |
| version_path |     0.883 |         0.797 |      0.851 |

## Canonical minus DP cost per char, by label (H3)

non-secret 0.082, secret 0.048

## Latency (code + neutral DP, seconds per candidate)

p50 2.61, p99 30.24
