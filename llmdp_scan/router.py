"""The scanner's decision path: Stage 0, then the LLM's cost of the value given the code before it.

Score = -log10 P(value + closing delimiter | preceding code) per char, divided by the most a uniformly
random char of the value's alphabet could cost. ~1.0 means "as unpredictable as random"; values the
context predicts (dummy passwords, names echoed from the key, strings repeated from above) score near 0.

The Nostril word filter is off by default. It skips word-like strings before the LLM, which is faster and
more precise on identifiers, but it also skips human-chosen passwords: on CredData with true passwords
restored to word-like form it drops their recall to 3-18% (results/creddata_rehumanized).
"""
from __future__ import annotations

import math
import os
from functools import lru_cache

from .stage0 import stage0

NOSTRIL_CUT = 5.5      # word filter: skips 96% of synthetic identifiers; lowest hex secret scores 6.0
MODEL = "Qwen/Qwen2.5-0.5B"   # as accurate as 1.5B and Coder-1.5B on the synthetic set, 2.3x faster
# F1-optimal on CredData with human-shaped passwords restored (eval/rehumanize.py). Tuning on CredData
# as published gives 0.82, which demands randomness and misses about half of human-chosen passwords.
LLM_THRESHOLD = 0.65
# Batch 32: fastest on an RTX 4060 laptop (larger gives nothing; per-forward overhead dominates).


@lru_cache(maxsize=1)
def _nostril():
    from nostril_detector import nonsense_detector as nd
    data = nd.dataset_from_pickle(os.path.join(os.path.dirname(nd.__file__), "ngram_data.pklz"))
    score = nd._tfidf_score_function(data, len_threshold=25, len_penalty_exp=0.9233, repetition_penalty_exp=0.9674)
    return lambda s: score(nd.sanitize_string(s))


def word_like(s: str) -> bool:
    """Nostril says real words. Strings with no letters always go on (Nostril scores only letters)."""
    return any(c.isalpha() for c in s) and _nostril()(s) < NOSTRIL_CUT


HEX_LOWER, HEX_UPPER = set("abcdef"), set("ABCDEF")


def max_cost_per_char(s: str) -> float:
    """log10 of the alphabet the string draws from: the most a uniformly random char of that kind can cost.
    Letters count as 6 when they are all hex digits next to numbers (keys, hashes, UUIDs), else 26 per case.
    Symbols count once each: in `xxxx-xxxx` or `a.b.c` they are structure, not randomness."""
    lower, upper = {c for c in s if c.islower()}, {c for c in s if c.isupper()}
    digits = any(c.isdigit() for c in s)
    symbols = {c for c in s if not c.isalnum()}
    hexish = digits and lower <= HEX_LOWER and upper <= HEX_UPPER
    n = (10 if digits else 0) + len(symbols)
    for case in (lower, upper):
        if case:
            n += 6 if hexish else 26
    return math.log10(max(n, 2))


class Router:
    def __init__(self, model_id: str | None = None, threshold: float = LLM_THRESHOLD, batch: int = 32,
                 word_filter: bool = False):
        self.model_id, self.threshold, self.batch, self.word_filter = model_id, threshold, batch, word_filter
        self._scorer = None

    def decide(self, cands: list[tuple[str, str, str]]) -> list[tuple[bool, str, float | None]]:
        """cands: (prefix, text, closing). Returns (flagged, reason, LLM score or None) for each."""
        out: list = [None] * len(cands)
        to_llm = []
        for k, (_, text, _) in enumerate(cands):
            v = stage0(text)
            if v:
                out[k] = (v[0] == "flag", v[1], None)
            elif self.word_filter and word_like(text):
                out[k] = (False, "word_like", None)
            else:
                to_llm.append(k)
        if to_llm:
            if self._scorer is None:
                from .dp import Scorer
                self._scorer = Scorer(self.model_id or MODEL)
            costs = self._scorer.canonical_many(
                [(cands[k][0], cands[k][1] + cands[k][2]) for k in to_llm], batch=self.batch)
            for k, c in zip(to_llm, costs):
                score = c / len(cands[k][1]) / max_cost_per_char(cands[k][1])
                out[k] = (score >= self.threshold, "llm", score)
        return out
