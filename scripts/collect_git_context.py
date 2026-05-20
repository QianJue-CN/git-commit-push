#!/usr/bin/env python3

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if check and result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "git command failed"
        raise RuntimeError(message)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Collect normalized git context for local commit generation."
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path to the target repository. Defaults to the current directory.",
    )
    args = parser.parse_args()

    repo = Path(args.repo).resolve()

    try:
        repo_root = Path(run_git(repo, "rev-parse", "--show-toplevel").stdout.strip())
        branch = run_git(repo_root, "branch", "--show-current").stdout.strip() or "(detached HEAD)"
        status = run_git(repo_root, "status", "--short").stdout.rstrip()
        staged_diff = run_git(repo_root, "diff", "--cached").stdout.rstrip()
        worktree_diff = run_git(repo_root, "diff").stdout.rstrip()
        untracked_files = run_git(
            repo_root, "ls-files", "--others", "--exclude-standard"
        ).stdout.rstrip()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"REPO_ROOT: {repo_root}")
    print(f"BRANCH: {branch}")
    print()
    print("STATUS:")
    print(status or "(clean)")
    print()
    print("STAGED_DIFF:")
    print(staged_diff or "(empty)")
    print()
    print("WORKTREE_DIFF:")
    print(worktree_diff or "(empty)")
    print()
    print("UNTRACKED_FILES:")
    print(untracked_files or "(empty)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
