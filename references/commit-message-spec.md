# Commit Message Spec

Use this reference when converting staged or intentionally staged Git changes
into commit messages.

## Required Input

Collect `gitContext` from the repository before generating messages.

Required:

- staged diff from `git diff --cached`
- status from `git status --short`

Optional:

- branch name
- working-tree diff from `git diff`
- untracked files from `git ls-files --others --exclude-standard`
- issue id
- related context from the user

If the staged diff is missing or empty, apply the empty-diff policy instead of
guessing from incomplete context.

## Grouping Strategy

Analyze the staged diff and decide whether it should be summarized as one module
section or as multiple module sections inside one commit message.

Apply these rules in order:

1. If only one module or file group changed, write one section.
2. If multiple modules changed in the same staged commit, write one section per
   module and separate sections with `------`.
3. If build, docs, refactor, or dependency changes are clearly unrelated and
   should become separate commits, do not merge them into one forced summary.
4. Choose the section type from the dominant change in that module, such as
   `feat`, `fix`, `refactor`, or `docs`.
5. Use the top-level directory name, module name, or file stem inside
   parentheses.

Grouping guidance:

- Prefer `netctrl` for files under a `netctrl` module or folder.
- Prefer `main` for a file such as `main.py` or `main.ts`.
- Merge closely related files into the same module section.
- Keep unrelated staged changes as separate commits when the user wants atomic
  history.

## Empty Diff Policy

If `git diff --cached` is empty but `git status --short`, `git diff`, or the
untracked file list show local changes, staging is allowed when the user asked
to commit the current changes.

When staging from an empty staging area:

1. Inspect the working-tree changes before staging.
2. Inspect relevant untracked file contents before staging them.
3. Prefer `git add <path>...` for the intended files.
4. Use `git add -A` only for one coherent commit-worthy set of local changes.
5. Rerun context collection after staging.
6. Generate the commit message from the refreshed `git diff --cached`.

If `git diff --cached` is empty and there are no commit-worthy working-tree
changes, output exactly:

```text
chore: 暂存区无变更
```

Do not add explanations before or after it.

## Output Rules

Return only the formatted commit message text.

- Use `------` between multiple module sections.
- Do not add summaries or conversational text.
- Use Markdown-compatible plain text.

## Section Format

For a single module, use:

```text
<type> (<module-or-file-name>): <中文摘要>
- 要点1
- 要点2
- 要点3
```

For multiple modules in one commit message, use:

```text
feat (netctrl): 修改了登录请求
- xxx
- yyy
- zzz
------
refactor (main): 重构业务代码
- xxx
```

Allowed types:

- `feat`
- `fix`
- `docs`
- `style`
- `refactor`
- `perf`
- `test`
- `build`
- `ci`
- `chore`
- `revert`

Formatting rules:

- keep `type` in English lowercase
- keep the module or file name concise
- add a short Chinese summary after the colon on the title line
- write bullet content in Chinese
- explain what changed, not filler text
- use 1 to 3 bullets per module when possible

## Execution Guardrails

Use generated messages directly only when the current staging area is intended
for one commit.

If the user asks to commit:

1. Generate the commit message first.
2. If nothing is staged but working-tree changes are intended for this commit,
   stage those changes and regenerate the message from the staged diff.
3. Commit the staged change non-interactively.
4. Stop after the local commit succeeds.

If the user asks to sync or push to a remote, refuse that part and keep the
skill limited to local commit work.

If multiple modules changed in one staged area, keep them in one commit message
with multiple sections. If the staged content should really become multiple
commits, restage first instead of forcing one grouped message.
