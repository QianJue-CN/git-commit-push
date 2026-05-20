---
name: git-commit-local
description: Analyze Git staged or stageable working-tree changes and turn them into structured Git commit messages. Use when Codex needs to read `git diff --cached`, stage intended changes when the staging area is empty, summarize single-module or multi-module changes, format multi-module commit messages as Markdown sections separated by `------`, and commit safely to the local repository only. Never sync or push to a remote.
---

# Git Commit Local Only

## Overview

Generate structured Git commit messages from staged changes, summarize
multi-module edits with Markdown sections, commit the current staged change
non-interactively, and stop after the local commit completes.

## Quick Start

1. Run `python scripts/collect_git_context.py` in the target repository.
2. If `STAGED_DIFF` is `(empty)`, inspect `STATUS`, `WORKTREE_DIFF`, and
   `UNTRACKED_FILES`. If the user asked to commit the current changes and they
   form one coherent commit, stage the intended paths and rerun context
   collection. Return `chore: 暂存区无变更` only when there is nothing to stage.
3. Read [references/commit-message-spec.md](references/commit-message-spec.md)
   and draft a commit message.
4. If multiple modules changed in the same staged area, summarize them as
   Markdown sections separated by `------`.
5. Use `python scripts/git_commit_local.py --message-file <path>` to create
   the local commit only.

## Workflow

### 1. Collect context

Prefer `python scripts/collect_git_context.py`. It captures:

- repository root
- current branch
- `git status --short`
- `git diff --cached`
- `git diff`
- untracked files from `git ls-files --others --exclude-standard`

If the helper script is unavailable, run the equivalent Git commands manually.
Do not invent missing git context.

### 2. Handle an empty staging area

If `STAGED_DIFF` is `(empty)`, do not stop immediately when `STATUS`,
`WORKTREE_DIFF`, or `UNTRACKED_FILES` show local changes.

- When the user asked to commit the current changes, review the working-tree
  changes and stage only the intended files.
- Inspect untracked file contents when they are relevant; do not infer their
  commit message from filenames alone.
- Prefer explicit `git add <path>...` when the relevant paths are clear.
- Use `git add -A` only when the status shows one coherent set of changes that
  should become one commit.
- After staging, rerun `python scripts/collect_git_context.py` and generate the
  commit message from the new `STAGED_DIFF`.
- Return `chore: 暂存区无变更` only when both the staging area and working tree
  contain no commit-worthy changes.

### 3. Decide summary groups

Use [references/commit-message-spec.md](references/commit-message-spec.md) as
the source of truth for grouping and output rules.

If the staged diff touches one module, write one section.
If the staged diff touches multiple modules but still belongs in one commit,
write one section per module and separate sections with `------`.

### 4. Generate commit messages

Return only the formatted commit message text when the user asks for message
generation.

- For multi-module staged changes, use `------` between Markdown sections.
- Use `<type> (<module-or-file-name>): <中文摘要>` as the section title.
- Prefer the top-level module or the file stem as the name inside parentheses.
- Add a short Chinese summary after the colon on the title line.
- Use bullet points under each section title.
- Write bullet content in Chinese.

### 5. Commit safely

Use `python scripts/git_commit_local.py --message-file <path>` for the
current staged change. This helper is local-only and must not be used for any
remote sync or push behavior.

Before committing:

- if `git diff --cached` is empty, stage intended working-tree changes first
  when the user asked to commit them
- verify `git diff --cached` is not empty after staging
- verify the staged content is intended for one commit
- if multiple modules are part of the same commit, summarize each module in its
  own Markdown section
- if changes should really become multiple commits, generate the grouped
  summaries first and then restage before running the helper
- refuse any request to auto-sync, auto-push, or update a remote

## Resources

- `scripts/collect_git_context.py`: Capture the staged diff context for prompt
  generation.
- `scripts/git_commit_local.py`: Commit the current staged change from a
  message file to the local repository only. Rejects push/sync attempts.
- `references/commit-message-spec.md`: Module grouping policy, output contract,
  and empty-diff behavior.
