// typst-slide-builder — self-contained slide theme (pure Typst, no external packages).
//
// Each helper renders one slide as its own 16:9 page, so the deck compiles to a
// clean per-page PDF/SVG with zero network dependency. Diagrams (CeTZ/Fletcher)
// live in diagrams.typ and are imported only when used.
//
// Customize the palette/fonts by editing `theme` below, or swap a named theme
// via /typst-slide-builder:theme.

#let theme = (
  bg:     rgb("#ffffff"),
  fg:     rgb("#1b1f27"),
  accent: rgb("#2f5bff"),
  accent2:rgb("#13c2a3"),
  muted:  rgb("#6b7280"),
  faint:  rgb("#eef1f6"),
  // First installed family wins. Add "Inter" / "Segoe UI" / "Consolas" at the
  // front for your platform if you have them installed.
  font:   ("Helvetica Neue", "Arial"),
  mono:   ("Menlo", "Courier New"),
)

#let _aspect = state("tsb-aspect", "presentation-16-9")

// Deck-wide metadata (used in footer). Defined before _page so the closure captures it.
#let deck-meta = state("tsb-deck-meta", (:))

// Base page wrapper used by every slide. Uses `set page` + a weak pagebreak so
// each slide is its own page and the leading (config-only) page is reused by the
// first slide instead of rendering blank.
#let _page(body, fill: none, footer: true) = context {
  set page(
    paper: _aspect.get(),
    margin: (x: 2.0cm, top: 1.5cm, bottom: 1.3cm),
    fill: if fill == none { theme.bg } else { fill },
    footer: if footer {
      context [
        #set text(size: 9pt, fill: theme.muted)
        #grid(columns: (1fr, auto),
          align(left)[#deck-meta.get().at("title", default: "")],
          align(right)[#counter(page).display()],
        )
      ]
    } else { none },
  )
  pagebreak(weak: true)
  set text(font: theme.font, fill: theme.fg, size: 22pt)
  set par(leading: 0.7em, justify: false)
  show heading: set text(fill: theme.fg)
  show raw: set text(font: theme.mono)
  show link: set text(fill: theme.accent)
  body
}

// Call once at the top of deck.typ to set aspect ratio + footer title.
#let deck(title: "", aspect: "16-9") = {
  _aspect.update(if aspect == "4-3" { "presentation-4-3" } else { "presentation-16-9" })
  deck-meta.update((title: title))
}

// A small accent rule used under titles.
#let _rule() = box(width: 56pt, height: 4pt, radius: 2pt, fill: theme.accent)

// ---- Slide helpers --------------------------------------------------------

#let title-slide(title: "", subtitle: none, author: none, date: none) = _page(
  footer: false,
  fill: theme.bg,
  {
    set page(margin: (x: 2.4cm, y: 2.4cm))
    v(1fr)
    block(inset: 0pt)[
      #_rule()
      #v(10pt)
      #text(size: 46pt, weight: 800, fill: theme.fg)[#title]
      #if subtitle != none [ \ #v(6pt) #text(size: 24pt, fill: theme.muted)[#subtitle] ]
    ]
    v(1fr)
    if author != none or date != none {
      text(size: 16pt, fill: theme.muted)[
        #author #if (author != none and date != none) [ · ] #date
      ]
    }
  },
)

#let section-slide(title) = _page(
  footer: false,
  fill: theme.accent,
  {
    set text(fill: white)
    v(1fr)
    box(width: 56pt, height: 4pt, radius: 2pt, fill: white)
    v(10pt)
    text(size: 40pt, weight: 800)[#title]
    v(1fr)
  },
)

// Standard content slide: title bar + body.
#let slide(title: none, body) = _page({
  if title != none {
    text(size: 30pt, weight: 700)[#title]
    v(4pt)
    _rule()
    v(14pt)
  }
  body
})

// Two columns with an optional title. left/right are content blocks.
#let two-col(title: none, left, right, ratio: (1fr, 1fr), gutter: 28pt) = _page({
  if title != none {
    text(size: 30pt, weight: 700)[#title]
    v(4pt); _rule(); v(14pt)
  }
  grid(columns: ratio, gutter: gutter, left, right)
})

// Full image slide (optionally titled + captioned).
#let img-slide(path, title: none, caption: none, fit: "contain") = _page({
  if title != none { text(size: 28pt, weight: 700)[#title]; v(8pt) }
  set align(center)
  block(width: 100%, height: if title != none { 78% } else { 88% })[
    #image(path, width: 100%, height: 100%, fit: fit)
  ]
  if caption != none { v(6pt); text(size: 14pt, fill: theme.muted)[#caption] }
})

// A centered pull-quote slide.
#let quote-slide(body, attribution: none) = _page(fill: theme.faint, footer: false, {
  v(1fr)
  set align(center)
  text(size: 30pt, weight: 600, style: "italic")[“#body”]
  if attribution != none { v(16pt); text(size: 18pt, fill: theme.muted)[— #attribution] }
  v(1fr)
})

// Inline callout box for emphasis within a slide.
#let callout(body, kind: "info") = {
  let c = if kind == "warn" { theme.accent2 } else { theme.accent }
  block(
    width: 100%, inset: 12pt, radius: 8pt, fill: theme.faint,
    stroke: (left: 4pt + c),
  )[#body]
}

// A bullet list with comfortable spacing (use like #bullets[- a\n- b]).
#let bullets(body) = { set list(spacing: 0.9em, marker: text(fill: theme.accent)[•]); body }
