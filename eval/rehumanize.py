"""Stress test for CredData's obfuscation artifact.

CredData replaces each true credential character by character with a random one of the same class
(lower -> lower, upper -> upper, digit -> digit, symbols kept). So the class mask survives, and it shows that
most true passwords were human-chosen (`Aaaaa9999.`), not random. The published values are gibberish, which is
exactly what randomness scorers reward.

This script rewrites human-shaped true credentials as plausible human-chosen strings with the SAME mask
(common English words, years, 123), re-scores the value-dependent scorers, and reports how each method's
recall moves. Slot scores never see the value, so they carry over unchanged.

    python eval/rehumanize.py data/creddata.csv results/creddata results/creddata_rehumanized [common|cliche]

Two styles bound the unknown originals: `common` draws frequency-weighted English words (optimistic for a
context model: arbitrary words are hard to guess); `cliche` draws from the words people actually put in
passwords and default credentials (pessimistic: `admin` is exactly what a model expects in a password slot).
"""
import os
import random
import re
import shutil
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

HUMAN = re.compile(r"^(A?a{3,}|A{4,})(9{1,4})?(\.{1,2})?(9{1,4})?$"            # Word, Word123, Word2024!
                   r"|^(a{3,}|A?a{2,})(\.(a{3,}|A?a{2,}|9{1,4})){1,3}$")          # word-word, word.word.99


def mask(s: str) -> str:
    return "".join("a" if c.islower() else "A" if c.isupper() else "9" if c.isdigit() else "." for c in s)


def is_human_shaped(s: str) -> bool:
    return bool(HUMAN.match(mask(s)))


CLICHE = ("admin root test guest demo user login pass welcome qwerty letmein master secret changeit default dragon "
          "monkey shadow sunshine princess football iloveyou superman abc system manager oracle postgres mysql "
          "tomcat jenkins elastic redis mongo kafka server public private access hello world summer winter spring "
          "london hunter ranger batman administrator testtest adminadmin rootroot foobar example temp dev prod "
          "local mypass mypassword secure staging backup service app web api db data sql ftp ssh git docker "
          "vagrant ubuntu centos debian windows linux apple google amazon azure cisco zabbix nagios grafana "
          "rabbit rabbitmq couch couchdb neo wordpress drupal joomla magento django rails spring laravel").split()


def _cliche():
    by_len: dict[int, tuple[list[str], list[float]]] = {}
    for w in dict.fromkeys(CLICHE):
        ws, fs = by_len.setdefault(len(w), ([], []))
        ws.append(w)
        fs.append(1.0)
    return by_len


def _words():
    from wordfreq import top_n_list
    from wordfreq import word_frequency
    by_len: dict[int, tuple[list[str], list[float]]] = {}
    for w in top_n_list("en", 20000):
        if w.isascii() and w.isalpha() and len(w) >= 2:
            ws, fs = by_len.setdefault(len(w), ([], []))
            ws.append(w)
            fs.append(word_frequency(w, "en"))   # people pick common words, so sample by frequency
    return by_len


def rehumanize(s: str, rng: random.Random, words=None) -> str:
    """A plausible human-chosen string with exactly the same class mask as s."""
    words = words or _words()

    def letters(n):
        pick = lambda k: rng.choices(words[k][0], weights=words[k][1])[0]
        if n in words and n <= 10:
            return pick(n)
        k = rng.choice([x for x in range(3, min(n - 2, 10)) if x in words and (n - x in words or n - x > 10)] or
                       [x for x in range(3, min(n - 2, 10)) if x in words] or [0])
        return (pick(k) + letters(n - k)) if k else "".join(rng.choice("etaoinsr") for _ in range(n))

    def digits(n):
        if n == 4 and rng.random() < 0.6:
            return str(rng.randint(1985, 2025))
        return "1234567890"[:n] if rng.random() < 0.5 else "".join(rng.choice("0123456789") for _ in range(n))

    out = []
    for run in re.finditer(r"[a-z]+|[A-Z][a-z]+|[A-Z]+|\d+|[^A-Za-z0-9]+", s):
        r = run.group()
        if r[0].isdigit():
            out.append(digits(len(r)))
        elif r.isalpha():
            w = letters(len(r))
            out.append(w.upper() if r.isupper() else w.capitalize() if r[0].isupper() else w)
        else:
            out.append(r)
    t = "".join(out)
    assert mask(t) == mask(s), (s, t)
    return t


def main(data, src, dst, style="common"):
    from eval.scorers import SCORERS
    from llmdp_scan.dp import Scorer
    from llmdp_scan.router import MODEL, word_like
    from llmdp_scan.stage0 import stage0
    from eval.compare import MAX_PREFIX_CHARS, context_costs

    sc = pd.read_csv(os.path.join(src, "scores.csv"))
    d = pd.read_csv(data, keep_default_na=False)
    d = d[d.id.isin(sc.id)].reset_index(drop=True)
    rng, words = random.Random(0), (_cliche() if style == "cliche" else _words())
    hit = (d.label == 1) & d.candidate.map(is_human_shaped)
    d["rehumanized"] = hit
    d.loc[hit, "candidate"] = [rehumanize(s, rng, words) for s in d.candidate[hit]]
    ch = d[hit]
    rows = list(zip(ch.prefix, ch.candidate, ch.closing))
    new = pd.DataFrame({"id": ch.id.to_numpy()})
    for name, fn in SCORERS.items():
        new[name] = [fn(*r) for r in rows]
    new["s0"] = [(stage0(s) or ("", ""))[0] for s in ch.candidate]
    new["word_like"] = [word_like(s) for s in ch.candidate]
    scorer = Scorer(MODEL)
    new["llm_cost"] = scorer.canonical_many([(p[-MAX_PREFIX_CHARS:], s + (c or "")) for p, s, c in rows], batch=8)
    new["llm_cost_none"], new["llm_cost_line"], _ = context_costs(scorer, rows)
    sc = sc.set_index("id")
    sc.loc[new.id, new.columns[1:]] = new.set_index("id")
    os.makedirs(dst, exist_ok=True)
    sc.reset_index().to_csv(os.path.join(dst, "scores.csv"), index=False)
    shutil.copy(os.path.join(src, "scores_ms.csv"), os.path.join(dst, "scores_ms.csv"))
    d.to_csv(os.path.join(dst, "data.csv"), index=False)
    print(f"rehumanized {int(hit.sum())} of {int((d.label == 1).sum())} true credentials "
          f"({hit.sum() / (d.label == 1).sum():.1%}); e.g. {ch.candidate.head(12).tolist()}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
