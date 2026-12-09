"""Gate repository audits by checkout revision, using the shared task state."""
import json
import os
from pathlib import Path
import runpy
import secrets
import shlex
import subprocess
import sys

from agent import cli, main as launch


NAMESPACE = "repository_audit"
TASK = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("AGENT_HUB_STATE_DIR", TASK / ".local/state"))


def git(directory, *args):
    return subprocess.check_output(
        ["git", "-C", str(directory), *args], text=True, encoding="utf-8"
    ).strip()


def checkout():
    root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel")).resolve()
    branch = git(root, "symbolic-ref", "HEAD")
    revision = git(root, "rev-parse", "--verify", "HEAD^{commit}")
    return root, branch, revision


def dirty(root):
    return bool(git(root, "status", "--porcelain", "--untracked-files=normal"))


def state_store(directory):
    result = subprocess.check_output(
        [cli(), "--json", "agents", "launch", "runtime", "state-store"],
        encoding="utf-8",
    )
    return runpy.run_path(json.loads(result)["path"])["TaskState"](directory)


def check_binding(state, root, branch):
    if (state["root"], state["branch"]) != (str(root), branch):
        raise RuntimeError("Audit checkout or branch changed. Inspect the task binding.")


def run(store, *, initialize_only=False):
    root, branch, revision = checkout()
    with store.extension(NAMESPACE) as state:
        if "baseline" not in state:
            state.update(root=str(root), branch=branch, baseline=revision)
            print(f"Baseline {revision} recorded. Audit skipped.", flush=True)
            return 0
        check_binding(state, root, branch)
        if initialize_only:
            raise RuntimeError("The baseline is already initialized.")
        if state.get("pending"):
            raise RuntimeError("Previous audit has no completion receipt. Inspect its existing session.")
        baseline = state["baseline"]
        if baseline == revision:
            print(f"HEAD unchanged at {revision}. Audit skipped.", flush=True)
            return 0
        if dirty(root):
            print("Checkout has local changes. Audit deferred without advancing the baseline.", flush=True)
            return 0
        ancestry = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", baseline, revision],
            check=False,
        )
        if ancestry.returncode == 1:
            print("HEAD no longer descends from the baseline. Audit deferred.", flush=True)
            return 0
        ancestry.check_returncode()
        token = secrets.token_hex(16)
        state["pending"] = {"token": token, "commit": revision}

    if checkout() != (root, branch, revision) or dirty(root):
        with store.extension(NAMESPACE) as state:
            if state.get("pending", {}).get("token") == token:
                state.pop("pending")
        print("Checkout changed before launch. Audit deferred.", flush=True)
        return 0

    os.chdir(root)
    print(f"Launching repository audit for {revision}.", flush=True)
    receipt = shlex.join([sys.executable, str(Path(__file__).resolve()), "complete", str(STATE), token])
    result = launch(prompt_context=(
        f"Previous audited Git commit: {baseline}. Audit base Git commit: {revision}. Audit branch: {branch}. "
        "After verified completion, run this local receipt command from the target repository, "
        "appending the exact final audited commit SHA as its last argument "
        f"(use the base SHA for a no-change audit): {receipt}"
    ))
    if result:
        return result
    with store.extension(NAMESPACE) as state:
        if state.get("pending"):
            raise RuntimeError("Agent returned without a verified audit receipt.")
    return 0


def complete(store, token, final_revision):
    root, branch, revision = checkout()
    with store.extension(NAMESPACE) as state:
        check_binding(state, root, branch)
        pending = state.get("pending", {})
        if not secrets.compare_digest(pending.get("token", ""), token):
            raise RuntimeError("The audit receipt does not match the pending execution.")
        if revision != final_revision or dirty(root):
            raise RuntimeError("The reported commit must match HEAD in a clean checkout.")
        subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", pending["commit"], revision],
            check=True,
        )
        state["baseline"] = revision
        state.pop("pending")
    print(f"Audit completion recorded for {revision}.", flush=True)
    return 0


if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            sys.exit(run(state_store(STATE)))
        if sys.argv[1:] == ["initialize"]:
            sys.exit(run(state_store(STATE), initialize_only=True))
        if len(sys.argv) == 5 and sys.argv[1] == "complete":
            sys.exit(complete(state_store(Path(sys.argv[2])), sys.argv[3], sys.argv[4]))
        sys.exit("Usage: audit.py [initialize | complete STATE_DIR TOKEN FINAL_COMMIT]")
    except (KeyError, OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
