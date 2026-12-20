"""The scanner's decision path: Stage 0, then how hard the value is for the LLM to guess.

guesses    = -log10 P(value + closing delimiter | preceding code): how many tries a code model needs to
             write this exact value at this spot.
randomness = that cost per char, as a fraction of what a uniformly random string of the same alphabet costs.

A value is flagged when it needs at least 10^THRESHOLD guesses AND is at least MIN_RANDOMNESS random.
Guesses alone flag long ordinary identifiers; randomness alone ranks short strings badly. Dummy passwords,
names echoed from the key, well-known defaults and anything copied from the lines above fail both.

Callers must score a value at its FIRST occurrence in a file (cli.py does). A repeat is predictable from
the lines above it: scored in place on CredData's original values, ROC-AUC falls from 0.85 to 0.70.
"""
from __future__ import annotations

import math

from .stage0 import stage0

MODEL = "Qwen/Qwen2.5-0.5B"
THRESHOLD = 8.0        # log10 guesses. On CredData's original values F1 is flat from about 8 to 13.
MIN_RANDOMNESS = 0.5   # 0.33 to 0.67 behave alike on CredData and on the synthetic set.


def max_cost_per_char(s: str) -> float:
    """log10 of the alphabet a string draws from: the most a uniformly random char of that kind can cost.
    Letters count as 6 when they are all hex digits next to numbers, else 26 per case; symbols once each."""
    lower, upper = {c for c in s if c.islower()}, {c for c in s if c.isupper()}
    digits = any(c.isdigit() for c in s)
    hexish = digits and lower <= set("abcdef") and upper <= set("ABCDEF")
    n = (10 if digits else 0) + len({c for c in s if not c.isalnum()})
    for case in (lower, upper):
        if case:
            n += 6 if hexish else 26
    return math.log10(max(n, 2))


def combine(guesses: float, text: str) -> float:
    """One score for both conditions: >= THRESHOLD exactly when guesses and randomness both pass."""
    randomness = guesses / (len(text) * max_cost_per_char(text))
    return min(guesses, randomness * THRESHOLD / MIN_RANDOMNESS)


class Router:
    def __init__(self, model_id: str | None = None, threshold: float = THRESHOLD, batch: int = 32):
        self.model_id, self.threshold, self.batch, self._scorer = model_id, threshold, batch, None

    def decide(self, cands: list[tuple[str, str, str]]) -> list[tuple[bool, str, float | None]]:
        """cands: (prefix, text, closing). Returns (flagged, reason, combined score or None) for each."""
        out: list = [None] * len(cands)
        to_llm = []
        for k, (_, text, _) in enumerate(cands):
            v = stage0(text)
            if v:
                out[k] = (v[0] == "flag", v[1], None)
            else:
                to_llm.append(k)
        if to_llm:
            if self._scorer is None:
                from .dp import Scorer
                self._scorer = Scorer(self.model_id or MODEL)
            costs = self._scorer.canonical_many(
                [(cands[k][0], cands[k][1] + cands[k][2]) for k in to_llm], batch=self.batch)
            for k, c in zip(to_llm, costs):
                score = combine(c, cands[k][1])
                out[k] = (score >= self.threshold, "llm", score)
        return out
