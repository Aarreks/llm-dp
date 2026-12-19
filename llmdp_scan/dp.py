"""LLM string cost: -log10 P(target | prompt), summed over tokenizations with a beam-bounded DP.

Ported from llm-password (src/password_router_demo.py, score_exact_target_dp) with three changes:
- the prompt's KV cache is computed once per call and reused for every DP state;
- logits are taken only at each state's last position (no full-vocab logits per position);
- when the target ends with a closing delimiter, tokens that overshoot past it ("\"," or "\";")
  count toward the final step, so P(string then delimiter) is marginalized correctly.
"""
from __future__ import annotations

import copy
import math
import sys
import time
from dataclasses import dataclass

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

LN10 = math.log(10)
DEFAULT_MODEL = "Qwen/Qwen2.5-1.5B"


def _no_power_throttling():
    """Windows EcoQoS slows a background process's CPU ~7x once it idles, and every GPU kernel launch
    with it (measured: 250 ms vs ~25 ms per forward). Opt this process out."""
    if sys.platform != "win32":
        return
    import ctypes
    import ctypes.wintypes as wt

    class State(ctypes.Structure):
        _fields_ = [("Version", wt.ULONG), ("ControlMask", wt.ULONG), ("StateMask", wt.ULONG)]

    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = wt.HANDLE
    k.SetProcessInformation.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD]
    s = State(1, 1, 0)  # version 1, EXECUTION_SPEED, throttling off
    k.SetProcessInformation(k.GetCurrentProcess(), 4, ctypes.byref(s), ctypes.sizeof(s))  # ProcessPowerThrottling


_no_power_throttling()


@dataclass
class Cost:
    log10: float          # -log10 P(target | prompt); inf if no path reached the end
    states: int           # DP states expanded
    pruned: int           # paths dropped by the beam or by the per-state top-k limit
    seconds: float


def _logsumexp(xs: list[float]) -> float:
    if not xs:
        return float("-inf")
    m = max(xs)
    return m if m == float("-inf") else m + math.log(sum(math.exp(x - m) for x in xs))


