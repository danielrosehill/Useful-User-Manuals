// Skeleton for write-from-scratch. Copy to <workdir>/out/, fill in, render.
// Plain text = observed on the item or matched to an identical unit's manual, always with cite-src.
// claimed = only the seller says so. inferred = general knowledge. unknown = nobody says.
#import sys.inputs.templates + "/guide.typ": *
#show: guide.with(
  title: "«Product»: unofficial manual",
  product: "«Brand / model on the label»",
  source-url: "«product page URL»",
  source-title: "the product page and the sources listed here",
  source-label: "Product page",
  generator: "Claude",
  date: "«YYYY-MM-DD»",
  kind: "scratch",
  extra-sources: (
    ("«Manual for identical unit: Brand Model»", "«url»"),
    "«Owner's photos, YYYY-MM-DD»",
  ),
)

= What it is
«…» #cite-src[label photo]

= Parts and controls
#controls(
  [«press / hold»], [«result» #cite-src[tested by owner]],
)

= Setup
+ «…» #cite-src[«Brand Model» manual p. «N»]

= Everyday use
+ «…» #cite-src[«source»]

#inferred[«How this kind of product usually behaves»]

= Ratings
- *Input:* «…» #cite-src[label photo]
#claimed[«Battery capacity, waterproof rating and so on, from the listing»]

= Care
- «…» #cite-src[«source»]

= What we don't know
#unknown[«Question, and how to find out»]
