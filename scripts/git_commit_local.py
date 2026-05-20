#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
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


def ensure_repo(repo: Path) -> Path:
    try:
        return Path(run_git(repo, "rev-parse", "--show-toplevel").stdout.strip())
    except RuntimeError as exc:
        raise RuntimeError(f"Not a git repository: {exc}") from exc


def staged_diff_exists(repo: Path) -> bool:
    result = run_git(repo, "diff", "--cached", "--quiet", check=False)
    return result.returncode == 1


def write_temp_message(content: str) -> Path:
    normalized = content.replace("\r\n", "\n")
    handle, temp_path = tempfile.mkstemp(prefix="git-commit-message-", suffix=".txt", text=True)
    with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(normalized)
        if not normalized.endswith("\n"):
            stream.write("\n")
    return Path(temp_path)


def load_message(args: argparse.Namespace) -> Path:
    if args.message_file:
        message_path = Path(args.message_file).resolve()
        if not message_path.is_file():
            raise RuntimeError(f"Commit message file does not exist: {message_path}")
        return write_temp_message(message_path.read_text(encoding="utf-8-sig"))

    if not args.message:
        raise RuntimeError("Provide --message or --message-file.")

    return write_temp_message(args.message)


def reject_remote_operations(args: argparse.Namespace) -> None:
    if args.push or args.remote:
        raise RuntimeError(
            "Remote sync and push are disabled for this skill. Only local commits are allowed."
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Commit the current staged change from a message file to the local repository only."
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path to the target repository. Defaults to the current directory.",
    )
    parser.add_argument("--message", help="Inline commit message.")
    parser.add_argument("--message-file", help="Path to a UTF-8 commit message file.")
    parser.add_argument(
        "--push",
        action="store_true",
        help="Disabled. Remote push is not allowed by this skill.",
    )
    parser.add_argument(
        "--remote",
        help="Disabled. Remote selection is not allowed by this skill.",
    )
    args = parser.parse_args()

    message_path: Path | None = None

    try:
        repo_root = ensure_repo(Path(args.repo).resolve())
        reject_remote_operations(args)

        if not staged_diff_exists(repo_root):
            raise RuntimeError("The staged diff is empty. Nothing to commit.")

        message_path = load_message(args)
        commit_result = run_git(repo_root, "commit", "-F", str(message_path))
        if commit_result.stdout.strip():
            print(commit_result.stdout.strip())
        if commit_result.stderr.strip():
            print(commit_result.stderr.strip(), file=sys.stderr)
        return 0
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    finally:
        if message_path is not None:
            try:
                message_path.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    sys.exit(main())
