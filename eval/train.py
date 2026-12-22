"""Does scrambling also mis-train detectors? Train the same classifier on each version, test it on each version.

    python eval/train.py /private/windows.pkl results/creddata_train /private/preds [--model name] [--seeds 3]

Fine-tunes an encoder to classify a marked value in its code context (secret or not). Folds are split by
repository, with at most --per-repo rows from each. The four models of a fold see the same rows; only the text
of the true credentials differs.
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd
import torch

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


def report(d, y, rep, preds, out, name, seeds):
    """Out-of-fold predictions, averaged over seeds; intervals resample whole repositories."""
    pw = y & (d.cat == "Password").to_numpy()
    groups = [g.to_numpy() for _, g in pd.Series(np.arange(len(d))).groupby(d.repo.to_numpy())]
    rng = np.random.default_rng(0)
    draws = [np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))]) for _ in range(500)]
    def metrics(score, dst, idx=slice(None)):
        yy, ff = y[idx], score[idx] >= 0.5
        strict = score[idx] > np.quantile(score[idx][~yy], 0.95)   # same false-alarm rate for every model
        rate = lambda m: ff[m[idx]].mean() if m[idx].any() else np.nan
        return {"F1": prf(yy, ff)[2], "precision": prf(yy, ff)[0], "recall": rate(y), "recall, passwords": rate(pw),
                "recall, value repeated nearby": rate(y & rep[dst]), "recall, value not repeated": rate(y & ~rep[dst]),
                "flagged non-secrets": rate(~y), "recall at 5% false alarms": strict[y[idx]].mean(),
                "recall, passwords, at 5% false alarms": strict[pw[idx]].mean()}
    rows = []
    for src in TREES:
        for dst in TREES:
            fs = [preds[(s, src, dst)] for s in range(seeds)]
            point = pd.DataFrame([metrics(f, dst) for f in fs])
            boot = pd.DataFrame([metrics(fs[k % seeds], dst, idx) for k, idx in enumerate(draws)]).quantile([0.025, 0.975])
            rows.append({"trained on": src, "tested on": dst, **{c: point[c].mean() for c in point},
                         **{f"{c}, seed range": point[c].max() - point[c].min() for c in ("F1", "recall, passwords")},
                         **{f"{c}, 95%": f"{boot[c].iloc[0]:.3f} to {boot[c].iloc[1]:.3f}" for c in point}})
    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(out, f"{name}.csv"), index=False)
    md = [f"# {name}: fine-tuned on each version, tested on each version\n\n{len(d)} rows ({y.mean():.1%} true), "
          f"{d.repo.nunique()} repositories with at most {d.groupby('repo').size().max()} rows each; repository-disjoint folds, "
          f"mean of {seeds} seeds, threshold 0.5. Intervals resample repositories."]
    for c in ("F1", "recall, passwords", "recall at 5% false alarms", "recall, passwords, at 5% false alarms",
              "recall, value repeated nearby", "recall, value not repeated", "precision", "flagged non-secrets"):
        cell = {(x["trained on"], x["tested on"]): f"{x[c]:.3f} ({x[c + ', 95%']})" for x in rows}
        t = pd.DataFrame([[cell[(a, b)] for b in TREES] for a in TREES], index=TREES, columns=[f"on {b}" for b in TREES])
        md.append(f"## {c}\n\n" + t.rename_axis("trained on").to_markdown())
    open(os.path.join(out, f"{name}.md"), "w", encoding="utf-8").write("\n\n".join(md) + "\n")
    print("\n\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("windows")
    ap.add_argument("out")
    ap.add_argument("private", help="folder for per-row predictions (makes runs resumable)")
    ap.add_argument("--model", default="jhu-clsp/ettin-encoder-17m")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--per-repo", type=int, default=100, help="rows kept per repository; one repository holds 24%% of CredData")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=1e-4)
    a = ap.parse_args()
    torch.cuda.set_per_process_memory_fraction(0.8)   # reuse cached blocks; spilling to shared memory is 10x slower
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.model)
    name = a.model.split("/")[-1]
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.private, exist_ok=True)
    d = pd.read_pickle(a.windows).sample(frac=1, random_state=0)
    d = d.groupby("repo", sort=False).head(a.per_repo).reset_index(drop=True)
    y = d.true.to_numpy(bool)
    ids = {t: encode(tok, d[t].tolist()) for t in TREES}
    rep = {t: np.array([v in p or v in q for p, v, q in d[t]]) for t in TREES}   # another copy inside the window?
    print(f"{len(d)} rows, {d.repo.nunique()} repos; value repeated in its window: " + ", ".join(
        f"{t} true {rep[t][y].mean():.2f}" for t in TREES) + f", non-secrets {rep['original'][~y].mean():.2f}", flush=True)
    preds = {}
    for seed in range(a.seeds):   # each seed also reshuffles which repositories share a fold
        order = np.random.default_rng(seed).permutation(d.repo.unique())
        fold = d.repo.map({r: i % a.folds for i, r in enumerate(order)}).to_numpy()
        for src in TREES:
            f = os.path.join(a.private, f"{name}_{seed}_{src}.npz")
            if not os.path.exists(f):
                t0 = time.perf_counter()
                out = {t: np.zeros(len(d)) for t in TREES}
                for k in range(a.folds):
                    tr, te = np.where(fold != k)[0], np.where(fold == k)[0]
                    model = fit(a.model, tok.pad_token_id, [ids[src][i] for i in tr], y[tr], seed, a.epochs, a.lr)
                    for dst in TREES:
                        out[dst][te] = predict(model, tok.pad_token_id, [ids[dst][i] for i in te])
                    del model
                    torch.cuda.empty_cache()
                np.savez(f, **out)
                print(f"seed {seed} trained on {src}: " + ", ".join(f"{t} {prf(y, out[t] >= 0.5)[2]:.3f}" for t in TREES) +
                      f" ({time.perf_counter() - t0:.0f}s)", flush=True)
            z = np.load(f)
            for dst in TREES:
                preds[(seed, src, dst)] = z[dst]
    report(d, y, rep, preds, a.out, name, a.seeds)


if __name__ == "__main__":
    main()
