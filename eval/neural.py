"""Published neural secret detectors on the four versions of CredData.

    python eval/neural.py cbx|opf path/to/model /private/windows.pkl results/creddata_neural [--n 6000] [--root path/to/CredData]

Needs transformers 5 (the scanner itself runs on 4.56+). A row counts as flagged when a predicted secret span overlaps the labeled value.
  cbx  CobuildX-AI/cbx-secrets-detector-17M, fine-tuned on 116 CredData repos (listed in its training_data_sources.csv)
  opf  openai/privacy-filter, `secret` class, whose model card reports CredData scores
"""
import argparse
import binascii
import csv
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.tools import bootstrap, prf  # noqa: E402
import llmdp_scan.dp  # noqa: E402,F401  (opts out of Windows background throttling on import)

TREES = ["published", "consistent", "faithful", "original"]


def cbx(path):
    sys.path.insert(0, path)
    from cbx_secrets import SecretDetector
    from transformers.models.modernbert import modeling_modernbert as mb   # import before their meta-device block
    init = mb.ModernBertRotaryEmbedding.__init__
    mb.ModernBertRotaryEmbedding.__init__ = lambda self, config, device=None: init(self, config)   # 5.27 dropped `device`
    det = SecretDetector(path)

    def tag(ids, mask):
        with torch.autocast("cuda", dtype=torch.float16):
            h = det.model.backbone(input_ids=ids, attention_mask=mask).last_hidden_state
        return det.model.head(h.float()).argmax(-1)

    def spans(text, offsets, tags):
        return [(s["start"], s["end"]) for s in det._spans(text, offsets, tags)]
    return det.tok, tag, spans, (det.tok.cls_token_id, det.tok.sep_token_id)


def opf(path):
    from transformers import AutoModelForTokenClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path)
    m = AutoModelForTokenClassification.from_pretrained(path, dtype=torch.bfloat16).cuda().eval()
    names = [m.config.id2label[i] for i in range(m.config.num_labels)]
    legal = torch.full((len(names), len(names)), -1e4, device="cuda")   # BIOES transitions, zero biases as released
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            open_a, open_b = a[0] in "BI" and a != "O", b[0] in "IE" and b != "O"
            if (open_a and open_b and a[2:] == b[2:]) or (not open_a and not open_b):
                legal[i, j] = 0
    start = torch.tensor([0.0 if n == "O" or n[0] in "BS" else -1e4 for n in names], device="cuda")

    def tag(ids, mask):
        lp = torch.log_softmax(m(input_ids=ids, attention_mask=mask).logits.float(), -1)
        score, back = start + lp[:, 0], []
        for t in range(1, lp.shape[1]):
            best, arg = (score[:, :, None] + legal[None]).max(1)
            live = mask[:, t].bool()[:, None]
            back.append(torch.where(live, arg, torch.arange(len(names), device="cuda")[None]))
            score = torch.where(live, best + lp[:, t], score)
        out = [score.argmax(-1)]
        for b in reversed(back):
            out.append(b.gather(1, out[-1][:, None])[:, 0])
        return torch.stack(out[::-1], 1)

    def spans(text, offsets, tags):
        return [(a, b) for (a, b), t in zip(offsets, tags) if names[t].endswith("-secret")]
    return tok, tag, spans, None


@torch.inference_mode()
def flag(model, rows, budget=12000):
    """budget: padded tokens per batch, so long windows do not overflow an 8 GB GPU"""
    tok, tag, spans, special = model
    texts = ["".join(r) for r in rows]
    enc = tok(texts, add_special_tokens=False, return_offsets_mapping=True)
    order = np.argsort([len(x) for x in enc["input_ids"]])
    out = np.zeros(len(rows), bool)
    lead = 1 if special else 0
    k = 0
    while k < len(order):
        size = 1
        while k + size < len(order) and size < 128 and (size + 1) * (len(enc["input_ids"][order[k + size]]) + 2) <= budget:
            size += 1
        idx = order[k:k + size]
        k += size
        ids = [([special[0]] if special else []) + enc["input_ids"][i] + ([special[1]] if special else []) for i in idx]
        width = max(map(len, ids))
        x = torch.tensor([r + [tok.pad_token_id or 0] * (width - len(r)) for r in ids], device="cuda")
        mask = torch.tensor([[1] * len(r) + [0] * (width - len(r)) for r in ids], device="cuda")
        tags = tag(x, mask).tolist()
        for i, t in zip(idx, tags):
            pre, value, _ = rows[i]
            a, b = len(pre), len(pre) + len(value)
            n = len(enc["input_ids"][i])
            out[i] = any(s < b and e > a for s, e in spans(texts[i], enc["offset_mapping"][i], t[lead:lead + n]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["cbx", "opf"])
    ap.add_argument("model")
    ap.add_argument("windows")
    ap.add_argument("out")
    ap.add_argument("--n", type=int)
    ap.add_argument("--root")
    a = ap.parse_args()
    torch.cuda.set_per_process_memory_fraction(0.8)   # reuse cached blocks; spilling to shared memory is 10x slower
    d = pd.read_pickle(a.windows)
    d = d[~d.repo.str.startswith("seen-")] if a.kind == "cbx" else d   # eval/issues.py marks the splits cbx was trained on
    if a.kind == "cbx" and a.root:   # leave out the repositories the model was trained on
        snap = json.load(open(os.path.join(a.root, "snapshot.json"), encoding="utf-8"))
        used = {r["commit"] for r in csv.DictReader(open(os.path.join(a.model, "training_data_sources.csv"), encoding="utf-8"))}
        train = {f"{binascii.crc32(binascii.unhexlify(k)):08x}" for k in snap if k[:40] in used}
        n0 = len(d)
        d = d[~d.repo.isin(train)]
        print(f"left out {len(train)} training repos ({n0 - len(d)} rows)")
    if a.n and a.n < len(d):
        d = d.sample(a.n, random_state=0)
    d = d.reset_index(drop=True)
    y, pw = d.true.to_numpy(bool), (d.true & (d.cat == "Password")).to_numpy(bool)
    model = {"cbx": cbx, "opf": opf}[a.kind](a.model)
    res, fl = [], {}
    for t in TREES:
        t0 = time.perf_counter()
        fl[t] = flag(model, d[t].tolist())
        p, r, f1 = prf(y, fl[t])
        res.append({"model": a.kind, "tree": t, "rows": len(d), "repos": d.repo.nunique(), "precision": p, "recall": r, "F1": f1,
                    "recall, passwords": fl[t][pw].mean(), "recall, other": fl[t][y & ~pw].mean(), "flagged non-secrets": fl[t][~y].mean()})
        print(f"{t}: F1 {f1:.3f} ({time.perf_counter() - t0:.0f}s)", flush=True)
    np.savez(f"{a.windows}.{a.kind}.npz", id=d.id.to_numpy(str), **fl)   # per-row results, for eval/mechanism.py
    for x in res:
        for name, mask in (("recall", y), ("recall, passwords", pw)):
            lo, hi = bootstrap(d, y, fl["published"], fl[x["tree"]], mask)
            x[f"{name}: change from published, 95%"] = f"{fl[x['tree']][mask].mean() - fl['published'][mask].mean():+.3f} [{lo:+.3f}, {hi:+.3f}]"
    os.makedirs(a.out, exist_ok=True)
    r = pd.DataFrame(res)
    r.to_csv(os.path.join(a.out, f"{a.kind}.csv"), index=False)
    print(r.round(3).to_string())


if __name__ == "__main__":
    main()
