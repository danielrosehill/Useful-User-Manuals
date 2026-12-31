// Skeleton for assembly-guide. Copy to <workdir>/out/, fill in, render with manual.py render.
// Images: pass image("img/x.svg") (path relative to this file), not a bare string.
#import sys.inputs.templates + "/simple.typ": *
#show: guide.with(
  title: "Building the «product»",
  product: "«Maker model · size»",
  source-url: "«page with the real photos»",
  source-title: "photos of this unit and the sources listed here",
  source-label: "Photos of a built unit",
  generator: "Claude",
  date: "«YYYY-MM-DD»",
  kind: "scratch",
  extra-sources: (
    "«Owner's photos of the parts, YYYY-MM-DD»",
    ("«Other maker's instructions, same joint type»", "«url»"),
  ),
)
#set text(size: 11pt)

#summary[
  *The whole job:* «one sentence»

  *People:* «2, from step N» \
  *Where:* «what to build flat, and where to join it»
]

= Check the parts first
#table(columns: (1fr, auto, auto), stroke: 0.5pt + luma(170), inset: 6pt,
  [*Part*], [*Expect*], [*In your photos?*],
  [«Posts»], [«4»], [«Yes»],
  [«Braces»], [«6»], [*Not seen*],
)
Counted from photos of a built unit, not from a parts list.
#stop[«Essential part not seen: where to look, who to contact.»]

= What you need
#grid(columns: (1fr, 1fr), column-gutter: 16pt, row-gutter: 8pt,
  todo[«tool»], todo[«tool»],
)

= Build it
#step(1, "«Turn the parts the right way up»", img: none)[
  #todo[«The visible feature that shows which way up.»]
  #cite-src[«owner's photos»]
]
#stop[«The moment it can fall over.»]

= Loading it
- «Limit» #cite-src[«label»]

= What we don't know
#unknown[*«Bolt size.»* «How to find out.»]
#inferred[«Which steps are normal practice and not from the maker.»]