class Scorer:
    def __init__(self, model_id: str = DEFAULT_MODEL, beam: int = 32, top_k: int = 32, batch: int = 64):
        self.beam, self.top_k, self.batch = beam, top_k, batch
        cuda = torch.cuda.is_available()
        self.device = torch.device("cuda" if cuda else "cpu")
        self.tok = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id, dtype=torch.float16 if cuda else torch.float32
        ).to(self.device).eval()
        special = set(self.tok.all_special_ids)
        self.by_first: dict[str, list[tuple[int, str]]] = {}
        for tid in range(len(self.tok)):
            if tid in special:
                continue
            piece = self.tok.decode([tid], clean_up_tokenization_spaces=False)
            if piece and "�" not in piece:
                self.by_first.setdefault(piece[0], []).append((tid, piece))

    def encode(self, text: str) -> list[int]:
        return self.tok.encode(text, add_special_tokens=False)

    @torch.no_grad()
    def _prompt(self, prompt: str):
        ids = self.encode(prompt) or [self.tok.eos_token_id or 0]
        out = self.model(input_ids=torch.tensor([ids], device=self.device), use_cache=True)
        return out.past_key_values, len(ids), torch.log_softmax(out.logits[0, -1].float(), -1)

    @torch.no_grad()
    def _next_logprobs(self, cache, plen: int, seqs: list[tuple[int, ...]]) -> torch.Tensor:
        """Next-token log-probs after prompt + each seq (all seqs non-empty)."""
        lens = torch.tensor([len(s) for s in seqs], device=self.device)
        width = int(lens.max())
        pad = self.tok.pad_token_id or 0
        ids = torch.tensor([list(s) + [pad] * (width - len(s)) for s in seqs], device=self.device)
        mask = torch.cat([torch.ones(len(seqs), plen, dtype=torch.long, device=self.device),
                          (torch.arange(width, device=self.device)[None] < lens[:, None]).long()], 1)
        c = copy.deepcopy(cache)
        c.batch_repeat_interleave(len(seqs))
        h = self.model.model(input_ids=ids, attention_mask=mask, past_key_values=c, use_cache=True).last_hidden_state
        h = h[torch.arange(len(seqs), device=self.device), lens - 1]
        return torch.log_softmax(self.model.lm_head(h).float(), -1)

    def _valid(self, suffix: str, overshoot: bool):
        exact, over = [], []
        for tid, piece in self.by_first.get(suffix[0], ()):
            if suffix.startswith(piece):
                exact.append((tid, len(piece)))
            elif overshoot and piece.startswith(suffix):
                over.append(tid)
        return exact, over

    @torch.no_grad()
    def cost(self, prompt: str, target: str, closed: bool = False, cap: float | None = None) -> Cost:
        """DP cost of `target` right after `prompt`.

        closed: the last char of target is a closing delimiter, so tokens running past it also count.
        cap: per-char fallback cost (llm-password's capped variant, C=2.5); None disables it.
        """
        t0 = time.perf_counter()
        n = len(target)
        if n == 0:
            return Cost(0.0, 0, 0, 0.0)
        cache, plen, first = self._prompt(prompt)
        dp: dict[int, list[tuple[tuple[int, ...], float]]] = {0: [((), 0.0)]}
        best: dict[int, float] = {}            # log10 cost to reach index i
        done: list[float] = []                 # ln-probs of overshoot paths that end the target
        expanded = pruned = 0
        for i in range(n + 1):
            states = dp.pop(i, [])
            if cap is not None and i > 0 and best:
                c = min(b + cap * (i - j) for j, b in best.items())
                cur = -_logsumexp([lp for _, lp in states]) / LN10 if states else float("inf")
                if c + 1e-9 < cur:
                    states.append((tuple(self.encode(target[:i])), -c * LN10))
            if not states:
                continue
            if len(states) > self.beam:
                states.sort(key=lambda s: s[1], reverse=True)
                pruned += len(states) - self.beam
                states = states[: self.beam]
            best[i] = -_logsumexp([lp for _, lp in states]) / LN10
            if i == n:
                done.extend(lp for _, lp in states)
                break
            exact, over = self._valid(target[i:], closed)
            if not exact and not over:
                continue
            ex_ids = torch.tensor([t for t, _ in exact], dtype=torch.long, device=self.device)
            ov_ids = torch.tensor(over, dtype=torch.long, device=self.device)
            for b in range(0, len(states), self.batch):
                chunk = states[b: b + self.batch]
                if chunk[0][0]:
                    lps = self._next_logprobs(cache, plen, [s for s, _ in chunk])
                else:  # only the empty start state; it never shares a chunk with others
                    lps = first[None]
                expanded += len(chunk)
                if len(over):  # one GPU->CPU copy per chunk, not per state
                    for (_, lp), v in zip(chunk, torch.logsumexp(lps[:, ov_ids], 1).tolist()):
                        done.append(lp + v)
                if len(exact):
                    top_v, top_i = torch.topk(lps[:, ex_ids], min(self.top_k, len(exact)), dim=1)
                    pruned += max(0, len(exact) - self.top_k) * len(chunk)
                    for (toks, lp), vs, ks in zip(chunk, top_v.tolist(), top_i.tolist()):
                        for v, k in zip(vs, ks):
                            tid, step = exact[k]
                            dp.setdefault(i + step, []).append((toks + (tid,), lp + v))
        total = _logsumexp(done)
        log10 = float("inf") if total == float("-inf") else -total / LN10
        return Cost(log10, expanded, pruned, time.perf_counter() - t0)

    @torch.no_grad()
    def canonical(self, prompt: str, target: str) -> float:
        """-log10 P of target's single default tokenization after prompt (no DP)."""
        p, t = self.encode(prompt) or [self.tok.eos_token_id or 0], self.encode(target)
        ids = torch.tensor([p + t], device=self.device)
        lp = torch.log_softmax(self.model(input_ids=ids).logits[0, len(p) - 1: -1].float(), -1)
        return -float(lp[torch.arange(len(t), device=self.device), ids[0, len(p):]].sum()) / LN10

    @torch.no_grad()
    def canonical_many(self, items: list[tuple[str, str]], batch: int = 16) -> list[float]:
        """canonical() for many (prompt, target) pairs, batched; lm_head runs only on target positions."""
        seqs = [(self.encode(p) or [self.tok.eos_token_id or 0], self.encode(t)) for p, t in items]
        order = sorted(range(len(seqs)), key=lambda k: len(seqs[k][0]) + len(seqs[k][1]))
        out = [0.0] * len(seqs)
        pad = self.tok.pad_token_id or 0
        for b in range(0, len(order), batch):
            idx = order[b: b + batch]
            rows = [seqs[k][0] + seqs[k][1] for k in idx]
            width = max(map(len, rows))
            ids = torch.tensor([r + [pad] * (width - len(r)) for r in rows], device=self.device)
            mask = torch.tensor([[1] * len(r) + [0] * (width - len(r)) for r in rows], device=self.device)
            h = self.model.model(input_ids=ids, attention_mask=mask).last_hidden_state
            # position j predicts token j+1, so target tokens [len(p), len(p)+len(t)) come from [len(p)-1, ...)
            ri, pos = zip(*[(i, len(seqs[k][0]) - 1 + j) for i, k in enumerate(idx) for j in range(len(seqs[k][1]))])
            ri, pos = torch.tensor(ri, device=self.device), torch.tensor(pos, device=self.device)
            # log p(target) = logit[target] - logsumexp(logits), chunked: a full fp32 log_softmax over
            # the 152k vocab was 28% of GPU time and grew with batch size.
            tok_lp = torch.cat([self._target_logprobs(h[ri[j:j + 64], pos[j:j + 64]], ids[ri[j:j + 64], pos[j:j + 64] + 1])
                                for j in range(0, len(pos), 64)])
            sums = torch.zeros(len(idx), device=self.device).index_add_(0, ri, tok_lp).tolist()
            for i, k in enumerate(idx):
                out[k] = -sums[i] / LN10
        return out

    @torch.no_grad()
    def continuations(self, prompt: str, conts: list[list[int]]) -> tuple[list[float], float]:
        """ln P(each token sequence | prompt) with one prompt forward shared through the KV cache,
        plus the entropy (nats) of the next-token distribution right after the prompt."""
        cache, plen, first = self._prompt(prompt)
        entropy = -float((first.exp() * first).sum())
        out = [float(first[c[0]]) for c in conts]
        multi = [k for k, c in enumerate(conts) if len(c) > 1]
        if multi:
            feed = [conts[k][:-1] for k in multi]
            width = max(map(len, feed))
            pad = self.tok.pad_token_id or 0
            ids = torch.tensor([f + [pad] * (width - len(f)) for f in feed], device=self.device)
            mask = torch.cat([torch.ones(len(feed), plen, dtype=torch.long, device=self.device),
                              torch.tensor([[1] * len(f) + [0] * (width - len(f)) for f in feed], device=self.device)], 1)
            c = copy.deepcopy(cache)
            c.batch_repeat_interleave(len(feed))
            h = self.model.model(input_ids=ids, attention_mask=mask, past_key_values=c, use_cache=True).last_hidden_state
            ri, pos = zip(*[(i, j) for i, f in enumerate(feed) for j in range(len(f))])
            tgt = torch.tensor([conts[multi[i]][j + 1] for i, j in zip(ri, pos)], device=self.device)
            ri, pos = torch.tensor(ri, device=self.device), torch.tensor(pos, device=self.device)
            lp = torch.cat([self._target_logprobs(h[ri[j:j + 64], pos[j:j + 64]], tgt[j:j + 64])
                            for j in range(0, len(pos), 64)])
            sums = torch.zeros(len(feed), device=self.device).index_add_(0, ri, lp).tolist()
            for i, k in enumerate(multi):
                out[k] += sums[i]
        return out, entropy

    def _target_logprobs(self, h: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        logits = self.model.lm_head(h).float()
        return logits.gather(1, targets[:, None]).squeeze(1) - torch.logsumexp(logits, -1)

    @torch.no_grad()
    def yes_no(self, prompt: str) -> float:
        """log P(" Yes") - log P(" No") for the next token. Used by the prompted-classifier baseline."""
        _, _, lp = self._prompt(prompt)
        return float(lp[self.encode(" Yes")[0]] - lp[self.encode(" No")[0]])
