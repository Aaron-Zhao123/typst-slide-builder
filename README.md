# typst-slide-builder

A Claude Code plugin that turns messy source materials — **LaTeX/Beamer projects, PDFs,
PowerPoint (.pptx), and images** — into polished, **editable Typst slide decks**, with a
**live-reloading Chrome preview** feedback loop and **PDF on confirm**. Diagrams are drawn
natively with **CeTZ/Fletcher** or generated with **OpenAI `gpt-image-2`**.

Claude Code is the authoring brain; the plugin ships the mechanical layer (a bundled
Python CLI + Typst theme/diagram assets) and a set of focused skills.

## Skills

| Skill | Invoke | Purpose |
|---|---|---|
| **build** | `/typst-slide-builder:build <materials>` | Full loop: ingest → author → live preview → feedback → PDF |
| **convert** | `/typst-slide-builder:convert <materials>` | Recreate existing slides/docs as an editable Typst deck |
| **group** | `/typst-slide-builder:group <materials...>` | Curate/merge selected slides + images from many sources |
| **diagram** | `/typst-slide-builder:diagram <desc>` | New diagram: CeTZ/Fletcher (structured) or gpt-image-2 (pictorial) |
| **preview** | `/typst-slide-builder:preview` | Live Chrome preview + feedback loop |
| **export** | `/typst-slide-builder:export` | Compile the final PDF |
| **theme** | `/typst-slide-builder:theme [name]` | Switch/customize theme (default · dark · academic) |
| **setup** | `/typst-slide-builder:setup` | Install deps + verify tooling |

## Requirements

- **typst** (required): `brew install typst`
- **Google Chrome** (for preview; falls back to default browser)
- **openai** Python package + `OPENAI_API_KEY` (only for `gpt-image-2`):
  `pip install -r requirements.txt`
- Optional renderers for ingest: **poppler** (`brew install poppler`) for PDF/PPTX page
  rendering + PDF text; **LibreOffice** (`brew install --cask libreoffice`) for PPTX→PDF.
  Everything degrades gracefully if these are absent.

## Install (local / dev)

```bash
# Quick test without installing:
claude --plugin-dir /path/to/typst-slide-builder

# Or register the bundled dev marketplace and install:
# (inside Claude Code)
/plugin marketplace add /path/to/typst-slide-builder
/plugin install typst-slide-builder@tsb-dev
```

Then: `/typst-slide-builder:setup` once, and `/typst-slide-builder:build <your materials>`.

## The bundled CLI

`bin/tsb` (also `python -m tsb_cli`) — used by the skills, runnable directly:

```bash
tsb doctor                              # check tools
tsb init                                # scaffold ./slides
tsb ingest --src ~/material …           # normalize materials -> slides/build/{manifest,rendered,extracted,media}
tsb image --prompt "…" --out slides/assets/x.png [--transparent]   # gpt-image-2
tsb preview                             # live Chrome preview (typst watch + SSE)
tsb pdf                                 # compile slides/build/deck.pdf
```

## How it works

- **Workspace**: your deck lives in `slides/deck.typ` in your project; `tsb init` copies
  `theme.typ` + `diagrams.typ` next to it so you can edit them and Typst imports resolve.
- **Preview**: `typst watch` renders one SVG per page into `slides/build/svg/`; a tiny
  stdlib HTTP server serves a deck viewer that auto-reloads via Server-Sent Events whenever
  the SVGs change. Edit → save → Chrome updates.
- **Diagrams**: structured ones stay native (crisp, editable); pictorial ones come from
  `gpt-image-2`. The theme is pure Typst (no external package) so the core path works
  offline; CeTZ/Fletcher download once from Typst Universe on first use.
- **Export**: `tsb pdf` compiles the authoritative PDF.

## Layout

```
.claude-plugin/{plugin.json,marketplace.json}
bin/tsb                       # CLI shim
tsb_cli/                      # Python CLI (stdlib; openai only for image-gen)
assets/{theme.typ,diagrams.typ,deck.template.typ,themes/}
skills/{build,convert,group,diagram,preview,export,theme,setup}/SKILL.md
```
