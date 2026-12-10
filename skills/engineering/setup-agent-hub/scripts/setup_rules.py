#!/usr/bin/env python3
"""Preview or initialize a project's engineering rule files."""

import argparse
from pathlib import Path
import sys


ASSETS = Path(__file__).resolve().parents[1] / "assets"
RULES = Path(".agents/rules")
RULE_FILES = (
    "README.md",
    "automation.md",
    "code-quality.md",
    "git-delivery.md",
    "performance.md",
    "privacy.md",
    "release.md",
    "ui.md",
    "verification.md",
    "worktree.md",
)


def templates():
    for name in RULE_FILES:
        yield RULES / name, (ASSETS / "rules" / name).read_bytes()
    yield RULES / "project" / "README.md", (ASSETS / "project-rules.md").read_bytes()
    yield Path("AGENTS.md"), (ASSETS / "agents.md").read_bytes()


def inspect(root, relative, content):
    for parent in reversed(relative.parents):
        directory = root / parent
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            return "conflict", f"parent {parent.as_posix()} is not a real directory"

    destination = root / relative
    if destination.is_symlink():
        return "conflict", "destination is a symlink"
    if not destination.exists():
        return "create", ""
    if destination.is_file() and destination.read_bytes() == content:
        return "same", ""
    return "conflict", "existing content needs manual review"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="existing project root directory")
    parser.add_argument("--apply", action="store_true", help="create missing files")
    args = parser.parse_args()
    root = args.project.resolve()
    if not root.is_dir():
        parser.error("project must be an existing directory")

    try:
        pending = []
        has_conflict = False
        for relative, content in templates():
            status, reason = inspect(root, relative, content)
            detail = f" ({reason})" if reason else ""
            print(f"{status}\t{relative.as_posix()}{detail}")
            if status == "create":
                pending.append((relative, content))
            if status == "conflict":
                has_conflict = True

        if has_conflict:
            print("Resolve conflicts before applying the template.", file=sys.stderr)
            return 1
        if args.apply:
            for relative, content in pending:
                destination = root / relative
                status, reason = inspect(root, relative, content)
                if status == "same":
                    continue
                if status == "conflict":
                    raise OSError(f"{relative.as_posix()} has changed: {reason}")
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as stream:
                    stream.write(content)
    except OSError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
