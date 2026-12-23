"""Rebuild the paper's results.   python reproduce.py <step>

Private data (real credentials that are public on GitHub) goes to ~/creddata-private, or $CREDDATA_PRIVATE. Never commit it.
Finished work is reused, so any step can be rerun.

  setup     download CredData, build the four versions               CPU, needs git and network
  scanners  Gitleaks, Betterleaks, detect-secrets, CredSweeper       CPU, about 15 min per version
  neural    cbx-secrets-detector and OpenAI Privacy Filter           NVIDIA GPU, about 15 min, downloads 3 GB
  train     fine-tune on each version, test on each                  NVIDIA GPU, about 40 min
  issues    second benchmark: download, build, run the scanners        CPU, about 25 min
  mechanism which secrets the change comes from, on both benchmarks  1 min, after scanners, issues and neural
  scorers   token efficiency, entropy, LLM likelihood                NVIDIA GPU, about 15 min per version
  figure    redraw the main figure from results/                     seconds
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.path.expanduser(os.environ.get("CREDDATA_PRIVATE", "~/creddata-private")))
CD, WIN, ISSUES = os.path.join(P, "CredData"), os.path.join(P, "windows.pkl"), os.path.join(P, "issues", "windows.pkl")
TREES = {"published": os.path.join(CD, "data"), **{t: os.path.join(P, "trees", t) for t in ("consistent", "faithful", "original")}}
SPECS = [f"{k}={v}" for k, v in TREES.items()]
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONWARNINGS="ignore")


def run(script, *args):
    print(f"\n== {script} {' '.join(a for a in args if P not in a)}", flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, "eval", script), *args], cwd=HERE, env=ENV, check=True)


def need(path, step):
    if not os.path.exists(path):
        sys.exit(f"{path} is missing. Run first: python reproduce.py {step}")


def need_gpu():
    import torch
    if not torch.cuda.is_available():
        sys.exit("This step needs an NVIDIA GPU and a CUDA build of PyTorch (https://pytorch.org/get-started/locally/).")


def setup():
    if P.startswith(HERE + os.sep):
        sys.exit("Keep the private folder outside the repository.")
    os.makedirs(P, exist_ok=True)
    run("setup_creddata.py", P)
    trees = os.path.join(P, "trees")
    if not os.path.isdir(trees):   # built under another name first, so an interrupted run is never mistaken for a finished one
        run("creddata_trees.py", CD, trees + ".partial")
        os.rename(trees + ".partial", trees)
    if not os.path.exists(WIN):
        run("windows.py", CD, WIN, *SPECS)


def scanners():
    need(TREES["faithful"], "setup")
    if importlib.util.find_spec("jks") is None:   # pyjks does not build on Windows; CredSweeper needs it only for Java keystores
        shim = os.path.join(P, "shims", "jks")
        os.makedirs(shim, exist_ok=True)
        with open(os.path.join(shim, "__init__.py"), "w") as f:
            f.write("class util:\n    class KeystoreException(Exception):\n        pass\n\n\nclass KeyStore:\n    @staticmethod\n"
                    "    def loads(*a, **k):\n        raise util.KeystoreException('pyjks is not installed')\n")
        ENV["PYTHONPATH"] = os.pathsep.join(filter(None, [os.path.dirname(shim), ENV.get("PYTHONPATH")]))
    run("tools.py", CD, os.path.join(P, "reports"), *SPECS, "--table", "results/creddata_tools")
    run("strata.py", CD, os.path.join(P, "reports"), "results/creddata_tools", *SPECS)


def neural():
    need(WIN, "setup")
    need_gpu()
    from huggingface_hub import snapshot_download
    models = {"cbx": ("CobuildX-AI/cbx-secrets-detector-17M", "v0.2", None),
              "opf": ("openai/privacy-filter", "7ffa9a043d54d1be65afb281eddf0ffbe629385b", ["*.json", "model.safetensors"])}
    for kind, (name, revision, only) in models.items():
        path = snapshot_download(name, revision=revision, local_dir=os.path.join(P, "models", kind), allow_patterns=only,
                                 ignore_patterns=["onnx/*", "original/*"])
        run("neural.py", kind, path, WIN, "results/creddata_neural", *(["--root", CD] if kind == "cbx" else ["--n", "5000"]))
        if os.path.exists(ISSUES):
            run("neural.py", kind, path, ISSUES, "results/issues", *([] if kind == "cbx" else ["--n", "4000"]))


def train():
    need(WIN, "setup")
    need_gpu()
    run("train.py", WIN, "results/creddata_train", os.path.join(P, "preds"))


def issues():
    need(CD, "setup")
    root = os.path.join(P, "issues")
    os.makedirs(root, exist_ok=True)
    if not os.path.exists(os.path.join(root, "windows.pkl")):
        if not os.path.exists(os.path.join(root, "main_data.csv")):
            zipped = os.path.join(root, "data.zip")
            urllib.request.urlretrieve("https://zenodo.org/api/records/19622962/files/Secret-Leak-Detection-Issue-Report.zip/content", zipped)
            with zipfile.ZipFile(zipped) as z:
                for name in ("main_data.csv", "train.csv", "val.csv"):
                    with z.open(f"Secret-Leak-Detection-Issue-Report/Data/{name}") as src, open(os.path.join(root, name), "wb") as dst:
                        shutil.copyfileobj(src, dst)
            os.remove(zipped)
        run("issues.py", os.path.join(root, "main_data.csv"), CD, root, "--train", os.path.join(root, "train.csv"), os.path.join(root, "val.csv"))
        run("windows.py", root, os.path.join(root, "windows.pkl"), *issue_trees())
    run("tools.py", root, os.path.join(root, "reports"), *issue_trees(), "--table", "results/issues")


def issue_trees():
    return [f"{t}={os.path.join(P, 'issues', 'trees', t)}" for t in TREES]


def mechanism():
    root = os.path.join(P, "issues")
    need(os.path.join(P, "reports"), "scanners")
    need(os.path.join(root, "reports"), "issues")
    run("mechanism.py", "results/mechanism", f"CredData={CD},{P}", f"Issue reports={root},{root}")


def scorers():
    need(TREES["faithful"], "setup")
    need_gpu()
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    pub, specs = os.path.join("data", "creddata.csv"), []
    if not os.path.exists(os.path.join(HERE, pub)):
        run("creddata.py", CD, pub)
    jobs = [("published", "creddata", None), *((t, f"creddata_{t}", []) for t in ("consistent", "faithful", "original")),
            *((f"{t}, first", f"creddata_{t}_first", ["--first"]) for t in ("consistent", "faithful", "original"))]
    for name, out, extra in sorted(jobs, key=lambda j: j[0] != "original"):   # `original` first: it fixes the rows for the rest
        path = pub if extra is None else os.path.join(P, out + ".csv")
        if not os.path.exists(os.path.join(HERE, path)):
            run("creddata.py", CD, path, "--tree", TREES[name.split(",")[0]], "--ids-from", pub, *extra)
        run("compare.py", path, os.path.join(P, "scorers", out),
            *([] if name == "original" else ["--same-rows-as", os.path.join(P, "scorers", "creddata_original")]))
        specs.append((name, f"{name}={path}:{os.path.join(P, 'scorers', out)}"))
    order = [j[0] for j in jobs]
    specs = [s for _, s in sorted(specs, key=lambda x: order.index(x[0]))]
    run("variants.py", "results/creddata_scorers", *specs)
    for out, short in (("creddata", "published"), ("creddata_original_first", "real")):
        shutil.copy(os.path.join(P, "scorers", out, "compare.md"), os.path.join(HERE, "results", "creddata_scorers", f"compare_{short}.md"))


def figure():
    run("figure_detectors.py", "results")


if __name__ == "__main__":
    steps = {f.__name__: f for f in (setup, scanners, issues, neural, train, mechanism, scorers, figure)}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit(__doc__)
    steps[sys.argv[1]]()
