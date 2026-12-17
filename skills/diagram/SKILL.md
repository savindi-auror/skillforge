---
name: diagram
description: >
  Draw a diagram using Excalidraw, save it as a .excalidraw.png file, and return a shareable excalidraw.com link when the export tool exists. Activates when the user asks to "draw a diagram", "make an Excalidraw", "sketch", "visualise", "diagram this", or similar.
---

# Diagram

Draws a single Excalidraw diagram, saves it as a `.excalidraw.png` file, and returns a shareable `excalidraw.com` link when the export tool exists.

> **This skill ALWAYS finishes with `export_to_excalidraw` and NEVER calls `create_view`.** That has one non-negotiable consequence: in exported JSON, **only text bound to a container renders.** Both the `label` shorthand on shapes AND standalone `text` elements (a `text` with no `containerId`) are silently dropped. So EVERY piece of text — shape captions, titles, legends, arrow annotations, zone headers — MUST be a bound `text` element (`containerId` on the text + a matching `boundElements` ref on its container). For free-floating text that isn't inside a real shape, bind it to an invisible container (a rectangle with `backgroundColor: "transparent"` + `strokeColor: "transparent"`). Never use `label`, and never rely on a bare `text` element. Skipping this produces a diagram with that text invisible — the single most common failure of this skill. See [step 3](#shapes-and-text) and the [pre-export checklist](#4-export-to-excalidrawcom).

## When to use

- "Draw a diagram of X"
- "Sketch out the architecture"
- "Visualise this flow"
- "Make an Excalidraw for this"
- "Diagram how X works"

Do **not** activate for: Figma design work (use Figma MCP), code generation, or written explanations where a diagram was not requested.

## Procedure

### 1. Call `read_me` once

Always call `mcp__claude_ai_Excalidraw__read_me` before drawing. It returns the element format reference, colour palette, and camera rules. Do **not** call it again in the same conversation — the result does not change.

### 2. Plan the diagram layout

Before emitting elements, decide:

- **Diagram type** — flow, architecture, sequence, concept map, scatter, etc.
- **Camera size** — must be 4:3. Choose from: S (400×300), M (600×450), L (800×600), XL (1200×900), XXL (1600×1200). Default to **L (800×600)**. Use XL/XXL only when the content genuinely requires it; minimum readable font at those sizes is 18–21px.
- **Element count** — prefer fewer, larger elements over many small ones. No element smaller than 120×60 for labeled shapes.

### 3. Build the element array

#### Drawing order (critical)

Array order = z-order. Emit: background zones → shape → its bound text element → arrows → next shape. Never batch all shapes then all text then all arrows.

#### Shapes and text

**Use the bound-text pattern below for EVERY piece of text. Never use the `label` property, and never emit a bare `text` element with no `containerId`** — both are silently dropped by `export_to_excalidraw`, the only renderer this skill uses. A caption = one `rectangle`/`ellipse`/`diamond` carrying `boundElements: [{ "type": "text", "id": "<id>t" }]` PLUS one matching `text` element carrying `containerId: "<shape-id>"`. The two ids must correspond.

**Floating text (titles, arrow annotations, legend rows, zone headers) must ALSO be bound — there is no such thing as a standalone label in export.** Wrap it in an invisible container: a rectangle with `backgroundColor: "transparent"` and `strokeColor: "transparent"`, sized around the text, carrying the `boundElements` ref, with the `text` bound to it (use `textAlign: "left"` / `"center"` / `"right"` to position). This renders the text with no visible box.

**Bound text pattern for export:**

```json
{ "type": "rectangle", "id": "b1", "x": 100, "y": 100, "width": 200, "height": 60,
  "roundness": { "type": 3 }, "backgroundColor": "#a5d8ff", "fillStyle": "solid",
  "strokeColor": "#2563eb", "strokeWidth": 2, "roughness": 1,
  "boundElements": [{ "type": "text", "id": "b1t" }] },
{ "type": "text", "id": "b1t", "x": 100, "y": 118, "width": 200, "height": 24,
  "text": "My label", "fontSize": 16, "fontFamily": 1,
  "strokeColor": "#1e1e1e", "textAlign": "center", "verticalAlign": "middle",
  "containerId": "b1", "backgroundColor": "transparent",
  "fillStyle": "solid", "strokeWidth": 2, "roughness": 1, "opacity": 100 }
```

