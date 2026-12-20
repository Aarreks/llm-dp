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


NOSTRIL_CUT = 5.5   # below this Nostril calls a string word-like


@lru_cache(maxsize=1)
def _nostril():
    from nostril_detector import nonsense_detector as nd
    data = nd.dataset_from_pickle(os.path.join(os.path.dirname(nd.__file__), "ngram_data.pklz"))
    score = nd._tfidf_score_function(data, len_threshold=25, len_penalty_exp=0.9233, repetition_penalty_exp=0.9674)
    return lambda s: score(nd.sanitize_string(s))


def nostril(p, s, c):
    return _nostril()(s)


def word_like(s: str) -> bool:
    """The "word filter": Nostril says real words. Strings with no letters never count as word-like."""
    return any(c.isalpha() for c in s) and _nostril()(s) < NOSTRIL_CUT


HUMAN = re.compile(r"^(A?a{3,}|A{4,})(9{1,4})?(\.{1,2})?(9{1,4})?$"            # Word, Word123, Word2024!
                   r"|^(a{3,}|A?a{2,})(\.(a{3,}|A?a{2,}|9{1,4})){1,3}$")          # word-word, word.word.99


def mask(s: str) -> str:
    return "".join("a" if c.islower() else "A" if c.isupper() else "9" if c.isdigit() else "." for c in s)


def is_human_shaped(s: str) -> bool:
    """Class mask looks human-chosen. CredData's scrambling keeps the mask, so this works on either version."""
    return bool(HUMAN.match(mask(s)))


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
