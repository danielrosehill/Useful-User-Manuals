// Cover and contents for `manual.py combine`. Input `data` is a JSON string:
// {title, product, generator, date, note, parts: [{label, start, pages, kept, source_url, retrieved, sha256}]}
#let d = json(bytes(sys.inputs.data))

#set page(paper: "a4", margin: 2.2cm)
#set text(font: ("Liberation Sans", "DejaVu Sans", "Arial"), size: 10.5pt)
#show link: set text(fill: rgb("#2563eb"))

#v(1.5cm)
#text(size: 22pt, weight: "bold")[#d.title]
#if d.product != "" [
  #v(0.2cm)
  #text(size: 13pt, fill: luma(80))[#d.product]
]
#v(0.6cm)

#block(fill: luma(240), inset: 14pt, radius: 4pt, width: 100%)[
  *This is not the manufacturer's document.* \
  It was compiled by #d.generator on #d.date from the #d.parts.len() documents below, keeping
  only the selected pages. The pages after this contents section are pages of the
  originals, with their content unaltered.
  #if d.note != "" [
    #v(0.4em)
    #d.note
  ]
]

#v(0.4cm)
#text(size: 14pt, weight: "bold")[Contents]

#for p in d.parts [
  #block(breakable: false, above: 1.1em, width: 100%)[
    #grid(columns: (1fr, auto),
      text(weight: "bold", size: 11.5pt)[#p.label],
      text(weight: "bold", size: 11.5pt)[page #p.start])
    #set text(size: 8.5pt, fill: luma(80))
    #p.pages #if p.pages == 1 [page] else [pages] (original pages: #p.kept) \
    Original: #if p.source_url != "" { link(p.source_url)[#p.source_url] } else [local file]
    #if p.retrieved != "" [ · retrieved #p.retrieved] \
    #if p.sha256 != "" [SHA-256: #text(size: 7pt)[#raw(p.sha256)]]
  ]
]

#v(1fr)
#text(size: 9pt, fill: luma(110))[
  Page numbers above count from this cover. Safety, warranty and regulatory information
  may have been left out. Check the originals for anything that affects safe use or your
  legal rights.
]
