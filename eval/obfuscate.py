"""Structure-preserving obfuscation of a credential.

CredData replaces every character of a true credential with a random one of the same class. That destroys
two things scanners key on: whether the value is made of words, and how guessable it is. This keeps both:

  * zxcvbn splits the value into dictionary words, years, keyboard walks, sequences and leftover characters;
  * a dictionary word becomes another word from the same list, same length, similar popularity rank;
  * a year becomes another year; sequences, repeats and keyboard walks stay (they carry no secret);
  * leftover characters, and whole values that are mostly not words, take CredData's own scramble, so
    provider prefixes and key formats stay as CredData keeps them;
  * a value that is no one's secret stays as it is: zxcvbn cracks it in under 1,000 guesses (`password`,
    `admin`), or it is a true credential in at least `K_REPOS` unrelated repositories.
"""
import hashlib
import random

from zxcvbn import matching, zxcvbn
from zxcvbn.frequency_lists import FREQUENCY_LISTS

K_REPOS = 3
MAX_LEN = 64          # longer values are keys; matching is quadratic and finds only chance words in them
EASY_LOG10 = 3.0
MIN_WORD = 4          # shorter dictionary hits are mostly chance
WORD_COVER = 0.4      # below this share of dictionary-word characters the value is treated as random
_BY_LEN = {name: {} for name in FREQUENCY_LISTS}
for _name, _words in FREQUENCY_LISTS.items():
    for _rank, _w in enumerate(_words, 1):
        _BY_LEN[_name].setdefault(len(_w), []).append((_rank, _w))


def _mask(s: str) -> str:
    return "".join("a" if c.isalpha() else "9" if c.isdigit() else "." for c in s)


def _recase(word: str, like: str) -> str:
    return "".join(c.upper() if o.isupper() else c for c, o in zip(word, like))


def _similar_words(m):
    """Words from the same list with the same length and shape and a similar popularity rank."""
    pool = _BY_LEN[m["dictionary_name"]].get(len(m["token"]), [])
    shape = _mask(m["matched_word"])
    for spread in (2, 4, 16):
        near = [w for r, w in pool if m["rank"] / spread <= r <= m["rank"] * spread and w != m["matched_word"]
                and _mask(w) == shape]
        if near:
            return near
    return []


def segments(value: str):
    """Non-overlapping zxcvbn matches that cover the most characters (zxcvbn's own cover minimizes guesses
    instead, and folds words such as `-horse-` into brute-force runs)."""
    usable = []
    for m in matching.omnimatch(value):
        n = m["j"] - m["i"] + 1
        if m["pattern"] == "dictionary" and not m.get("l33t") and not m.get("reversed") and n >= MIN_WORD:
            if _similar_words(m):
                usable.append(m)
        elif m["pattern"] in ("sequence", "repeat", "spatial") and n >= 3:
            usable.append(m)
        elif m["pattern"] == "regex" and m.get("regex_name") == "recent_year":
            usable.append(m)
    usable.sort(key=lambda m: (m["j"], m["i"]))
    best = [(0, [])] * (len(value) + 1)   # best[k]: (chars covered, matches) using value[:k]
    for k in range(1, len(value) + 1):
        best[k] = best[k - 1]
        for m in usable:
            if m["j"] + 1 == k:
                covered = best[m["i"]][0] + (k - m["i"])
                if covered > best[k][0] or (covered == best[k][0] and len(best[m["i"]][1]) + 1 < len(best[k][1])):
                    best[k] = (covered, best[m["i"]][1] + [m])
    return best[len(value)][1]


def faithful(value: str, scrambled: str, repos_with_value: int = 1, salt: str = "") -> str:
    """value: the true credential. scrambled: CredData's replacement for it (same length)."""
    if repos_with_value >= K_REPOS:
        return value
    if len(value) > MAX_LEN or len(value) != len(scrambled):
        return scrambled
    if zxcvbn(value)["guesses_log10"] < EASY_LOG10:
        return value
    found = segments(value)
    if sum(m["j"] - m["i"] + 1 for m in found if m["pattern"] == "dictionary") < WORD_COVER * len(value):
        return scrambled   # a random key: chance words and runs inside it are not structure, and keeping them leaks
    rng = random.Random(hashlib.sha256(f"{salt}|{value}".encode()).digest())
    out = list(scrambled)
    for m in found:
        i, j, new = m["i"], m["j"] + 1, None
        if m["pattern"] == "dictionary":
            new = _recase(rng.choice(_similar_words(m)), m["token"])
        elif m["pattern"] == "regex":
            new = str(rng.randint(1950, 2029))
        else:
            new = m["token"]
        if new is not None and len(new) == j - i:
            out[i:j] = new
    return "".join(out)
