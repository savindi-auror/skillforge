# skillforge

My personal Claude Code skills, one folder per skill under `skills/`.

| Skill | What it does |
|---|---|
| brag-book | Maintain a work log in Obsidian and generate review evidence, CV bullets, STAR stories |
| diagram | Draw Excalidraw diagrams and export them |
| explainer-artifact | Build an illustrated HTML explainer page as a Claude artifact |
| focus-mode | ADHD-friendly reply style, on by default |
| notion-doc-edit | Edit shared Notion pages without breaking comments |
| weekly-update | Draft the Friday progress post as a Slack draft |
| write-like-a-human | Write prose that does not read as machine-generated |
| write-pr-desc | Draft a PR description for the current branch and save it locally, never publishing it |

## Install

Symlink a skill into `~/.claude/skills/`:

```sh
ln -s "$PWD/skills/<name>" ~/.claude/skills/<name>
```

Or link all of them: `for s in skills/*; do ln -s "$PWD/$s" ~/.claude/skills/$(basename $s); done`

Skills under `~/.claude/skills/synced/` are managed by Claude and are not part of this repo.

`weekly-update/run.sh` has the vault path and Slack channel hard coded. Edit it before reuse.
