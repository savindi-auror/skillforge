---
name: explainer-artifact
description: 'Build a private Claude artifact (one HTML page) that explains how something is calculated or works (a metric, a dbt model, a pipeline, a rule set), for a reader with no context. Illustrated first, few words, verified numbers, edge cases as small diagrams, tabs or collapsibles for depth. Use when asked for an explainer, "an artifact outlining how X is calculated", or to make a data model or logic easy to understand.'
---

# Explainer artifact

Goal: a stranger understands the logic in about five minutes, trusts it, and can find the detail they need. Every choice below serves one of three things: fewer words, one idea at a time, true facts.

## Before you write anything

1. Read `mcp__claude-artifacts__guide` topics `pages`, `design` and `diagrams` (the server requires it).
2. Ask who reads it and what they must be able to do afterwards. One sentence. Everything on the page serves that sentence.
3. Verify the facts you will show (see Facts). Do this before drawing, so diagrams are not redrawn when a number changes.
4. Reuse `assets/explainer.css` (one reading column, light and dark, colour tokens) and `assets/svg_helpers.py` (box, arrow, curve, entity dot, figure, Sankey, legend). Build the page with a small Python script in the session scratchpad, then publish with `publish_files`.

## Page shape (in this order)

1. **Title and one-line subject.** No ticket ids, no internal jargon in the title.
2. **The idea**: 3 to 4 plain sentences. What it is for, then the one mechanism. A reader who stops here still has the point.
3. **Terms**: 5 to 7 plain definitions, each one line, using words from the page only. Put them before first use.
4. **The usual scenario**: one worked example drawn as a timeline, with the arithmetic shown. This is the most important figure.
5. **How it works**: the rule as a small flow diagram, then the rules as a short list.
6. **Edge cases**: one card each, same layout: title, diagram, one-line caption, one-line result. Number them so other sections can point to them ("edge case 4").
7. **Pipeline or implementation map**: boxes for the code steps, for readers who will change it.
8. **Limits**: what is not covered, what is unverified.
9. **Evidence** (real numbers, funnels, checks) last. It proves the page, it does not teach it.

Order rule: concept, example, exceptions, mechanics, proof. Never open with numbers or code.

## Why these choices (so you can adapt them)

- **Cognitive load**: working memory holds about four items. Cap any group at four or five (columns, terms, list items, tabs). Group the rest.
- **Dual coding**: a diagram plus a few words is remembered better than words alone. Draw first, then caption.
- **Do not duplicate**: a caption must add what the picture cannot show (the why), not repeat the labels. If the diagram says it, delete the sentence.
- **Pre-training**: learners cope with a new process when they already know its parts. So Terms come before the scenario.
- **Worked example before rules**: people grasp a concrete case with real ids and counts faster than an abstract rule. Rule second.
- **Segmenting and signalling**: one idea per section, headings that state the point, the same colour always meaning the same thing, numbered cases.
- **Consistency**: one card layout, one colour per concept (for example blue = own path, orange = inherited path, red = dropped, grey = neutral), a legend wherever colour carries meaning. Never colour as decoration.
- **Spatial contiguity**: labels sit on the thing they name. Put counts first in labels ("1,359 Dropped").
- **Prediction helps memory**: for the hardest case, ask the question in the heading ("What happens when every member leaves?") and give the answer in the card.
- **Expertise reversal**: newcomers need Terms and the scenario; experts skip to the pipeline and limits. Order and headings must let each group jump.

## Words

- Short sentences. Active voice. One term per concept, used the same way everywhere. Define it once, in Terms.
- No coined shorthand. If the code has a name (a CTE, a column), show it as code, and say what it means in plain words next to it. Never invent a label for a concept; use the standard term or describe it.
- No ticket ids, no author names, no "we decided" history. State the rule as it is.
- Budget: about 700 to 900 words of prose outside the diagrams for a page like this. If a section is longer, move detail to a diagram or a collapsible.
- No em dashes.

## Diagrams

- One idea per diagram. If it needs more than about 8 boxes, split it.
- Use real values from the data, labelled "illustrative" when invented. Show the arithmetic on the page, for example "1A + 2A - 2A = 1A".
- Time flows left to right, or top to bottom, never both. Mark times t0, t1.
- Timeline for the usual scenario, flow for rules, small before and after pairs for edge cases, a funnel for how data narrows, a Sankey for where things end up. Skip a chart that only restates a table.
- Log scale only when needed, and say so in the caption.
- Give every SVG `role="img"` and an `aria-label`. Check text does not overflow its box (render once with headless Chrome and look).

## Interactive, tabbed, collapsible (use sparingly)

Rule: **the main path is always visible. Interaction only hides depth, never the point.**

- **`<details class="more">`**: for traces, long examples, the SQL map, per-model detail. Default closed. Summary says what is inside.
- **Tabs** (CSS only, in `explainer.css`): when the reader needs one of several parallel views, for example one tab per model, per region or per scenario family. Max four tabs. Each tab has the same structure. Never put the only copy of a rule in a hidden tab.
- **Hover or click highlight**: only to link a caption to a part of a diagram. Optional.
- No scroll-jacking, no animation that must be watched, no required clicking to follow the story. If it works printed, it is fine.
- Check on a narrow screen: diagrams scale, tables scroll horizontally.

## Facts

- Every number on the page comes from a query or a file you ran in this session, with its date and environment ("QA, 16 Dec 2026"). Never quote a number from memory or an earlier version.
- Check the diagram against the real code or data once: pick one real example and trace it end to end. Check the rule list against the code line by line.
- Cross-check key counts two ways (the model versus an independent query). Put "how it was checked" in the Evidence section.
- Say what was not verified in Limits (other regions, performance, unchecked assumptions). Keep real uncertainty visible.
- When the code changes, rebuild the page. A stale explainer is worse than none.

## Publish and iterate

1. `publish_files` with the generated `index.html`. It starts private. Give the link.
2. Comment threads from the user: read with `read_comments`, change the source script, republish with the live `base_version`, reply with `reply_comment`, resolve only after the change is done.
3. After each republish, glance at the render once. Do not loop on cosmetics.
4. Offer a shorter pass if the page grows. Each round, delete words before adding any.

## Checklist before you hand it over

- [ ] A newcomer can state the point after "The idea" alone
- [ ] Terms come before first use, none invented
- [ ] Usual scenario shows real arithmetic
- [ ] Every edge case has the same layout and a number
- [ ] Colours mean one thing each and have a legend
- [ ] Every number is from a query run this session, with date and environment
- [ ] Limits says what is unverified
- [ ] No ticket ids, no em dashes, no coined words
- [ ] Nothing essential hides behind a tab or a collapsible
