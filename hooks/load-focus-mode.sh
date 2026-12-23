#!/bin/sh
# Inject focus-mode rules into the session context at start, /clear and compaction.
f="${CLAUDE_PLUGIN_ROOT}/skills/focus-mode/SKILL.md"
[ -f "$f" ] || exit 0
# Drop the YAML frontmatter, keep the body.
awk 'BEGIN{n=0} /^---$/ && n<2 {n++; next} n>=2' "$f" |
  jq -Rs '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: ("Focus mode is on by default. \"stop focus mode\" turns it off for the session.\n\n" + .)}}'
