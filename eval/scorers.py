"""Cheap baseline scorers. Each maps (prefix, candidate, closing) to a number; higher = more secret-like."""
import json
import os
import re
from functools import lru_cache

from llmdp_scan.features import entropy

HERE = os.path.dirname(os.path.abspath(__file__))


@lru_cache(maxsize=1)
def _gibberish():
    import detect_secrets.filters.gibberish as g
    from gibberish_detector.detector import Detector
    g.initialize()
    return Detector(model=g.get_model(), threshold=3.7)


def gibberish(p, s, c):
    """detect-secrets' gibberish filter: 2-char Markov chain probability of being gibberish."""
    return _gibberish().calculate_probability_of_being_gibberish(s.lower())


def nostril(p, s, c):
    from llmdp_scan.router import _nostril
    return _nostril()(s)


@lru_cache(maxsize=2)
def _tokenizer(name):
    if name == "cl100k":
        import tiktoken
        enc = tiktoken.get_encoding("cl100k_base")
        return lambda s: len(enc.encode(s, disallowed_special=()))
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(name)
    return lambda s: len(tok.encode(s, add_special_tokens=False))


def token_eff_cl100k(p, s, c):
    """Token efficiency (Aikido/Gitleaks, 2026) as tokens per char: random strings split into more tokens."""
    return _tokenizer("cl100k")(s) / len(s)


def token_eff_qwen(p, s, c):
    return _tokenizer("Qwen/Qwen2.5-0.5B")(s) / len(s)


@lru_cache(maxsize=1)
def _gitleaks():
    g = json.load(open(os.path.join(HERE, "gitleaks_generic.json"), encoding="utf-8"))
    fix = lambda rx: re.compile(rx.replace(r"\z", r"\Z"))
    secret_allow = [fix(r) for a in g["allowlists"] if "regexTarget" not in a for r in a["regexes"]]
    match_allow = [fix(r) for a in g["allowlists"] if a.get("regexTarget") == "match" for r in a["regexes"]]
    line_allow = [fix(r) for a in g["allowlists"] if a.get("regexTarget") == "line" and "paths" not in a
                  for r in a["regexes"]]
    stop = [w.lower() for a in g["allowlists"] for w in a.get("stopwords", [])]
    return fix(g["regex"]), g["entropy"], secret_allow, match_allow, line_allow, stop


def gitleaks_generic(p, s, c):
    """Gitleaks generic-api-key rule on the candidate's line: keyword regex, allowlists, stopwords.
    Returns the captured value's entropy (Gitleaks flags at >= 3.5), or -1e9 if the rule doesn't fire."""
    rx, _, secret_allow, match_allow, line_allow, stop = _gitleaks()
    line = p.rsplit("\n", 1)[-1] + s + (c if c != "\n" else "")
    start = len(line) - len(s) - (len(c) if c != "\n" else 0)
    for m in rx.finditer(line):
        if m.start(1) > start + len(s) or m.end(1) < start:
            continue
        sec = m.group(1)
        if any(a.search(sec) for a in secret_allow) or any(a.search(m.group(0)) for a in match_allow) \
                or any(a.search(line) for a in line_allow) or any(w in sec.lower() for w in stop):
            return -1e9
        return entropy(sec)
    return -1e9


SCORERS = {"entropy": lambda p, s, c: entropy(s), "gibberish": gibberish, "nostril": nostril,
           "token_eff_cl100k": token_eff_cl100k, "token_eff_qwen": token_eff_qwen,
           "gitleaks_generic": gitleaks_generic}
