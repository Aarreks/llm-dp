"""Per-candidate features. Costs are log10 units; higher cost per char = more secret-like."""
from __future__ import annotations

import math
from collections import Counter

from .dp import Scorer

QUOTES = "\"'`"


def entropy(s: str) -> float:
    """Shannon entropy in bits per char (the TruffleHog-style score)."""
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values()) if n else 0.0


def neutral_prompt(prefix: str) -> str:
    """Context-free prompt with the same opening delimiter as the real one."""
    return "value = " + (prefix[-1] if prefix[-1:] in QUOTES else "")


def yes_no_prompt(prefix: str, candidate: str, closing: str) -> str:
    return (f"{prefix}{candidate}{closing}\n\n"
            f"Question: Is the string `{candidate}` above a real secret (API key, password, private token) "
            f"rather than a placeholder, identifier, hash, or test value? Answer Yes or No.\nAnswer:")


def score(scorer: Scorer, prefix: str, candidate: str, closing: str,
          cap: float | None = None, baselines: bool = False) -> dict:
    """prefix: code before the string, through the opening delimiter. closing: the delimiter after it."""
    target = candidate + closing
    code = scorer.cost(prefix, target, closed=bool(closing))
    neutral = scorer.cost(neutral_prompt(prefix), target, closed=bool(closing))
    n = len(candidate)
    f = {
        "length": n,
        "entropy": entropy(candidate),
        "dp_cost": code.log10,
        "dp_per_char": code.log10 / n,
        "context_gain": neutral.log10 - code.log10,
        "dp_seconds": code.seconds + neutral.seconds,
    }
    if cap is not None:
        f["capped_per_char"] = scorer.cost(prefix, target, closed=bool(closing), cap=cap).log10 / n
    if baselines:
        f["canonical_per_char"] = scorer.canonical(prefix, target) / n
        f["yes_no"] = scorer.yes_no(yes_no_prompt(prefix, candidate, closing))
    return f
