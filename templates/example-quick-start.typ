// Skeleton for quick-start. Two pages at most. Copy to <workdir>/out/, fill in, render.
#import sys.inputs.templates + "/guide.typ": *
#show: guide.with(
  title: "«Maker Model»: quick start",
  product: "«Maker Model, variant»",
  source-url: "«source_url from source.json»",
  source-title: "the «Maker Model» User Manual «version»",
  generator: "Claude",
  date: "«YYYY-MM-DD»",
  kind: "quick-start",
)

*You'll be done when:* «the first successful use, in one line».

= Before you start
- «Part or tool the reader can't do without» #cite-src[p. «N»]

#warn[«Only a hazard or irreversible mistake on this path»]

= Steps
+ «One action.» #cite-src[p. «N»]
+ «One action.» #cite-src[p. «N»]
+ «First use, and how to tell it worked.» #cite-src[p. «N»]
+ «Switch off.» #cite-src[p. «N»]

= Next
- «Topic»: full manual p. «N»
