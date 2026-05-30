---
description: End-to-end slide builder — ingest LaTeX/PDF/PPTX/image materials, author a Typst deck, show a live Chrome preview, loop on feedback, and export a PDF on confirm. Use when the user wants to "make slides", "turn X into a deck", or "build a presentation".
argument-hint: "path(s) to source materials (a dir or files); optional goal, e.g. '~/talk-src 10 min intro'"
allowed-tools: ["*"]
---

# typst-slide-builder: build

You are the authoring brain. The plugin ships a bundled CLI at
`${CLAUDE_PLUGIN_ROOT}/bin/tsb` and Typst theme/diagram assets. The working deck
and outputs live in the user's project under `slides/`. Follow this loop.

User input (materials path / goal): **$ARGUMENTS**

## 0. Preconditions
- Run `${CLAUDE_PLUGIN_ROOT}/bin/tsb doctor`. If `typst` is missing, stop and tell the
  user to `brew install typst`. If `openai`/key is missing, note that gpt-image-2 is
  unavailable but proceed (CeTZ/Fletcher diagrams are a full fallback).

## 1. Scaffold
- `${CLAUDE_PLUGIN_ROOT}/bin/tsb init` (idempotent). This creates `slides/{deck.typ,
  theme.typ,diagrams.typ,build,assets}` in the project.

## 2. Ingest the materials
- `${CLAUDE_PLUGIN_ROOT}/bin/tsb ingest --src <paths from $ARGUMENTS>`.
- Read `slides/build/manifest.json`. Then **Read the high-value artifacts directly**:
  rendered page PNGs in `slides/build/rendered/` (to see original layouts), extracted
  text in `slides/build/extracted/`, and any images in `slides/build/media/`.
- Reuse extracted media (logos/figures) by copying what you need into `slides/assets/`.

## 3. Plan the deck
- Propose a brief outline (sections + slide list) to the user before writing much.
- For each planned diagram decide: **structured** (flowchart/graph/boxes) → CeTZ/Fletcher
  via `diagrams.typ`; **pictorial/illustrative** → gpt-image-2 (`tsb image`). When unsure,
  prefer Typst-native (editable, crisp, no API).

## 4. Author `slides/deck.typ`
- Use the helpers in `theme.typ` (`#deck`, `title-slide`, `slide`, `two-col`, `section-slide`,
  `img-slide`, `quote-slide`, `callout`, `bullets`). Import diagram helpers only on slides
  that use them: `#import "diagrams.typ": hflow, vflow, relation, cycle`.
- Generate pictorial images with:
  `${CLAUDE_PLUGIN_ROOT}/bin/tsb image --prompt "..." --out slides/assets/<name>.png [--transparent]`
  then embed with `#image("assets/<name>.png")`.

## 5. Live preview
- Start the preview **in the background** (keep it running for the whole session):
  `${CLAUDE_PLUGIN_ROOT}/bin/tsb preview` (run_in_background). Chrome opens and auto-reloads
  on every save to `deck.typ`.

## 6. Feedback loop  ← the core requirement
- Show the user the deck is live, then **ask for feedback explicitly**.
- Apply edits to `slides/deck.typ` (preview reloads automatically). Repeat: keep looping
  back to the user for feedback until they confirm they're happy.

## 7. Confirm → PDF
- On approval: `${CLAUDE_PLUGIN_ROOT}/bin/tsb pdf` → `slides/build/deck.pdf` (opens it).
- Report the final path.

Delegate sub-steps to the focused skills when helpful: `convert`, `group`, `diagram`,
`preview`, `export`, `theme`.
