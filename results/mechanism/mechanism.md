# Change in recall when secrets get their real values back, by kind of secret

Intervals resample repositories. Guessable: under 10^8 guesses (zxcvbn). Repeated: another copy in the 1,300 characters around it. The neural models ran on samples, so their n is smaller; cells with under 30 rows are left out.

## CredData

| detector                 | neither (n = 5855)   | repeated only (n = 5239)   | guessable only (n = 1076)   | both (n = 1268)   |
|:-------------------------|:---------------------|:---------------------------|:----------------------------|:------------------|
| cbx-secrets-detector     | -12% [-23%, -6%]     | -25% [-27%, -11%]          | -63% [-70%, -55%]           | -73% [-79%, -65%] |
| OpenAI Privacy Filter    | -7% [-11%, -4%]      | -1% [-6%, -0%]             | -52% [-64%, -41%]           | -67% [-78%, -57%] |
| CredSweeper (rules + ML) | -6% [-10%, -4%]      | -3% [-13%, -1%]            | -61% [-69%, -53%]           | -68% [-75%, -62%] |
| detect-secrets           | -5% [-9%, -2%]       | -1% [-6%, +1%]             | -43% [-50%, -36%]           | -38% [-45%, -31%] |
| Betterleaks              | -0% [-2%, +2%]       | +2% [+1%, +7%]             | +2% [-0%, +4%]              | +10% [+4%, +15%]  |
| Gitleaks                 | +2% [-3%, +7%]       | +2% [-1%, +6%]             | -1% [-2%, +0%]              | +0% [-1%, +1%]    |

## Issue reports

| detector                 | neither (n = 5016)   | repeated only (n = 393)   | guessable only (n = 43)   | both (n = 33)    |
|:-------------------------|:---------------------|:--------------------------|:--------------------------|:-----------------|
| cbx-secrets-detector     | -3% [-4%, -1%]       | -12% [-21%, -5%]          | too few                   | too few          |
| OpenAI Privacy Filter    | +0% [-1%, +1%]       | -1% [-6%, +3%]            | too few                   | too few          |
| CredSweeper (rules + ML) | +3% [+2%, +4%]       | +1% [-2%, +3%]            | -14% [-27%, -2%]          | -18% [-32%, -6%] |
| detect-secrets           | +4% [+3%, +5%]       | +1% [-2%, +3%]            | +0% [-7%, +6%]            | -12% [-24%, -3%] |
| Betterleaks              | +6% [+4%, +7%]       | +3% [+0%, +6%]            | -2% [-7%, +0%]            | +0% [+0%, +0%]   |
| Gitleaks                 | +6% [+4%, +7%]       | +3% [-0%, +6%]            | +0% [-7%, +7%]            | +0% [+0%, +0%]   |
