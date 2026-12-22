"""Does scrambling also mis-train detectors? Train the same classifier on each version, test it on each version.

    python eval/train.py /private/windows.pkl results/creddata_train [--model path-or-name] [--folds 5] [--seed 0] [--cap 9000]

Fine-tunes an encoder to classify a marked value in its code context (secret or not). Folds are split by
repository; every run in a fold sees the same rows, only the text of the true credentials differs. Threshold 0.5.
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.tools import prf  # noqa: E402
import llmdp_scan.dp  # noqa: E402,F401  (opts out of Windows background throttling on import)

TREES = ["published", "consistent", "faithful", "original"]
CTX = 160   # context tokens kept on each side; the value gets up to 96


def encode(tok, rows):
    """[CLS] before [SEP] value [SEP] after [SEP]"""
    cls, sep = tok.cls_token_id, tok.sep_token_id
    enc = lambda k: tok([r[k] for r in rows], add_special_tokens=False)["input_ids"]
    return [[cls] + p[-CTX:] + [sep] + v[:96] + [sep] + a[:CTX // 2] + [sep] for p, v, a in zip(enc(0), enc(1), enc(2))]


def batches(ids, size, rng=None):
    order = np.argsort([len(x) for x in ids], kind="stable")
    chunks = [order[k:k + size] for k in range(0, len(order), size)]
    if rng is not None:
        rng.shuffle(chunks)
    return chunks


def collate(ids, idx, pad):
    width = max(len(ids[i]) for i in idx)
    x = torch.full((len(idx), width), pad, device="cuda")
    m = torch.zeros((len(idx), width), dtype=torch.long, device="cuda")
    for r, i in enumerate(idx):
        x[r, :len(ids[i])] = torch.tensor(ids[i], device="cuda")
        m[r, :len(ids[i])] = 1
    return x, m


def fit(name, pad, ids, y, seed, epochs, lr, size=32):
    from transformers import AutoModelForSequenceClassification
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2).cuda().train()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    total = epochs * -(-len(ids) // size)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min((s + 1) / (0.1 * total), max(0.0, (total - s) / (0.9 * total))))
    scaler = torch.amp.GradScaler("cuda")
    yt = torch.tensor(y.astype(int), device="cuda")
    for _ in range(epochs):
        for idx in batches(ids, size, rng):
            x, m = collate(ids, idx, pad)
            with torch.autocast("cuda", dtype=torch.float16):
                loss = torch.nn.functional.cross_entropy(model(input_ids=x, attention_mask=m).logits.float(), yt[idx])
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            opt.zero_grad(set_to_none=True)
            sched.step()
    return model.eval()


@torch.inference_mode()
def predict(model, pad, ids):
    out = np.zeros(len(ids))
    for idx in batches(ids, 128):
        x, m = collate(ids, idx, pad)
        with torch.autocast("cuda", dtype=torch.float16):
            out[idx] = model(input_ids=x, attention_mask=m).logits.float().softmax(-1)[:, 1].cpu().numpy()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("windows")
    ap.add_argument("out")
    ap.add_argument("--model", default="jhu-clsp/ettin-encoder-17m")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--only-folds", type=int, help="run just the first N folds")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cap", type=int, default=9000, help="training rows per run")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=1e-4)
    a = ap.parse_args()
    torch.cuda.set_per_process_memory_fraction(0.8)   # reuse cached blocks; spilling to shared memory is 10x slower
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.model)
    d = pd.read_pickle(a.windows).reset_index(drop=True)
    y, pw = d.true.to_numpy(bool), (d.true & (d.cat == "Password")).to_numpy(bool)
    ids = {t: encode(tok, d[t].tolist()) for t in TREES}
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, a.model.split("/")[-1] + ".csv")
    res = pd.read_csv(path).to_dict("records") if os.path.exists(path) else []
    done = {(r["fold"], r["seed"], r["trained on"]) for r in res}
    shuffled = d.repo.map({r: i for i, r in enumerate(np.random.default_rng(0).permutation(d.repo.unique()))})
    for fold, (tr, te) in enumerate(GroupKFold(a.folds).split(d, y, shuffled)):
        if a.only_folds is not None and fold >= a.only_folds:
            break
        tr = np.random.default_rng(fold).permutation(tr)[:a.cap]
        for src in TREES:
            if (fold, a.seed, src) in done:
                continue
            t0 = time.perf_counter()
            model = fit(a.model, tok.pad_token_id, [ids[src][i] for i in tr], y[tr], a.seed, a.epochs, a.lr)
            for dst in TREES:
                s = predict(model, tok.pad_token_id, [ids[dst][i] for i in te])
                f = s >= 0.5
                p, r, f1 = prf(y[te], f)
                res.append({"model": a.model, "fold": fold, "seed": a.seed, "trained on": src, "tested on": dst, "precision": p,
                            "recall": r, "F1": f1, "ROC-AUC": roc_auc_score(y[te], s), "recall, passwords": f[pw[te]].mean(),
                            "flagged non-secrets": f[~y[te]].mean()})
            pd.DataFrame(res).to_csv(path, index=False)
            print(f"fold {fold} trained on {src}: " + ", ".join(f"{r['tested on']} {r['F1']:.3f}" for r in res[-4:]) +
                  f" ({time.perf_counter() - t0:.0f}s)", flush=True)
            del model
            torch.cuda.empty_cache()
    r = pd.DataFrame(res)
    for col in ("F1", "recall, passwords", "ROC-AUC", "precision"):
        print(f"\n{col}\n" + r.pivot_table(index="trained on", columns="tested on", values=col).loc[TREES, TREES].round(3).to_string())


if __name__ == "__main__":
    main()