#### Grouping zones (background containers)

When you use a large semi-transparent rectangle to group elements into a layer/zone, two things are mandatory:

1. **Label each zone with a solid header chip, not bare corner text.** A plain `text` element dropped at the corner of a translucent band reads as part of the background and is easily missed. Instead give the zone a small solid-filled rectangle (full opacity) at its top-left with a bound `text` title — it renders as an unambiguous heading. Place the chip in the strip above the zone's contents so it never overlaps them.
2. **If colour encodes meaning, add a colour-key panel.** Whenever the zones (or shapes) are colour-coded to convey a category, the reader cannot infer the scheme from colour alone — include a small legend that maps each colour swatch to its meaning. A colour grouping with no key is ambiguous. The legend title and each swatch's label are floating text, so they too must be **bound** (each label on its own transparent container) — a bare `text` legend will not render.

#### Font

Always set `fontFamily` explicitly on every text element. Never omit it.

- `1` (Virgil handwritten): default for concept, architecture and flow diagrams.
- `8` (Comic Shanns, monospace): use when the text is mostly code identifiers, such as table, column, CTE, file or function names, or multi-line step descriptions where columns of text should line up. Use one family for the whole diagram, do not mix.

#### Font size rules

- Titles / headings: minimum **24px**
- Body labels inside shapes: minimum **16px**
- Annotations / secondary notes: minimum **14px** (use sparingly)
- Never go below 14px — unreadable at display scale

#### Colours

Default to the Excalidraw read_me palette (pastel fills, dark-variant stroke colours). Use these fills consistently:

| Fill | Hex | Good for |
|------|-----|----------|
| Light Blue | `#a5d8ff` | Input, primary nodes |
| Light Green | `#b2f2bb` | Success, output |
| Light Purple | `#d0bfff` | Processing, middleware |
| Light Orange | `#ffd8a8` | Warning, external |
| Light Red | `#ffc9c9` | Error, critical |
| Light Yellow | `#fff3bf` | Notes, decisions |
| Light Teal | `#c3fae8` | Storage, data |

Use dark-variant stroke colours on light fills (e.g. `#2563eb` stroke on `#a5d8ff` fill) for contrast. Never use light greys (`#b0b0b0`, `#999`) as text colour on white — minimum text colour on white is `#757575`.

If the project has identifiable brand colours (found in tailwind config, CSS variables, or design tokens), use them instead of the default palette. Do not spend time searching for them — only use brand colours if they are already known from the conversation context.

#### Data-flow and pipeline diagrams (SQL, dbt, ETL)

Pattern proven on `docs/suggestions-dataflow.excalidraw.png` (one row per pipeline step, read top to bottom):

1. **Two columns.** Left: the inputs joined in at that step (source tables). Right: what the step produces (a CTE, model or output). One row per step, numbered in execution order (`1.`, `2.`, `3a.`, `3b.`).
2. **Column header chips.** A solid chip above each column (for example "Tables joined in at this step" and "What the step produces").
3. **Label every arrow.** Left to right arrows carry the join (`JOIN on suggestion id`). Top to bottom arrows carry what is handed on (`people in each group`). Use 14px text in a transparent container beside the arrow.
4. **Step box text = title line + plain-words lines.** First line: step number, name, and the file or CTE it lives in. Next lines: what it keeps, what it returns, in plain words. Name the key columns, do not list every column.
5. **Colour = ownership.** Teal: source table. Purple: shared step. Orange and blue: the two variants that differ (for example prod and experimental). Green: combined output. Yellow zone: a group of parallel inputs, with a solid header chip.
6. **Branches that merge.** When two variant steps feed one shared step, stack them in the right column and send a single arrow into the shared step from the lower one. Route the other with a curved arrow along the right edge.
7. **Finish with outputs.** One box per output file or table with its path, the env or filter that distinguishes it, and the row count. Take the counts from the data, never guess.
8. **Colour key at the bottom**, always, because colour carries meaning here.
9. **Subtitle under the title** (two short lines): how to read the diagram and how to run the thing.
10. **Size.** Export has no camera, so the 4:3 rule does not apply. Fit the content: a 12 step pipeline was about 1500 by 1700. Keep every box tall enough that the last text line stays inside it (about 20px per line plus 30px padding). Check the render, text that spills past a box edge is the usual defect.
11. **Keep it current.** If the diagram documents a file such as `suggestions.sql`, regenerate it in the same change as the file. Read the existing scene first and edit it in place rather than redrawing.

