# LLM-DP Secret Scanner — Research Scan and Spec

Nov 26, 2026 · @Alex Giang

## TL;DR

Build **llmdp-scan**, a secret scanner for source code. It replaces the Shannon-entropy check that tools like TruffleHog use with the token-DP cost from llm-password, scored with the surrounding code as the prompt. The cost is log10 units per character.

Evaluate it on SecretBench against entropy rules, regex rules, and a prompted-LLM classifier. Then make it fast enough to run as a pre-commit hook.

Why this one: it is practical, a public labeled benchmark already exists, and most of the llm-password code carries over. Our search turned up no prior work that uses tokenization-marginal LLM likelihood for secret detection. Existing LLM secret detectors prompt or fine-tune a classifier instead.

## Prior work

Each piece has been studied on its own. What we did not find is LLM string likelihood, summed over tokenizations, used as a randomness measure for secrets. This was a quick search, not an exhaustive literature review.

| Area | What exists | Gap we can use |
| --- | --- | --- |
| Summing over tokenizations | [Should you marginalize over possible tokenizations?](https://arxiv.org/abs/2306.17757) (ACL 2023) finds the canonical-vs-marginal log-likelihood gap is at most 0.5% in most cases, but larger for long complex words. [Where is the signal in tokenization space?](https://arxiv.org/abs/2408.08541) shows the exact marginal is computationally hard and estimates it by sampling. | Secrets and passwords are exactly the "long complex word" regime, so the DP should matter more here than on normal text. This is a measurable claim. |
| LLM password models | [PassGPT](https://arxiv.org/abs/2306.01545) is GPT-2 trained from scratch on leaked passwords. Its probabilities line up with strength estimators. | It needs leak training data and has no context. llm-password is zero-shot on a general model and conditions on a prompt. |
| LLM secret detection | [Rahman et al. 2025](https://arxiv.org/abs/2504.18784) extracts candidates with regex, then classifies them with prompted or fine-tuned LLMs, evaluated on 818 repos. [Hard-coded credentials via LLMs](https://arxiv.org/abs/2506.13090) and [secret leaks in issue reports](https://arxiv.org/abs/2410.23657) also classify. | All of these ask the model for a label. None use likelihood. Exp 2B in llm-password already showed direct rating does worse than continuation scoring for passwords. |
| Entropy-based scanners | TruffleHog, Gitleaks, and similar tools rely on regex plus entropy, which produces high false positive rates ([SecretBench](https://arxiv.org/abs/2303.06729)). | Shannon entropy flags long identifiers and placeholders. An LLM sees that `TestScrapeLoopRunReports` is cheap to predict. |
| Perplexity filters | A [perplexity-based jailbreak detector](https://huggingface.co/blog/waseem-hamshawi/perplexity-based-jailbreak) reports that API-key-shaped strings trigger its false positives. | That is evidence the signal exists: LLM surprisal separates random tokens from normal text. |
| Benchmark | [SecretBench](https://arxiv.org/abs/2303.06729) (MSR 2023) has 97,479 labeled candidates, 15,084 of them true secrets, from 818 GitHub repos in 49 languages. | A ready-made evaluation set, so we don't hand-label anything. |

The other directions from the earlier brainstorm are also already explored with LLMs. [Honeyword generation](https://arxiv.org/abs/2404.16118) uses prompting. Domain squatting has [PhishReplicant](https://arxiv.org/abs/2310.11763), [DomainLynx](https://arxiv.org/abs/2410.02095), and [fine-tuned typosquat classifiers](https://arxiv.org/abs/2503.22406).

## Why this direction

Secret scanning is the only candidate that is practical, has a labeled benchmark today, and still leaves the likelihood angle open.

| Direction | Who uses it | Labeled data today | What's already done | Repo reuse |
| --- | --- | --- | --- | --- |
| **Secret scanning** (pick) | Any dev team, pre-commit and CI | SecretBench | LLM classifiers, not likelihood | High: same scorer, new prompt |
| Context gain for passwords | Signup forms | None. Linking passwords to real PII raises ethics problems | Targeted guessing exists | High |
| Honeyword flatness | Few real deployments | Needs leaked password sets | LLM generation done | Medium |
| Phishing domains | Security vendors | Must be collected | Several LLM systems | Medium |
| Edit-neighborhood DP | Method, not product | Not needed | Not found | High, but research only |

The edit-neighborhood DP can be added to the scanner later as an extension: "is this a light mutation of a known placeholder?"

A paper on this can name concrete numbers: false-positive rate at fixed recall against TruffleHog-style entropy, on a public benchmark, plus latency on real repos. The tool can be released as a CLI people can actually run.

## Spec

### Goal

Cut false positives in secret scanning compared with entropy rules, at the same recall. Also keep per-candidate latency low enough for a pre-commit hook.

### Hypotheses

1. **H1.** LLM-DP cost per character separates true secrets from false candidates better than Shannon entropy does.
2. **H2.** Conditioning on the code before the string lowers the cost of non-secrets more than the cost of secrets. Context gain = cost(neutral prompt) − cost(code prompt), in log10 units.
3. **H3.** The canonical-tokenization score and the DP marginal differ more on secrets than on normal text, so the DP is worth its cost here.
4. **H4.** With KV caching and batching, a 1.5B model scores a typical commit in under a few seconds on one GPU. The exact target is set after the first profile.

### Pipeline

1. **Candidates.** Use SecretBench's candidate strings for evaluation, and Gitleaks/TruffleHog regex extraction for real repos.
2. **Stage 0 prechecks** (same role as zxcvbn + Aho-Corasick in llm-password):
   - Known provider formats with checksums or fixed prefixes (`AKIA…`, `sk_live_…`) are flagged directly.
   - A placeholder dictionary (`changeme`, `your_api_key_here`, `xxxx`) rejects directly.
3. **LLM-DP score.**
   - Prompt = the preceding N lines of the file, up to and including the opening quote.
   - Target = the candidate string plus its closing delimiter. Including the closing quote forces the string to end there, which also fixes the overshoot-token issue in the current scorer.
   - Features: cost per char, total cost, context gain, capped cost (C = 2.5 as in the capped demo).
4. **Decision.** First a single threshold on cost per char. Then a small logistic regression on \[cost/char, Shannon entropy, length, context gain\], trained on a repo-disjoint split.

### Baselines

| Baseline | Why it's there |
| --- | --- |
| Shannon entropy threshold (TruffleHog-style) | The thing we claim to replace |
| Gitleaks / TruffleHog default rules | What developers run today |
| Canonical-tokenization log-prob, same model, no DP | Isolates what the DP adds (H3) |
| Same model, prompted "is this a real secret?" | Mirrors Exp 2B: likelihood vs direct rating |

### Metrics

- Precision, recall, F1, PR-AUC
- False-positive rate at 95% recall (the number a team feels)
- All of the above broken down by secret type, since provider keys with fixed formats are already easy for regex
- p50/p99 latency per candidate, and candidates per second

### Data handling

- Split SecretBench by repository so no repo appears in both train and test.
- Never test whether a found key is live. Score strings only.

### Systems work

The current `batch_next_logprobs` re-runs the prompt plus the full token path for every state at every character index. Fixes, in order:

1. Cache the prompt's KV once per candidate.
2. Store DP paths as a trie and extend each node's KV by one token, instead of recomputing from scratch.
3. Batch states across candidates in the same file, since they share most of the prompt.
4. Optional: port the scorer loop to C++ on top of llama.cpp. This is the latency project already planned.

### Milestones

1. Week 1: get SecretBench access and reproduce the entropy and Gitleaks baselines.
2. Week 2: port the DP scorer with code-context prompts and closing-quote targets, then run it on a 2k-candidate sample.
3. Weeks 3–4: full evaluation plus ablations (context vs neutral, DP vs canonical, capped vs uncapped, model size).
4. Weeks 5–6: KV cache, trie, batching, and latency numbers.
5. Weeks 7–8: CLI, pre-commit hook, and the writeup.

### Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| SecretBench keys come from public GitHub, so the model may have memorized them | Real secrets look cheap and recall drops | Also score freshly generated keys in the same formats, placed in the same contexts. Report the gap, since it doubles as a memorization finding. |
| Fixed-format provider keys are already caught by regex | LLM looks unimpressive overall | Report generic secrets (passwords in configs, custom tokens) separately. That is where entropy tools struggle most. |
| SecretBench access is slow (hosted on BigQuery) | Week 1 slips | Start with a self-built sample from public repos using Gitleaks plus hand labels. |
| DP too slow on long candidates such as PEM keys | Latency target missed | Route multi-line keys to Stage 0 by format. They don't need a likelihood score. |

## Open questions

- [ ] Who owns what? One natural split is evaluation and modeling vs systems and latency.
- [ ] Output: blog post plus open-source tool, or a workshop paper (security or mining-software-repositories venue)?
- [ ] Model: keep Qwen2.5-1.5B from llm-password, or try a newer small model? H3 should be checked on both.
- [ ] Compute: is Colab enough for the full SecretBench run, or do we need a rented GPU?
- [ ] Is the extra time worth spending on the edit-neighborhood DP for near-placeholder strings?
