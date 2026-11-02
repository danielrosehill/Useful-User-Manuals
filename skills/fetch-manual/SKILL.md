---
name: fetch-manual
description: Find and download the official user manual PDF for a product (headset, appliance, router, camera…) and save it with its source URL and checksum, ready for trimming or rewriting. Use for "get the manual for my X", "download the user guide for this model", "find the PDF manual", or when another skill in this plugin needs the original.
---

# Fetch a manual

Goal: one untouched original PDF per product, in a workdir, with a record of where it came
from. Every generated document cites that record, so the source URL matters as much as the
file.

## 1. Pin down the product

Get the exact model, and the variant if there is one (e.g. "BH71 Pro" vs "BH71 Lite", "USB-A"
vs "USB-C"). Manuals differ between variants. If the user isn't sure, ask them for the label
on the device or the box.

## 2. Pick the workdir

Ask where outputs should go unless the user has said. Default: `./manuals/<maker>-<model>/`
in the current directory. Lowercase, hyphens.

## 3. Find the PDF, official first

Try these sources in order:

1. **The manufacturer's support or download page.** Search `"<maker> <model>" user guide pdf`
   and `"<maker> <model>" quick start guide`, and also look on the maker's own support site.
   Often there are several documents: a *Quick Start Guide*, which is short, pictorial and
   multilingual, and a full *User Guide*. Prefer the full guide, and record both if both exist.
2. **Manufacturer CDN links** that resellers and support pages point to.
3. **Mirrors** (manualslib, manualsfile, reseller PDFs) only as a last resort. Say on the
   output that the copy is from a mirror.

Notes on specific manufacturers are in `docs/sources.md`. Read it first if the manufacturer
is listed, and add to it when you work out a new one.

## 4. Download

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py fetch "<pdf-url>" <workdir> --product "<Maker Model>"
```

- If the result has `"ok": false`, the server returned a bot-check page, a 403 or an HTML
  viewer. Don't give up: open the page in a real browser tool, find the request that
  actually serves the PDF (in the network log), and fetch that URL. Some support sites hand
  out the CDN URL from a JSON endpoint (see `docs/sources.md`).
- **The user already has the file:** pass the local path, plus `--source-url` if you can
  find where it is published. If you can't, use the manufacturer's support page for the
  model as the source and say that it's the support page, not the file itself.

This writes `<workdir>/original.pdf` and `<workdir>/source.json`, which records the URL,
retrieval time, SHA-256 and page count.

## 5. Report

Tell the user the document title and version (from its cover), the page count, the
source, and whether it's the full guide or only a quick start guide. Then offer the next
step: `trim-manual`, `rewrite-manual` or `how-to-guide`.
