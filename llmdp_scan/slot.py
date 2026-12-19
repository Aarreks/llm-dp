"""Value-blind slot typing: does a secret belong at this position?

Public code is full of scrubbed secrets: `api_key = "YOUR_API_KEY"`, `password: <password>`. A code LM has
therefore learned where placeholders-for-secrets go. We read that off directly: the probability the model
gives to secret placeholders right after the code prefix, against placeholders for other kinds of value.
The candidate string itself is never shown to the model, so the score cannot be fooled (or flattered) by
how random the value looks.
"""
from __future__ import annotations

import math

SECRET = ["YOUR_API_KEY", "your_api_key", "<your-api-key>", "<api-key>", "YOUR_SECRET_KEY", "your-secret-key",
          "<secret>", "YOUR_TOKEN", "your_token_here", "<token>", "YOUR_PASSWORD", "your_password", "<password>",
          "changeme", "CHANGE_ME", "xxxxxxxx", "XXXXXXXX", "********", "REDACTED", "password", "secret"]
OTHER = ["<uuid>", "<id>", "<hash>", "<sha256>", "<commit-sha>", "<version>", "<name>", "<username>", "<email>",
         "<url>", "<path>", "<host>", "example", "example.com", "user@example.com", "localhost", "John Doe",
         "foo", "test", "default", "TODO"]
FAMILY = SECRET + OTHER


def _lse(xs):
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def slot_score(lps: list[float]) -> float:
    """log P(secret placeholder | prefix) - log P(other placeholder | prefix). > 0: a secret belongs here."""
    return _lse(lps[:len(SECRET)]) - _lse(lps[len(SECRET):])


class SlotScorer:
    def __init__(self, scorer):
        self.sc = scorer
        self.family = [scorer.encode(s) for s in FAMILY]

    def score(self, prefix: str, target: str | None = None):
        """Returns (slot score, family log-probs, next-token entropy, -log10 P(target) or None)."""
        conts = self.family + ([self.sc.encode(target)] if target else [])
        lps, ent = self.sc.continuations(prefix, conts)
        cost = -lps[-1] / math.log(10) if target else None
        fam = lps[:len(FAMILY)]
        return slot_score(fam), fam, ent, cost
