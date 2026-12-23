"""Tests for the parts of eval/ that the paper's numbers depend on. No downloads, no private data."""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval")]

from eval.issues import value_of
from eval.obfuscate import faithful
from eval.scorers import mask
from eval.tools import bootstrap, flags, prf


def rows(*spans):
    return pd.DataFrame([{"path": p, "a": a, "b": b, "repo": p} for p, a, b in spans])


def test_a_repeated_value_counts_once_reported():
    r = rows(("f", 1, 1), ("f", 5, 5), ("f", 9, 9), ("g", 1, 1))
    line, value = flags(r, [("f", 1, 1, "rule")], ["s3cret", "s3cret", "other", "s3cret"])
    assert line.tolist() == [True, False, False, False]
    assert value.tolist() == [True, True, False, False]   # the copy in the same file, not in another file


def test_prf():
    p, r, f1 = prf(np.array([1, 1, 0, 0], bool), np.array([1, 0, 1, 0], bool))
    assert (p, r, round(f1, 6)) == (0.5, 0.5, 0.5)


def test_bootstrap_interval_covers_a_constant_drop():
    r = rows(*[(str(k % 5), k, k) for k in range(50)])
    y = np.ones(50, bool)
    lo, hi = bootstrap(r, y, y, ~y, y)
    assert lo == hi == -1.0


def test_faithful_scramble_keeps_shape_and_defaults():
    assert faithful("password", "qzkvbnwx") == "password"                  # nobody's secret
    key = "q8Zt2LmVx91KpR4wTy7Nc3Bd"
    assert faithful(key, "a1Bc3DeFg45HiJ6kLm8Op9Qr") == "a1Bc3DeFg45HiJ6kLm8Op9Qr"   # random: keep the scramble
    new = faithful("sunshine_coffee_42", "xqzjvbnk_wqrtyp_17")
    assert new != "sunshine_coffee_42" and mask(new) == mask("sunshine_coffee_42")
    assert new == faithful("sunshine_coffee_42", "xqzjvbnk_wqrtyp_17")     # same value, same replacement


def test_value_extraction():
    assert value_of('password: "Squat2004!"') == "Squat2004!"
    assert value_of("postgres://app:hunter22@db:5432/x") == "hunter22"
    assert value_of("q8Zt2LmVx91KpR4w") == "q8Zt2LmVx91KpR4w"
    assert value_of("two words") is None
