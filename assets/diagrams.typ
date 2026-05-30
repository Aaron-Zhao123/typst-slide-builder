// typst-slide-builder — structured diagram helpers (CeTZ + Fletcher).
//
// These import packages from Typst Universe (downloaded once, then cached).
// Import this file only in slides that actually use a diagram, e.g.:
//   #import "diagrams.typ": *
//   #hflow(("Client", "API", "DB"))
//
// For full control you can also use the re-exported `diagram`, `node`, `edge`
// (Fletcher) and `cetz` directly.

#import "@preview/cetz:0.3.4" as cetz
#import "@preview/fletcher:0.5.5" as fletcher: diagram, node, edge

#let _accent = rgb("#2f5bff")
#let _fill = rgb("#eef1f6")

// Horizontal pipeline of labeled boxes with arrows between consecutive items.
//   #hflow(("Client", "API", "Database"))
#let hflow(items, spacing: 3.0) = diagram(
  spacing: (spacing * 1em, 1em),
  node-corner-radius: 5pt,
  node-stroke: 1pt + _accent,
  node-fill: _fill,
  node-inset: 10pt,
  {
    for (i, it) in items.enumerate() {
      node((i, 0), it)
      if i > 0 { edge((i - 1, 0), (i, 0), "->", stroke: 1.2pt) }
    }
  },
)

// Vertical flow (top -> bottom).
#let vflow(items, spacing: 1.6) = diagram(
  spacing: (1em, spacing * 1em),
  node-corner-radius: 5pt,
  node-stroke: 1pt + _accent,
  node-fill: _fill,
  node-inset: 10pt,
  {
    for (i, it) in items.enumerate() {
      node((0, i), it)
      if i > 0 { edge((0, i - 1), (0, i), "->", stroke: 1.2pt) }
    }
  },
)

// A single labeled relation: A --label--> B.
//   #relation("Producer", "Consumer", label: "events")
#let relation(a, b, label: none, spacing: 4.0) = diagram(
  spacing: (spacing * 1em, 1em),
  node-corner-radius: 5pt,
  node-stroke: 1pt + _accent,
  node-fill: _fill,
  node-inset: 10pt,
  {
    node((0, 0), a)
    node((1, 0), b)
    edge((0, 0), (1, 0), "->", label: label, stroke: 1.2pt)
  },
)

// Cycle of N nodes arranged on a circle with arrows around it.
//   #cycle(("Plan", "Build", "Measure", "Learn"))
#let cycle(items, radius: 2.4) = diagram(
  node-corner-radius: 5pt,
  node-stroke: 1pt + _accent,
  node-fill: _fill,
  node-inset: 9pt,
  {
    let n = items.len()
    for (i, it) in items.enumerate() {
      let a = -90deg + i * (360deg / n)
      node((radius * calc.cos(a), radius * calc.sin(a)), it, name: str(i))
    }
    for i in range(n) {
      edge(label(str(i)), label(str(calc.rem(i + 1, n))), "->", stroke: 1.2pt)
    }
  },
)
