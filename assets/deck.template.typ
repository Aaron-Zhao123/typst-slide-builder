// Starter deck — edit freely. The live preview reloads on save.
// Helpers come from theme.typ; structured diagrams from diagrams.typ.

#import "theme.typ": *
#import "diagrams.typ": hflow, vflow, relation, cycle

// Deck-wide config (footer title + aspect ratio).
#deck(title: "My Deck", aspect: "16-9")

// 1) Title slide
#title-slide(
  title: "Project Title",
  subtitle: "A short, punchy subtitle",
  author: "Your Name",
  date: "2026",
)

// 2) Content slide with bullets and a callout
#slide(title: "What this is")[
  #bullets[
    - Turn LaTeX / PDF / PowerPoint / images into editable Typst slides
    - Live Chrome preview that reloads as you edit
    - Diagrams via CeTZ/Fletcher or gpt-image-2
  ]
  #v(10pt)
  #callout[Edit `slides/deck.typ` and watch this update live, then `tsb pdf` to export.]
]

// 3) A structured diagram (Fletcher)
#slide(title: "How it flows")[
  #align(center + horizon)[
    #hflow(("Materials", "Ingest", "Author", "Preview", "PDF"))
  ]
]
