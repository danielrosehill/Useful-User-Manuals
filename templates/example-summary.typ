// Skeleton for summary-manual. Copy to <workdir>/out/, fill in, render.
#import sys.inputs.templates + "/guide.typ": *
#show: guide.with(
  title: "«Maker Model»: summary manual",
  product: "«Maker Model, variant»",
  source-url: "«source_url from source.json»",
  source-title: "the «Maker Model» User Manual «version» («N» pages)",
  generator: "Claude",
  date: "«YYYY-MM-DD»",
  kind: "summary",
)

Page numbers refer to «PDF / printed» pages of the original.

= At a glance
- *What it does:* «…»
- *Limits:* «capacity, load, temperature» #cite-src[p. «N»]

= Everyday use
== «Task»
+ «…» #cite-src[p. «N»]

= Other features
- *«Feature»:* «one line» #cite-src[p. «N»]

= Maintenance
#table(columns: (auto, 1fr, auto), stroke: 0.4pt + luma(200), inset: 6pt,
  table.header[*When*][*Do this*][*Page*],
  [«Monthly»], [«…»], [«N»],
)

= Lights, errors and reset
#table(columns: (auto, 1fr, auto), stroke: 0.4pt + luma(200), inset: 6pt,
  table.header[*Shows*][*Meaning and fix*][*Page*],
  [«E1»], [«…»], [«N»],
)

= Safety that affects use
#warn[«Shortened, not softened» #cite-src[p. «N»]]

= Left out
- «Section»: original pp. «N–N»
