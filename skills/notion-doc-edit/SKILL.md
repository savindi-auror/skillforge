---
name: notion-doc-edit
description: Safely edit an existing Notion page that is already shared with other people and may already carry comments, such as an approach review. Use whenever the user wants to update a Notion doc, address review feedback in a Notion page, edit a shared Notion page, apply changes from comments, or gives a notion.so URL alongside an edit request. Not for creating new Notion pages or docs from scratch.
---

# Notion doc edit

Edits a Notion page that other people are already reading, and may already be commenting on.
Two ideas hold it together: **the smallest edit that carries the change is the correct edit**,
and **nothing reaches Notion without being shown and approved first**.

## Rules that override everything else

**1. Never call a Notion write tool without explicit approval for that specific block.** Reads
are free, writes are not. Every block needs its own diff and its own answer. Collecting those
answers in one batched prompt is fine (see *Step 4*), a single blanket yes covering several blocks
is not, and approving one block is never approval for the next one. Never offer an "approve all"
option.

**2. Edit the smallest block that carries the change.** A bullet, a sentence, a paragraph. Never
a whole section, never the whole page. The only exception is a genuinely recurring edit, the same
phrase changing everywhere it appears, which uses `replace_all_matches: true` and is still
approved once, explicitly, stating the match count before writing.

**3. Comments are load-bearing content, not metadata to skip past.** Read them before editing
anything, and preserve their anchors. A comment that silently disappears is the failure mode this
skill exists to prevent.

**4. Never use em dashes.** Not in doc content, not in diffs, not in messages to the user. Reach
for a period, comma, colon, or semicolon instead.

**5. Write tight, and lose nothing doing it.** Cut words, never content. Prefer bullets and
table-like structures over paragraphs, and keep a bullet to four lines or fewer unless the
information genuinely cannot survive the cut. See *Shape of the edits* below.

## Step 0: always check the user is on accept edits mode

Before loading tools or fetching anything, confirm the session is in accept edits mode, and say so
in one line. This skill fetches repeatedly, writes a full page snapshot, and saves a new snapshot
version after every write, so on the default mode the user spends the session clearing prompts for
local reads and scratchpad writes, which is exactly the noise that trains someone to approve
without looking.

- If the mode is unclear, ask, and tell the user to press shift+tab until the prompt reads
  `accept edits on`.
- If they would rather stay on the default mode, that's their call: say the approvals will be
  noisier and carry on. Never switch the mode yourself.
- Accept edits mode does not auto-approve Notion writes, and it never stands in for rule 1. Every
  block still goes through the Step 4 gate with its own diff and its own answer.

## Step 1: load the tools, then read before touching anything

Notion MCP tools are deferred. Load what's needed with `tool_search` first:

```
select:mcp__claude_ai_Notion__notion-fetch,mcp__claude_ai_Notion__notion-get-comments,mcp__claude_ai_Notion__notion-update-page
```

Load `notion-create-comment` separately, only if a reply is actually agreed with the user.

Then, before proposing anything:

- **Fetch with `include_discussions: true`.** This shows exactly which blocks carry discussions,
  with `discussion://` URLs to pull them.
- **Pull comments with `include_all_blocks: true`.** The tool defaults to page-level discussions
  only. Left at the default, you can read a page, see no comments, and go on to destroy several
  that live on specific blocks. Use `include_resolved: false` for live feedback; only pull
  resolved threads when history genuinely matters, and never reopen a resolved topic without
  saying so.
- **Check `truncated`, `unknown_block_count`, and `unknown_block_ids` on the fetch.** If the page
  didn't come back whole, say so, and keep edits away from the part you can't see rather than
  proceeding as if the fetch were complete.
- **Read the markdown spec before composing any replacement text.** Fetch
  `notion://docs/enhanced-markdown-spec` once per conversation. A malformed block written from
  memory is a destructive edit wearing a plausible-looking diff.
- **On a page of any real size, the fetch will not come back inline.** It exceeds the token limit
  and is saved to a file instead, and every later re-fetch does the same, so expect this on every
  read of the session, not just the first. The file is JSON: the page body is the escaped `text`
  field, which the fetch's own error note does not mention. Parse it with a shell tool, e.g.
  `python3 -c "import json;print(json.load(open(F))['text'])"`, and write the result straight out
  as the Step 3 snapshot. Don't try to eyeball the raw file, and don't treat a spilled fetch as a
  truncated one, it is complete.
