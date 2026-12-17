---
name: write-pr-desc
description: >
  Draft a PR description for the current branch and save it locally under docs/prs/ (gitignored) without publishing to GitHub. Activates when the user asks to "write a PR", "draft the PR", "prep a PR", or similar for a branch. Also covers the related, separate task of cutting a release.
---

# Write PR

Drafts a pull-request description for the current branch and saves it to `docs/prs/<id>.md` so the user can review and edit before opening the PR on GitHub. Drafts are gitignored.

## When to use

- "Write me the PR for this branch"
- "Draft a PR"
- "Prep the PR description"
- "Write a PR description for `<branch>`"

Do **not** activate for: reviewing an existing PR (use `delivery-code-review`), opening the PR on GitHub (do that only when explicitly asked), or general implementation work.

## Hard rule: no git writes

This skill is **read-only with respect to git state**. Any git command that modifies the repository — `fetch`, `pull`, `checkout`, `rebase`, `merge`, `commit`, `tag`, `push`, `branch -d/-D`, `reset`, `restore`, `clean`, `stash`, `cherry-pick`, etc. — must **never** be run automatically. If the rebase status or origin freshness check shows the branch isn't where it needs to be, **stop and tell the user**; let them decide whether to fetch / rebase / push and run it themselves.

Read-only git commands are fine: `git status`, `git branch --show-current`, `git log`, `git diff`, `git show`, `git rev-parse`, `git config --get`, `git remote -v`, `git ls-files`, etc.

Writes to non-git files (e.g. saving the draft into `docs/prs/`, editing `CHANGELOG.md`, adding `docs/prs/` to `.gitignore`) are fine — those are the actual work product of the skill.

If a situation truly requires a git write, **ask the user explicitly first** (one specific command, one explicit confirmation — not a blanket "may I run git commands?").

## Procedure

### 1. Pre-flight: check rebase status against origin

This is a **read-only inspection**. Surface findings to the user; don't fix them.

**1a. Detect origin staleness.** `.git/FETCH_HEAD` is touched on every `git fetch`, so its mtime is the timestamp of the last fetch. If it is older than 1 hour (or absent), the local view of `origin` may be stale.

```bash
# Stale if FETCH_HEAD is missing OR older than 1 hour (3600s).
if [ ! -f .git/FETCH_HEAD ] || \
   [ "$(( $(date +%s) - $(stat -f %m .git/FETCH_HEAD 2>/dev/null || stat -c %Y .git/FETCH_HEAD) ))" -gt 3600 ]; then
  echo "stale"
else
  echo "fresh"
fi
```

(The `stat -f %m` form is BSD/macOS; `stat -c %Y` is GNU/Linux — the `||` covers both.)

If the result is `stale`, **tell the user**:

> Your local view of `origin` is older than an hour. The PR draft will be diffed against whatever `origin/main` points at now, which may not match GitHub's current `main`. If you'd like an up-to-date baseline, run `git fetch origin` before continuing, then re-run the skill.

