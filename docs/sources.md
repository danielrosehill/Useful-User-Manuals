# Manufacturer sources

Notes on where manufacturers keep their manuals and how to download them. Per maker, record
what was **confirmed** (with the date) and what is **assumed**. Add an entry whenever you
work out a new maker.

## Yealink (confirmed 2026-11-02)

- `support.yealink.com` is a Nuxt app. Its search API works without a browser or cookies:

  ```bash
  curl -sS -X POST https://support.yealink.com/support/v2/front/search \
    -H 'content-type: application/json' \
    -d '{"skip":0,"limit":50,"filter":{"input":"BH71"}}'
  ```

  `data.value[]` has `sourceType` (`document`, `firmware…`, `video`, `technical…`),
  `sourceName` (contains `<em>` highlight tags; strip them), `code`, `productName` and
  `pathNames` (e.g. `["User Guide","Pair & Connect"]`, `["QSG"]`).
- A document page is `https://support.yealink.com/docs/<anything>/<anything>/<code>`. The
  slugs aren't checked. The page is server-rendered, so plain curl returns the article
  text, including FAQ blocks.
- PDF documents: the page HTML has a `fileID` (a 30-character id like
  `16ksnl0fjex380k0s8qm94ygh8bw5u`). Resolve it with
  `GET https://support.yealink.com/support/v2/front/file/downloadURL?fileID=<id>` →
  `data.downloadUrl`, a public CDN URL on `cdn-resource.yealink.com`, which `manual.py fetch`
  downloads directly.
- Product pages on `www.yealink.com/en/product-detail/<slug>` only link the datasheet and
  flyer (`/website-service/download/…pdf`), not the guides.
- Reseller mirrors (ipphone-warehouse, manualsfile) are behind Cloudflare and return 403 to
  curl and to headless browsers.
- Headset quick start guides (BH7x) are wide fold-out sheets. V1.5 of the BH71 one has
  hardly any text: it is pictures with EN/DE/FR/ES captions interleaved line by line, so page
  trimming can't separate the languages. Use the online "User Guide" articles and render the
  diagrams.
