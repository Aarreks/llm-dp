"""The scanner's decision path: Stage 0 -> Nostril skips word-like strings -> LLM randomness.

Nostril (character n-gram TF-IDF) is reliable only at its low end: a low score means "made of real
words" (identifiers, paths, version tags). Its high end can't separate keys from hashes or UUIDs, so
everything else goes to the LLM. Its cost per char is divided by the most a char from the string's
character set could cost (log10 16 for hex, log10 62 for base62, ...), so a random hex key and a random
base64 key both score ~1.0. Constants are from the synthetic smoke set (eval/pareto.py).
"""
from __future__ import annotations

import math
import os
import re
from functools import lru_cache

from .stage0 import stage0

NOSTRIL_CUT = 5.5      # skips 96% of smoke-set identifiers; lowest hex secret scores 6.0
MODEL = "Qwen/Qwen2.5-0.5B"   # as accurate as 1.5B and Coder-1.5B on the smoke set, 2.3x faster
LLM_THRESHOLD = 0.98   # LLM cost / max possible cost; 95% recall on the smoke set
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


def max_cost_per_char(s: str) -> float:
    """log10 of the alphabet the string draws from: hex, or the union of the char classes it uses."""
    if re.fullmatch(r"[0-9a-f]+|[0-9A-F]+", s) and not s.isdigit():
        return math.log10(16)
    classes = [(r"[a-z]", 26), (r"[A-Z]", 26), (r"\d", 10), (r"[^A-Za-z0-9]", 32)]
    return math.log10(sum(n for p, n in classes if re.search(p, s)))


class Router:
    def __init__(self, model_id: str | None = None, threshold: float = LLM_THRESHOLD, batch: int = 32):
        self.model_id, self.threshold, self.batch, self._scorer = model_id, threshold, batch, None

    def decide(self, cands: list[tuple[str, str, str]]) -> list[tuple[bool, str, float | None]]:
        """cands: (prefix, text, closing). Returns (flagged, reason, LLM randomness or None) for each."""
        out: list = [None] * len(cands)
        to_llm = []
        for k, (_, text, _) in enumerate(cands):
            v = stage0(text)
            if v:
                out[k] = (v[0] == "flag", v[1], None)
            elif word_like(text):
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
