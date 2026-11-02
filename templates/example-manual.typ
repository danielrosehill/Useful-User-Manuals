// Skeleton for rewrite-manual. Copy to <workdir>/out/, fill in, render with manual.py render.
#import sys.inputs.templates + "/guide.typ": *
#show: guide.with(
  title: "<Maker Model>: user manual",
  product: "«Maker Model, variant»",
  source-url: "«source_url from source.json»",
  source-title: "the <Maker Model> User Guide <version>",
  generator: "Claude",
  date: "«YYYY-MM-DD»",
  kind: "manual",
  extra-sources: (),
)

#outline(title: none, depth: 1)

= What's in the box
- …

= Setup
+ … #cite-src[p. 4]

= Everyday use
== «Task»
+ … #cite-src[p. 6]

= Controls and lights
#controls(
  [«press / hold»], [«result»],
)

= Troubleshooting
#controls(
  [«symptom»], [«fix»],
)

= Care and safety
#warn[«battery, charging, heat or water warnings kept from the original, shortened not softened»]

= Specifications
- …
