---
name: summary-manual
description: Condense a very long product manual into a short summary manual, a few pages covering the whole product with a page reference back to the original for every topic. Use for "summarise this manual", "this manual is 200 pages, give me the short version", "condensed manual", "what's actually in this manual that matters".
---

# Summary manual

For long manuals (roughly 40 pages or more in one language). It covers the *whole* product
briefly and works as an index to the original. `rewrite-manual` keeps the full steps of the
sections it covers; `quick-start` stops at first use.

## 1. Gather and size it

- `fetch-manual`, then `manual.py map <workdir>`. Work only from the pages in the user's
  language; `map.json` shows which those are.
- Set the length with the user, or default to about a tenth of the same-language pages,
  between 2 and 10.
- Settings: `profile.env` and `summary-manual.md` in the overlay
  (`$USEFUL_USER_MANUALS_HOME`, `$CLAUDE_USER_DATA/useful-user-manuals/`,
  `~/.claude-user-data/useful-user-manuals/`) win over these defaults.

## 2. Read all of it, in sections

- Take the table of contents as the checklist. Read `pages/*.txt` section by section and
  note for each: what it lets you do, key values, warnings, original page range.
- Don't summarise from the contents page or the first chapters. Every section gets read and
  then either summarised or listed as left out.
- Look at the pages that are mostly drawings (`pdftoppm -r 110 -png`).

## 3. Rank

1. **Full steps:** what an owner does often, or must get right (daily use, cleaning).
2. **One or two lines and a page reference:** occasional features and settings.
3. **Named under "Left out":** other variants, legal and regulatory text, rare functions.

Always keep: limits and capacities, maintenance intervals, error codes and lights, reset
procedures, and hazards that affect use. These are why people reopen a manual.

## 4. Write

Copy `${CLAUDE_PLUGIN_ROOT}/templates/example-summary.typ` to `<workdir>/out/summary.typ`.

- Copy numbers, times, codes and part numbers exactly. Check each against the page.
- `#cite-src[p. N]` on every topic. Say once whether N is the **PDF page** or the
  **printed page** if they differ, and use the same one throughout.
- Shorten warnings, never soften them.
- Fill in "Left out", so the reader knows what else the original covers.

## 5. Render, check, deliver

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py render <workdir>/out/summary.typ \
  --out <dest>/<YYYY-MM-DD>_<maker-model>_summary.pdf
```

Check the pages by eye, spot-check five page references against the original, and confirm
every contents entry is either covered or under "Left out". Report the path, the page count
before and after, and what was left out.
