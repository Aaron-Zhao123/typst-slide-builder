---
description: Switch or customize the deck's visual theme — colors, fonts, accent, aspect ratio. Apply a named preset (default, dark, academic) or custom colors. Use when the user wants the slides to look different.
argument-hint: "a preset name (default | dark | academic) or a description like 'navy + warm gray, serif'"
allowed-tools: ["*"]
---

# typst-slide-builder: theme

Request: **$ARGUMENTS**

The look is controlled by the `#let theme = (...)` palette block near the top of
`slides/theme.typ` (and the `#deck(aspect: ...)` call in `slides/deck.typ`).

## Apply a named preset
Presets live in `slides/themes/` (copied there by `tsb init`): `dark.typ`, `academic.typ`,
and the built-in default already in `theme.typ`. To apply one, **replace the
`#let theme = (...)` block** in `slides/theme.typ` with the block from the chosen preset
file (read it, then Edit `theme.typ`). Do not change the helper functions below it.

## Custom palette
If the user describes colors/fonts, edit the fields in the `theme` dict directly:
- `bg`, `fg`, `accent`, `accent2`, `muted`, `faint` — `rgb("#......")` values
- `font`, `mono` — font-family fallback arrays (first installed one wins)

## Aspect ratio
Edit the `#deck(title: ..., aspect: "16-9")` call in `slides/deck.typ`; use `"4-3"` for
classic. 

After editing, the live preview reloads automatically — confirm the new look with the user
and tweak. (Pick `accent` to match brand color; keep `fg`/`bg` high-contrast for legibility.)