- **A `#blockid` fragment on the URL does not resolve.** Given `.../page-id#abc123`, `notion-fetch`
  ignores the fragment and returns the whole page, so a user pointing at "this block" hands you an
  id you cannot look up. Identify the block by its content instead, say that is what you did, and
  name the block back to the user so they can confirm you have the right one before you propose
  anything.

## Step 2: map comments to blocks before proposing anything

For every discussion: which block it's on, the exact substring it's anchored to, who raised it,
and what it's actually asking for, a doc change, a reply, or nothing at all. Present this as a
short list of what reviewers want, and let the user choose what to act on:

> "Three open comments: Alex asks for a number on the cold-start claim, Priya flags the fallback
> section as unclear, Jordan's is just a question, no change implied. Which of these should I
> turn into edits?"

Don't start editing off your own reading of a comment. Confirm the interpretation first.

## Step 3: snapshot the whole page before editing

Before proposing any edit, write the whole fetched page markdown (from Step 1's fetch) to the
session scratchpad as a single `.md` file, and tell the user the path. Do this every session that
edits the page, not just for multi-block changes. Notion's own version history is plan-dependent
and windowed; a local copy of the full page makes the prior state diffable, not just theoretically
restorable, and it's cheap enough to always take.

**Keep it until the user says the session is over.** Snapshots are deleted only when the user
explicitly ends the session, never merely because Step 8 verified a write. A verified batch is not
the end of the session: the user will often come back with more edits in the same conversation, and
deleting early leaves the next round with no pre-edit state to diff against. Verify, report, leave
the files in place, and wait to be told.

## Step 4: the approval gate

Don't print the diffs in the message body and don't ask for a typed "yes". Each block gets its own
tab in a single `AskUserQuestion` call, and its diff renders in that tab's panel, so the user can
shift through the blocks and answer each one where they are looking at it.

The message itself is just a short index: how many blocks, and one line each naming where the block
sits and whether it carries a comment. Everything else lives in the tabs.

One question per block, at most four per call, further blocks batched into follow-up calls:

- `header`: the block number, e.g. `Block 3`. This is the tab label, so keep it to that.
- `question`: what the block is and where it sits, so the tab stands alone.
- `multiSelect`: `false`. Previews only render on single-select questions.
- Two options only: **Approve and write** and **Skip this block**. The tool always adds "Other",
  which is where the user types an amendment, so never spell out an "edit it" option and never add
  an "approve all" one.
- `preview` on **both** options carries the same content: the fenced `diff`, then the anchored
  comment span and whether it survives. Put it on both so the panel stays visible whichever option
  is focused. Previews render as monospace markdown, so a fenced ```diff block renders correctly.
- **Mark the comment line with an emoji, every time a block carries one.** The user is shifting
  through tabs at speed, and a line of prose about anchors reads the same whether the thread is
  safe or about to be destroyed. The emoji is what makes the dangerous tab look different:
  - ✅ the anchor survives, nothing to decide
  - ⚠️ the anchor is touched but a fragment is kept, so the thread stays, and the tab says which
    fragment
  - 🚨 the thread WILL DETACH if this is approved. Put 🚨 in the `question` text and in the
    `description` of **Approve and write** as well, so the warning is visible before the tab is
    even opened, and state the alternatives in the preview.

A preview, for one block whose anchor is safe:

````
```diff
- We ruled out queue-based fan-out because of the cold start cost.
+ We ruled out queue-based fan-out because the cold start cost on the p99 path
+ exceeded the 200ms budget.
```

✅ Anchored span: "cold start cost", preserved verbatim, so the thread stays attached.
````

And one where the anchor had to be worked around:

````
```diff
- Grading is cheap, so retries are free.
+ Grading is cheap and stateless, so the work table's retries cost us nothing.
```

⚠️ Anchored span: "Grading is cheap, so retries are free". "Grading is cheap" is kept verbatim
at the head of the sentence, so the thread stays attached, on a shorter highlight.
````

What happens to each answer:

| Answer | Action |
| --- | --- |
| Approve and write | Written immediately, in Step 5 order, without waiting for the other blocks |
| Skip | Dropped, and named as skipped in the Step 8 close |
| Other (an amendment) | Revised and re-proposed in a **fresh round** of tabs, never written off a half-agreed version |

Rounds repeat until nothing is left amended. Say which round you are in when there is more than
one, e.g. "Round 2, one block revised".

- Whenever a block carries a comment, name the anchored span in its preview, prefix it with the
  ✅ / ⚠️ / 🚨 marker, and say whether it survives the edit.
- If a block needs no change, say so in the index and give it no tab, rather than manufacturing an
  edit to justify the step.

## Step 5: write

- Always `command: "update_content"` with `content_updates: [{old_str, new_str}]`.
- Never `command: "replace_content"` on a shared doc. It rewrites the whole page in one call and
  is close to unrecoverable if anything is wrong.
- Never `allow_deleting_content: true`. It silently drops child pages and databases that aren't
  referenced in the new content.
- Set `allow_async: false` for these small edits, so the result comes back synchronously and can
  be verified straight away instead of leaving a pollable background task.
- Leave `replace_all_matches` at `false` unless rule 2's recurring-edit exception applies. It
  failing on multiple matches is the safeguard working, not a bug to route around.
- Fetch immediately before writing, not from an earlier read in the conversation, someone else may
  have edited the page since. If `old_str` no longer matches, that's the safeguard catching a
  changed page: re-read, show the user what changed underneath, and re-propose. Never widen
  `old_str` or fall back to `replace_content` to force the match through.
- One `notion-update-page` call per approved block, so a failure can't half-apply a batch of
  changes.
- With several blocks approved in one round, write them one at a time and re-fetch before each.
  An earlier write can shift the text a later `old_str` depends on. A mismatch on one block stops
  that block only: finish the rest, then report per block what landed and what did not. Never
  silently drop one.
- **After each successful write, save a new local snapshot version**, re-fetch the page and write
  it to the scratchpad alongside the Step 3 original, with a suffix that says what just changed,
  e.g. `page-title--v2-cold-start-cost.md`, `page-title--v3-fallback-section.md`. This builds an
  ordered, readable trail through the session (`v1` original, `v2` after the first write, `v3`
  after the second, and so on) rather than one file silently overwritten, so any step of the
  session can be diffed against, not just the very start and the very end.

## Step 6: protecting comment anchors

A Notion discussion is attached to a block and to a text range inside it. The mechanics:

- Preserve the anchored substring verbatim inside `new_str` and the thread stays attached.
  Rewrite or delete it and the thread is orphaned, silently, with no error from the API.
- **Track a thread by its discussion id, not its block id.** Block ids are not stable: when anyone
  restructures a block, splits it, or moves the anchored text into a child bullet, the anchor
  follows the text into a new block id while the discussion id stays put. A block id recorded in
  the Step 2 map can therefore be stale by Step 8, and a `discussion://` URL built from it will
  miss. Re-read the anchor's current block from the latest fetch rather than trusting the mapped id.
- Prefer edits that add around the anchored span over edits that rewrite through it.
- **A surviving fragment keeps the thread. Hunt for one before accepting a detach.** The anchor is
  a range, not an exact string: if any part of it is still there after the edit, the discussion
  stays attached to what is left, on a shorter highlight. So treat a detach as the last resort,
  and try, in order:
  - keep the anchored span whole and rewrite the sentence around it
  - keep a clause or a few words of it, at the head or the tail, and rebuild the rest
  - keep a single word, or even the trailing period or the space before the next word, and write
    the new sentence around that survivor
  Say in the tab which fragment is being kept. A one-character anchor is an odd-looking highlight
  in the Notion UI, and that is still better than a thread nobody can find. When no fragment can
  survive, and only then, go to the next point.
- **When the anchored text genuinely cannot survive**, stop and put the trade to the user
  explicitly, with 🚨 in the tab: this will detach the comment, and it cannot be undone later.
  Re-adding the identical text afterwards does NOT re-link the thread, and Notion has no API to
  re-anchor a discussion, so the only repair is a new comment quoting the old one. Say that in the
  tab. Offer the alternatives of replying in-thread while leaving the anchored text alone, or
  editing the surrounding sentence instead. Never make this call silently.
- Never resolve, edit, or delete someone else's comment. Resolving a thread is a social act on a
  shared doc, and it's the user's to make.
- Replying in-thread is out of scope for this skill unless the user asks for it in the moment. It
  notifies other people, so it gets its own approval, and it's drafted in the user's voice, not
  as an obviously generated note.

## Step 7: blocks that must never enter `old_str`

Notion-flavoured Markdown round-trips poorly for callouts, column layouts, synced blocks, embeds,
child pages, and inline databases, and for anything Step 1 flagged in `unknown_block_ids`. Keep
these out of `old_str` entirely, edit a neighbouring text block instead. If the requested change
genuinely requires touching one of these, say so and hand it back to the user to do in the Notion
UI rather than attempting it through the API.

## Step 8: verify

- Re-fetch with `include_discussions: true` and re-run `notion-get-comments` with
  `include_all_blocks: true`.
- Compare the discussion count against the Step 2 map. Don't assume the edit was clean just
  because the write call succeeded.
- **A drop in the open count is not automatically a detach.** Someone resolving a thread removes it
  from the open list too. Before raising the alarm, pull that discussion by its id and read
  `resolved`: `true` means it was resolved, not orphaned. Only an anchor that has vanished from the
  page is a detach. Report either plainly, and never claim a detach you have not confirmed.
- Confirm the edited text reads as what was approved.
- Keep every snapshot. They are deleted only when the user says the session is over (see *Step 3*).
- Close with one line: which blocks changed, which were skipped, comment count before and after,
  anything still open. No summary of the whole conversation.

## Shape of the edits

Reviewers skim shared docs. Replacement text is written to be read in one pass.

- **Bullets and tables beat prose.** If new text is a list of things, a set of options, or a
  comparison, write it as a list or a table, not as a paragraph that hides the structure.
- **Four lines per bullet, hard default.** Longer means it is carrying more than one idea: split
  it, or nest the detail as a child bullet. Break the limit only when splitting would genuinely
  lose meaning, and say so when proposing the diff.
- **Front-load the claim.** Bold lead-in, then the detail. A reader who stops after the bold text
  should still have the point.
- **Cut words, not information.** Every fact, number, caveat, and qualifier in the old text
  survives into the new text unless the user asked for it to go. Tightening is about hedges,
  filler, and restatement, never about dropping content quietly.
- **Never pad to look thorough.** No restating the heading, no "as mentioned above", no summary
  sentence that repeats the bullets it follows.
- **Match the surrounding block.** A page written in short bullets does not get a new paragraph
  block, and a prose section does not get a lone bullet dropped into it.

## Voice of the edits

Edits post under the user's own Notion account, so they read as if the user wrote them. No
"updated by Claude" notes, no AI attribution left in the doc, no changelog block added, and no
@-mentions of people, a mention sends a notification the user didn't ask for. Don't reformat or
tidy sections that weren't part of the requested change.

## Pitfalls

- Page-level comments only, because `include_all_blocks` was left at its default.
- Reaching for `replace_content` the moment an `old_str` match fails.
- Treating approval of one block as approval for the rest.
- Editing straight from a reviewer's comment without confirming the interpretation first.
- Rewriting an anchored span and not noticing the thread detached.
- Accepting a detach without first trying to keep a fragment of the anchor to write around.
- Burying a detach warning in prose with no 🚨 on it, so it reads like every other tab.
- Trusting a `truncated` fetch as though it were the whole page.
- Starting the session without checking the mode, then burying the block approvals under a stream
  of prompts for reads and snapshot writes.
- Reading accept edits mode as blanket approval for the Notion writes.
- Proposing a dense paragraph where a three-bullet list would have said the same thing.
- Trimming a diff until it reads cleanly but no longer carries a caveat the old text had.
- Making the user type "yes" once per block instead of giving each block a tab.
- Dumping the diffs into the message body instead of the tab previews, or putting a preview on only
  one option so the panel blanks out when the other is focused.
- Offering an "approve all" option, or writing a block whose only approval was a neighbour's yes.
- Writing from an amended version without a fresh approval round.
- Deleting snapshots after a verified write instead of waiting to be told the session is over.
- Calling a drop in the open comment count a detach without checking `resolved` first.
- Treating a spilled-to-file fetch as truncated, or trying to read the raw JSON by eye.
- Trusting a URL fragment, or a block id from an earlier map, to still point at the right block.