Then proceed with whatever `origin/main` currently points to (don't auto-fetch).

**1b. Detect rebase drift.** Check whether anything is out of sync:

```bash
git log main..origin/main --oneline    # commits local main is missing from origin
git log origin/main..HEAD --oneline    # commits the PR branch has on top of origin/main
git log HEAD..origin/main --oneline    # commits on origin/main that the PR branch is missing
```

If `main..origin/main` is non-empty (local main behind origin) **or** `HEAD..origin/main` is non-empty (PR branch behind origin/main), surface this to the user:

> Your PR branch is behind `origin/main` by N commits. The draft will be generated against the current branch tip, but reviewers on GitHub will see a different baseline. If you want them to match, run:
>
> ```
> git checkout main && git fetch origin && git rebase origin/main
> git checkout <pr-branch> && git rebase main
> ```
>
> and then re-run the skill. Otherwise the draft proceeds as-is.

**Do not run rebase or any of those commands yourself.** The user decides whether they want the rebase right now and runs it; this skill resumes drafting either way.

### 2. Identify the branch and base

- `git branch --show-current` for the PR branch.
- Base is usually `main` (use `master` only if `main` doesn't exist).

### 3. Gather context

All read-only:

- `git log main..HEAD --stat`
- `git diff main...HEAD --stat`
- Read existing `CHANGELOG.md` `[Unreleased]` entries.
- Read `.github/pull_request_template.md` if present — that's the skeleton.

### 3b. Find every ticket the PR delivers

A branch often finishes more than one ticket (for example a ticket and the follow-up that was done in the same commits). Search for all of them instead of stopping at the one in the branch name. All read-only:

1. **Collect candidates** from the branch name and from every commit subject and body on the branch (`git log main..HEAD --format='%s%n%b'`). Match the pattern `[A-Za-z][A-Za-z0-9]*-[0-9]+` case-insensitively, upper-case the keys, drop duplicates, and keep first-seen order with the branch-name ticket first.
2. **Check each candidate against Linear** with the Linear MCP `get_issue` tool (pass `includeRelations` for the branch-name ticket). Drop anything that does not resolve to an issue, since strings like `UTF-8` or `SHA-256` match the pattern. If the Linear MCP is unavailable, say so and ask the user to confirm the list rather than guessing.
3. **Add siblings worth checking.** From the branch-name ticket's relations, treat a ticket under the same parent that blocks or is blocked by it as a candidate, but only if a commit message or the diff covers its scope.
4. **Decide `Closes` versus a plain reference** for each confirmed ticket. A ticket gets `Closes` when the branch delivers it, meaning the diff covers its description and acceptance criteria. A ticket that is only context (blocked-by, related-to, a follow-up, "see") stays a plain reference with no closing keyword. If you cannot tell, ask the user which tickets this PR closes.
5. **Report the result** to the user in one line when more than one ticket is found, for example "Found DSCI-787 (branch) and DSCI-788 (commits): closing both", so a wrong guess is easy to spot before they open the PR.

### 4. Draft the body

**Formatting rule (important):** Do **not** hard-wrap paragraphs or bullet text. Each paragraph is a single line; each bullet is a single line; let the renderer (GitHub, the user's editor) handle soft-wrapping. Use newlines only to separate distinct blocks (paragraph, heading, list item, code fence, table row, blank line between sections). Never insert a newline mid-sentence or mid-bullet.

Use `.github/pull_request_template.md` verbatim as the skeleton. Fill in:

- **Title:** `<TICKET-ID>: <human description>` using the branch-name ticket. When step 3b found more tickets to close, list them all, comma-separated, in front of the description (`DSCI-787, DSCI-788: <description>`); with more than three, use the branch-name ticket alone. The title is the value passed to `gh pr create --title` — **do not** repeat it as an H1 (`# ...`) inside the body file. GitHub renders the title above the body; an H1 duplicates it. The body should start at the first section heading from the PR template (e.g. `## Description`).
- **Problem / Solution:** Why the change is needed, and the approach. Two short paragraphs each — not essays.
- **Changelog & Results:** Concise per-area summary. One short bullet per area (4–8 areas typical), each ≤ 1 line and stating *what* changed, not *how*. The reviewer can read the diff for the how; don't restate file paths, function signatures, or rationale already covered in Problem/Solution. If a single sentence covers the whole PR, use a single sentence. Implementation detail belongs in commit messages, the diff itself, and code-review comments — not in the PR body.
- **Related materials, Screenshots, Type of Change, Testing, Checklist:** Fill from context. If there is nothing to test (docs/config PRs), say so explicitly rather than ticking the box.

**Issue/ticket link formatting (Related materials section):** Always render issue references as markdown links with the issue key as the link text, so the rendered preview reads as a pretty `DSCI-517` chip rather than a long raw URL. Use short labels (`Closes`, `Parent:`, `Spec:`) — not `Linear issue:` or descriptive paraphrases. Format:

```
- Closes [DSCI-517](https://linear.app/auror/issue/DSCI-517/create-backend-scaffold)
- Closes [DSCI-518](https://linear.app/auror/issue/DSCI-518/add-backend-health-checks)
- Parent: [DSCI-492](https://linear.app/auror/issue/DSCI-492)
```

Write one `Closes` line per ticket found in step 3b, each on its own line with the closing keyword in front of that ticket, so the automation picks every one up. Never combine several tickets after one keyword (`Closes DSCI-517, DSCI-518` only closes the first). Put the branch-name ticket first. At least one `Closes` line is always required, and it always starts with `Closes`, not `Issue:`. Tickets that step 3b classed as context only go on plain reference lines (`Related:`, `Follow-up:`) with no closing keyword. The Linear GitHub automation reads the closing keyword when the PR is linked and moves each issue to done on merge, so the tickets are picked up and closed without anyone touching Linear.

**`Parent:` is only included if the ticket actually has a parent in Linear** — check via the Linear MCP `get_issue` tool (look for `parentId`) or whatever surfaces the parent relationship. Don't invent or guess a parent.

**Never close the parent without asking.** A parent usually has other children still open, so the `Parent:` line is a plain reference with no closing keyword. Only when the PR genuinely finishes the parent too (for example, it is the last open child), ask the user whether to write `Closes` on the parent line as well, and follow their answer. Do not decide this yourself.

Apply the same `[KEY](url)` convention anywhere else in the body where a Linear (or other tracker) issue is referenced, without a closing keyword — never paste the bare URL.

**Length guideline:** A typical PR draft from this skill should fit on roughly one screen of GitHub's PR view. If your Changelog & Results section is longer than the Problem/Solution sections combined, it's too detailed — trim it.

If no PR template exists, fall back to a standard Summary / Test plan layout.

### 5. Update `CHANGELOG.md`

Add user-facing entries under `## [Unreleased]` in the appropriate Keep-a-Changelog category (`Added` / `Changed` / `Deprecated` / `Removed` / `Fixed` / `Security`).

- Entries must be **concise and user-facing** — functionality and bug fixes, not implementation detail.
  - ✅ "Added React/Lumos coding standards"
  - ❌ "Added 7 markdown files under `auror-delivery/standards/react/`"
- One bullet per meaningful change.
- `[Unreleased]` is a rolling buffer — never rename it here. See "Cutting a release" below.

If the PR is genuinely internal-only with no user-visible impact, the project's CLAUDE.md allows skipping the changelog with a `[no changelog]` justification in the PR body.

### 6. Save the draft

Filename: take the branch name, split on `-`, join the first two segments. Examples:

- `dsci-516-project-initialization-implementation-roadmap` → `dsci-516.md`
- `feat-1234-something-cool` → `feat-1234.md`

Save to `docs/prs/<name>.md`.

### 7. Ensure `docs/prs/` is gitignored

If `.gitignore` does not already ignore `docs/prs/`, add it:

```
# Local PR drafts (not committed)
docs/prs/
```

(This is a file edit, not a git write — fine to do without confirmation.)

### 8. Do not publish without asking

Never run `git push` or `gh pr create` on your own. `gh pr create` pushes the branch and creates the PR on GitHub, and both are writes. The draft exists so the user can review and edit it before either happens. Run one of these only after the user says yes to that exact command, and a yes covers that one command only.

### 9. Report the path, then offer the next step

Report the saved path, then check whether the branch is pushed (read-only):

```bash
git rev-parse --abbrev-ref --symbolic-full-name @{u} 2>/dev/null && git rev-list --count @{u}..HEAD
```

- **No upstream, or the count is above 0 (unpushed commits).** Ask the user to review the draft and the changes first, then ask whether to push. Name the command, for example: "Draft saved to `docs/prs/<name>.md`. This branch has unpushed commits. Review the draft and the diff, then tell me if I should run `git push -u origin <branch>`." Do not offer to open the PR until the push is done.
- **Count is 0 (everything pushed).** Offer to open the PR, naming the command and what it does, for example: "Draft saved to `docs/prs/<name>.md`. Want me to run `gh pr create --title \"<title>\" --body-file docs/prs/<name>.md`? This opens the PR on GitHub."

If the user declines, stop. They can also paste the draft into the GitHub UI.

## Cutting a release (separate from PR drafting)

`[Unreleased]` is a buffer that accumulates entries across many feature PRs. It graduates to a version on a deliberate, separate release PR — never as part of a feature PR.

If the user asks to "cut a release" or "bump the version", the skill does the **file-edit portion** only and leaves every git write for the user:

1. Decide the SemVer bump based on the accumulated `[Unreleased]` entries:
   - Breaking change → `MAJOR`
   - New functionality, backward-compatible → `MINOR`
   - Fix-only → `PATCH`
2. In `CHANGELOG.md`: rename `## [Unreleased]` → `## [X.Y.Z] - YYYY-MM-DD` and insert a fresh empty `## [Unreleased]` block above it (preserving the empty category headings).
3. Bump `version` in `pyproject.toml` to `X.Y.Z`.
4. **Tell the user what to do next** — do not run any of these commands yourself:

   ```
   git checkout -b release/X.Y.Z
   git add CHANGELOG.md pyproject.toml
   git commit -m "Cut release vX.Y.Z"
   git push -u origin release/X.Y.Z
   gh pr create --fill
   ```

5. After the release PR is merged, the user runs the tag + push themselves:

   ```
   git checkout main && git pull
   git tag vX.Y.Z
   git push origin vX.Y.Z
   ```

The skill never touches refs, never pushes, never tags. If the user asks the skill to "do the whole thing", request explicit confirmation per command before any single git write.

## Output

A single Markdown file at `docs/prs/<name>.md`, plus updates to `.gitignore` (once) and `CHANGELOG.md` (each PR). All other state changes — fetch, rebase, branch, commit, tag, push — are the user's job.
