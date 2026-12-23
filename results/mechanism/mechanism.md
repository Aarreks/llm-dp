# Change in recall when secrets get their real values back, by kind of secret

Intervals resample repositories. Guessable: under 10^8 guesses (zxcvbn). Repeated: another copy in the 1,300 characters around it.

## CredData

| detector                 | neither (n = 5855)   | repeated only (n = 5239)   | guessable only (n = 1076)   | both (n = 1268)   |
|:-------------------------|:---------------------|:---------------------------|:----------------------------|:------------------|
| CredSweeper (rules + ML) | -6% [-10%, -4%]      | -3% [-13%, -1%]            | -61% [-69%, -53%]           | -68% [-75%, -62%] |
| detect-secrets           | -5% [-9%, -2%]       | -1% [-6%, +1%]             | -43% [-50%, -36%]           | -38% [-45%, -31%] |
| Betterleaks              | -0% [-2%, +2%]       | +2% [+1%, +7%]             | +2% [-0%, +4%]              | +10% [+4%, +15%]  |
| Gitleaks                 | +2% [-3%, +7%]       | +2% [-1%, +6%]             | -1% [-2%, +0%]              | +0% [-1%, +1%]    |
