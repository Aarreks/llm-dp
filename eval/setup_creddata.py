"""Download CredData at the commit used in the paper. Works on Linux, macOS and Windows; safe to rerun.

    python eval/setup_creddata.py /private      # makes /private/CredData with data/ (published) and tmp/ (original files)

Replaces CredData's own downloader, which checks out 337 full repositories. This fetches only the labeled files and
the licenses, then runs CredData's own move and obfuscation steps unchanged. Repositories that are gone from GitHub
or hold file names this system cannot store are reported and left out (4 on Windows).
"""
import csv
import glob
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

URL, COMMIT = "https://github.com/Samsung/CredData", "9301fa6ea3efd7f2e6cab4ba679e6d580f3fd408"
SETTINGS = {"core.longpaths": "true", "core.protectNTFS": "false", "core.autocrlf": "false", "advice.detachedHead": "false"}
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT=str(len(SETTINGS)))
for _i, (_k, _v) in enumerate(SETTINGS.items()):
    ENV[f"GIT_CONFIG_KEY_{_i}"], ENV[f"GIT_CONFIG_VALUE_{_i}"] = _k, _v


def git(cwd, *args, **kw):
    return subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True, **kw).stdout


def fetch(root, repo_id, url, needed):
    """Check out only the labeled files (CredData names files by the hash of their path) and top-level licenses."""
    sha, d = repo_id[:40], os.path.join(root, "tmp", repo_id)
    done = os.path.join(d, ".git", "llmdp_done")
    if os.path.exists(done):
        return None
    try:
        os.makedirs(d, exist_ok=True)
        git(d, "init", "-q")
        if b"origin" not in git(d, "remote"):
            git(d, "remote", "add", "origin", url)
        git(d, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", sha)
        paths = git(d, "ls-tree", "-r", "-z", "--name-only", sha).decode("utf-8", "surrogateescape").split("\0")
        want = [p for p in paths if p and (hashlib.sha256(p.encode("utf-8", "surrogateescape")).hexdigest()[:8] in needed
                                           or ("/" not in p and ("licen" in p.lower() or "COPYING" in p)))]
        if os.name == "nt":
            want = [p for p in want if not any(c in p for c in '<>:"|?*')]
        escape = lambda p: "/" + "".join("\\" + c if c in "\\*?[]!# " else c for c in p)
        git(d, "sparse-checkout", "set", "--no-cone", "--stdin", input="\n".join(map(escape, want)).encode("utf-8", "surrogateescape"))
        git(d, "checkout", "-q", "-f", sha)
        open(done, "w").close()
    except subprocess.CalledProcessError as e:
        return f"{url}: {e.stderr.decode(errors='replace').strip().splitlines()[-1:]}"


def finish(root):
    """Run inside CredData: its own steps that copy the labeled files to data/ and scramble true credentials."""
    os.chdir(root)
    sys.path.insert(0, root)
    import download_data
    import obfuscate_creds
    copy = download_data.shutil.copy

    def copy_or_skip(src, dst):   # antivirus blocks a few files from security-tool repositories
        try:
            return copy(src, dst)
        except OSError as e:
            print(f"skipped unreadable file {src}: {e}")
    download_data.shutil.copy = copy_or_skip
    read = obfuscate_creds.read_meta
    obfuscate_creds.read_meta = lambda meta: [r for r in read(meta) if os.path.exists(r.FilePath)]
    download_data.logger.setLevel("ERROR")
    dropped = download_data.move_files(json.load(open("snapshot.json", encoding="utf-8")), "data")
    obfuscate_creds.obfuscate_creds("meta", "data")
    print(f"done: {len(os.listdir('data'))} repositories; left out: {dropped or 'none'}")


def main(private):
    root = os.path.abspath(os.path.join(private, "CredData"))
    if os.path.isdir(os.path.join(root, "data")):
        return print("CredData is already set up")
    if not os.path.isdir(os.path.join(root, ".git")):
        os.makedirs(root, exist_ok=True)
        git(root, "init", "-q")
        git(root, "fetch", "-q", "--depth", "1", URL, COMMIT)
        git(root, "checkout", "-q", COMMIT)
    git(root, "checkout", "-q", "-f", COMMIT, "--", "meta")   # undo label files that an interrupted run set aside
    snap = json.load(open(os.path.join(root, "snapshot.json"), encoding="utf-8"))
    ids = {r["FileID"] for m in glob.glob(os.path.join(root, "meta", "*.csv")) for r in csv.DictReader(open(m, encoding="utf-8"))}
    with ThreadPoolExecutor(8) as pool:
        for k, err in enumerate(pool.map(lambda x: fetch(root, *x, ids), snap.items()), 1):
            if err:
                print("could not fetch", err, flush=True)
            if k % 25 == 0:
                print(f"{k}/{len(snap)} repositories", flush=True)
    subprocess.run([sys.executable, os.path.abspath(__file__), "--finish", root], check=True)


if __name__ == "__main__":
    finish(sys.argv[2]) if sys.argv[1] == "--finish" else main(sys.argv[1])