#### Arrows

```json
{ "type": "arrow", "id": "a1", "x": 300, "y": 150, "width": 150, "height": 0,
  "points": [[0, 0], [150, 0]], "endArrowhead": "arrow",
  "strokeColor": "#1e1e1e", "strokeWidth": 2, "roughness": 1 }
```

Use `startBinding` / `endBinding` with `fixedPoint` when anchoring arrows to specific sides of shapes.

### 4. Export to excalidraw.com

**Before calling the export tool, scan your element array against this checklist. Do not export until all pass:**

1. **No `label` keys anywhere.** Search the array for `"label"`. If you find any, every one is a bug — convert it to a bound `text` element before exporting.
2. **Every `text` element has a `containerId`, and every container has a matching `boundElements` ref.** There must be ZERO `text` elements without a `containerId` — bare/standalone text does not render. Count them: the number of `boundElements` text refs must equal the number of `text` elements, and each id must correspond. Floating text (title, legend, arrow labels) is bound to a transparent container, not left bare.
3. **No `cameraUpdate` pseudo-elements** — they are `create_view`-only and break the raw export. Because of this, the element array does NOT start with a `cameraUpdate` (unlike the `read_me` examples, which describe the `create_view` path this skill never uses).
4. **Every `text` element has the same explicit `fontFamily`** (1, or 8 for identifier-heavy diagrams).

Then call `mcp__claude_ai_Excalidraw__export_to_excalidraw` with the full Excalidraw JSON. Structure:

```json
{
  "type": "excalidraw",
  "version": 2,
  "elements": [ ...all elements... ]
}
```

### 5. Save the file as `.excalidraw.png`

Always save the diagram, even when `export_to_excalidraw` is unavailable. Write the same Excalidraw JSON from step 4 (`{"type": "excalidraw", "version": 2, "elements": [...]}`) to a file named `<name>.excalidraw.png`, as plain JSON text with that extension. Do not write a plain `.excalidraw` file and do not render a real PNG image: the user's VS Code opens the `.excalidraw.png` name as an editable Excalidraw diagram and also shows it as an image, and a real PNG with the scene embedded did not open there.

Where to save: next to the thing it documents (for example a project `docs/` folder) if the user names one, otherwise the session scratchpad. Say the full path in the reply.

If the project has a diagram generator or an earlier version of this diagram, update that file in place instead of creating a second copy.

### 6. Return the link

Return the saved file path, and the URL from `export_to_excalidraw` when that tool exists. If the tool does not exist, say so in one line. No other output is needed unless there is something worth flagging (e.g. content was simplified to fit camera bounds).

Do **not** call `create_view` — output is the shareable link only.

## Common mistakes to avoid

- **Text invisible in export (the #1 failure)** — `export_to_excalidraw` renders ONLY container-bound text; it silently drops both the `label` shorthand AND bare `text` elements that have no `containerId`. Every text element must have a `containerId` + a matching `boundElements` ref — shape captions on their shape, floating text (titles, legends, arrow labels) on a transparent container. Run the [step-4 checklist](#4-export-to-excalidrawcom) before exporting.
- **Non-4:3 camera** — only applies when a camera is used. Stick to the sizes listed above for general diagrams. Data-flow diagrams are exempt, see the pipeline section.
- **Text overflowing its box** — multi-line text in a box that is too short. Count lines, size the box from them, then look at the output image.
- **cameraUpdate in export JSON** — `cameraUpdate` is a `create_view`-only pseudo-element; omit from export.
- **Overlapping elements** — leave at least 20–30px gaps between shapes.
- **Font too small** — below 14px is unreadable. If content is too dense, simplify rather than shrink.
- **Light text on white** — use dark-variant colours for text, not the pastel fill colours directly.
- **Missing `fontFamily`** — every text element needs one; forgetting it silently falls back to Helvetica.
