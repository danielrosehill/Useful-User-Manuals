// "Simple manual" helpers: one action per checkbox, big numbered steps, STOP boxes.
// Import after guide.typ:  #import sys.inputs.templates + "/simple.typ": *
#import "guide.typ": *

#let todo(body) = grid(columns: (auto, 1fr), column-gutter: 8pt, text(15pt)[☐], body)
#let stop(body) = block(width: 100%, fill: rgb("#fdecea"), stroke: (left: 4pt + rgb("#c62828")),
  inset: 11pt, radius: 2pt, above: 0.8em)[*STOP:* #h(0.4em) #body]
#let step(n, title, img: none, w: 60%, body) = block(breakable: false, width: 100%, above: 1.3em)[
  #grid(columns: (auto, 1fr), column-gutter: 12pt,
    circle(radius: 16pt, fill: black)[#set align(center + horizon); #text(white, 16pt, weight: "bold")[#n]],
    [#text(15pt, weight: "bold")[#title] #v(0.3em) #body])
  #if img != none { v(0.3em); align(center, image(img, width: w)) }
]
#let summary(body) = block(fill: luma(235), inset: 14pt, radius: 3pt, width: 100%)[#body]
