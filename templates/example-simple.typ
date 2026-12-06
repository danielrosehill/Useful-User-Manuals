// Skeleton for simple-manual. Copy to <workdir>/out/, fill in, render with manual.py render.
// Images: pass image("img/step-1.png") (path relative to this file), not a bare string.
#import sys.inputs.templates + "/simple.typ": *
#show: guide.with(
  title: "«Building / Using the Maker Model»",
  product: "«Maker Model»",
  source-url: "«original URL, or empty for a scanned paper booklet»",
  source-title: "«the Hebrew booklet supplied with the product (scan)»",
  generator: "Claude",
  date: "«YYYY-MM-DD»",
  kind: "manual",
)
#set text(size: 13pt)

#summary[
  *The whole job in one sentence:* «…»

  *Time:* «…» #h(1em) *People:* «…» \
  *Rule:* do the steps in order. Tick each box ☐ as you go.
]

= What you need
#grid(columns: (1fr, 1fr), column-gutter: 16pt, row-gutter: 8pt,
  todo[«tool»], todo[«tool»],
)

= Check the box
#table(columns: (auto, auto, 1fr), stroke: 0.5pt + luma(170), inset: 6pt,
  [*Letter*], [*How many*], [*What it is*],
  [A], [1], [«plain name»],
)

#pagebreak()
= Build it
#step(1, "«Short title»", img: none)[
  #todo[«One action.»]
  #todo[«One action.»]
  #cite-src[«booklet p. 6»]
]
#stop[«Only real hazards and irreversible mistakes.»]
