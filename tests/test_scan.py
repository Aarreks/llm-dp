"""Fast tests: no model download. The DP test uses a tiny random-weight GPT-2 if transformers can build one."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from llmdp_scan.extract import extract
from eval.scorers import is_human_shaped, word_like
from llmdp_scan.router import THRESHOLD, combine, max_cost_per_char
from llmdp_scan.features import entropy
from llmdp_scan.stage0 import stage0


def test_stage0():
    assert stage0("AKIA" + "ABCDEFGHIJKLMNOP") == ("flag", "aws_access_key")
    assert stage0("your_api_key_here") == ("skip", "placeholder")
    assert stage0("${API_KEY}") == ("skip", "placeholder")
    assert stage0("xxxxxxxxxxxx") == ("skip", "placeholder")
    assert stage0("q8Zt2LmVx91KpR4w") is None


def test_extract_quoted_and_env():
    src = 'import os\nAPI_KEY = "q8Zt2LmVx91KpR4w"\nPATH = "/usr/local/bin"\n'
    c, path = extract(src)
    assert (c.line, c.text, c.closing) == (2, "q8Zt2LmVx91KpR4w", '"')
    assert c.prefix.endswith('API_KEY = "') and path.text == "/usr/local/bin"
    (e,) = extract("DB_HOST=localhost\nDB_PASSWORD=hunter2hunter2\n")
    assert (e.text, e.closing) == ("hunter2hunter2", "\n")


def test_word_like():
    assert word_like("TestScrapeLoopRunReports") and word_like("user_account_order")
    assert not word_like("q8Zt2LmVx91KpR4wTy7N") and not word_like("84629175")


def test_max_cost_per_char():
    assert math.isclose(max_cost_per_char("8dc09762476e"), math.log10(16))
    assert math.isclose(max_cost_per_char("q8Zt2LmVx91K"), math.log10(62))
    assert math.isclose(max_cost_per_char("9b249fa1-b264"), math.log10(17))   # hex + one separator
    assert math.isclose(max_cost_per_char("plastics"), math.log10(26))
    assert math.isclose(max_cost_per_char("84629175"), 1.0)


def test_combine_needs_both():
    assert combine(40.0, "q8Zt2LmVx91KpR4wTy7Nc3Bd") >= THRESHOLD        # many guesses, random
    assert combine(23.0, "TestScrapeLoopRunReportsForAllTargetsInGroup") < THRESHOLD   # many guesses, wordy
    assert combine(2.0, "password") < THRESHOLD                          # few guesses


def test_entropy():
    assert entropy("aaaa") == 0
    assert math.isclose(entropy("abcd"), 2.0)


def test_dp_matches_canonical_upper_bound():
    """The DP marginal sums the canonical path plus others, so its cost is never above canonical."""
    torch = pytest.importorskip("torch")
    tf = pytest.importorskip("transformers")
    from llmdp_scan.dp import Scorer

    torch.manual_seed(0)
    s = Scorer.__new__(Scorer)
    s.beam, s.top_k, s.batch = 64, 64, 16
    s.device = torch.device("cpu")
    s.tok = tf.AutoTokenizer.from_pretrained("gpt2")
    s.model = tf.GPT2LMHeadModel(tf.GPT2Config(n_layer=2, n_head=2, n_embd=32)).eval()
    s.model.model = s.model.transformer  # Scorer expects .model and .lm_head (Qwen/Llama layout)
    s.by_first = {}
    for tid in range(len(s.tok)):
        piece = s.tok.decode([tid])
        if piece and "�" not in piece:
            s.by_first.setdefault(piece[0], []).append((tid, piece))
    prompt, target = 'key = "', 'ab12"'
    dp = s.cost(prompt, target).log10
    assert math.isfinite(dp)
    assert dp <= s.canonical(prompt, target) + 1e-3
    assert s.cost(prompt, target, closed=True).log10 <= dp + 1e-3  # overshoot only adds mass


def test_slot_score_and_human_shape():
    from llmdp_scan.slot import OTHER, SECRET, slot_score

    assert slot_score([-1.0] * len(SECRET) + [-9.0] * len(OTHER)) > 0   # secret placeholders likelier
    assert slot_score([-9.0] * len(SECRET) + [-1.0] * len(OTHER)) < 0
    assert is_human_shaped("Jksxj5763!") and not is_human_shaped("q8Zt2LmVx91KpR4w")
