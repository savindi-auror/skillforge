# skillforge

My personal Claude Code skills, one folder per skill under `skills/`.

| Skill | What it does |
|---|---|
| diagram | Draw Excalidraw diagrams and export them |
| explainer-artifact | Build an illustrated HTML explainer page as a Claude artifact |
| focus-mode | ADHD-friendly reply style, on by default |
| notion-doc-edit | Edit shared Notion pages without breaking comments |
| write-like-a-human | Write prose that does not read as machine-generated |
| be-like-savindi | Savindi's personal voice and ML conventions, layered on write-like-a-human |
| write-pr-desc | Draft a PR description for the current branch and save it locally, never publishing it |

## Install

Symlink a skill into `~/.claude/skills/`:

```sh
ln -s "$PWD/skills/<name>" ~/.claude/skills/<name>
```

Or link all of them: `for s in skills/*; do ln -s "$PWD/$s" ~/.claude/skills/$(basename $s); done`

Skills under `~/.claude/skills/synced/` are managed by Claude and are not part of this repo.

