---
description: Create a new diagram and insert it into the current deck — structured diagrams (flowcharts, graphs, cycles, boxes-and-arrows) via Typst-native CeTZ/Fletcher, or pictorial/illustrative imagery via OpenAI gpt-image-2. Use when the user asks for a diagram, figure, illustration, or visual.
argument-hint: "what the diagram should show, e.g. 'auth flow: client -> API -> DB'"
allowed-tools: ["*"]
---

# typst-slide-builder: diagram

Diagram request: **$ARGUMENTS**

## Choose the right tool
- **Structured** (flow, pipeline, graph, cycle, architecture boxes, sequence): draw it
  **natively** with CeTZ/Fletcher — crisp, editable, no API. This is the default.
- **Pictorial** (scene, icon, metaphor, textured illustration, photo-like): generate with
  **gpt-image-2**.

## Typst-native path (preferred for structured)
In the slide, import helpers and use them:
```typ
#import "diagrams.typ": hflow, vflow, relation, cycle
#slide(title: "...")[
  #align(center + horizon)[ #hflow(("Client", "API", "Database")) ]
]
```
Helpers: `hflow(items)` horizontal pipeline · `vflow(items)` vertical · `relation(a, b,
label: "...")` · `cycle(items)`. For anything custom, use the re-exported `diagram`,
`node`, `edge` (Fletcher) or `cetz` directly — both are imported in `diagrams.typ`.

## gpt-image-2 path (for pictorial)
```bash
"${CLAUDE_PLUGIN_ROOT}/bin/tsb" image \
  --prompt "<explicit subject, style e.g. 'flat vector / isometric', composition, palette, background>" \
  --out slides/assets/<name>.png [--transparent] [--size 1536x1024] [--quality high]
```
Then embed: `#image("assets/<name>.png")` (or use `img-slide("assets/<name>.png", title: ...)`).
Prompt tips: name subject + style + layout + palette + background explicitly (e.g. "white
background"); avoid long text inside the image (label it in Typst). Note: `gpt-image-2`
does **not** support transparent backgrounds — `--transparent` auto-falls back to opaque,
so for icons/overlays describe the background you want in the prompt. If generation fails
(e.g. org not verified), fall back to the Typst-native path.

After inserting, ensure the live preview is running so the user sees it update; ask if the
diagram matches their intent and refine.
