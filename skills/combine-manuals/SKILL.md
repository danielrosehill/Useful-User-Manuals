---
name: combine-manuals
description: Combine several documents about one product (full manual, quick start guide, spec sheet, support article) into one PDF with a contents page and bookmarks, taking only the pages you want from each, such as the English sections. Use for "merge the quick start and the full manual", "one PDF with everything for this product", "combine these manuals, English only".
---

# Combine manuals

Joins original pages from several documents, unaltered, behind one cover that lists and cites
each source. To blend them into a single newly written text, use `rewrite-manual` with all of
them as sources.

## 1. Fetch each document into its own workdir

```
manuals/<maker>-<model>/quick-start/   original.pdf, source.json, map.json
manuals/<maker>-<model>/full-manual/
manuals/<maker>-<model>/specs/
```

- Use `fetch-manual` for each. Look for the usual set: quick start, full manual, spec
  sheet, parts or accessories list, safety booklet, firmware or app guide.
- **Web pages** (a support article): print to PDF from a browser tool, then
  `manual.py fetch <file.pdf> <workdir> --source-url "<page url>"`.
- Check that every document is for the same model and variant.

## 2. Choose pages

Run `manual.py map` on each workdir, then pick pages as `trim-manual` does (steps 2–4 there):
by default the user's language only, without warranty and regulatory pages, keeping one copy
of the safety section. In addition:

- **Duplicates:** the quick start often repeats the manual's setup chapter. Keep the
  better one, or both if they differ, and tell the user.
- **Conflicts:** if two documents disagree (a time, a capacity), don't pick silently. Name
  both and their document dates in `--note` and in your reply.
- **Languages interleaved on the same page:** page selection can't separate them. Keep
  the page as it is, or rewrite that document first and import the result as a part.

Order: quick start, full manual, specs, extras, unless the user says otherwise. Show the
plan as a table (document, pages, what they are) and get a yes.

## 3. Build

One `--part LABEL WORKDIR PAGES` per document, in order. `all` keeps every page.

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py combine \
  --title "<Maker Model>: complete manual (English)" --product "<Maker Model>" \
  --part "Quick start guide" <base>/quick-start 1-2 \
  --part "User manual"       <base>/full-manual 5-18,30 \
  --part "Specifications"    <base>/specs all \
  --note "Left out: other languages, warranty." \
  --fit a4 \
  --out <dest>/<YYYY-MM-DD>_<maker-model>_combined.pdf
```

- The cover lists each part with its start page, original pages kept, source link and
  SHA-256. It is always added.
- Each part gets a PDF bookmark, and the source's own bookmarks are kept under it where they
  point to kept pages.
- `--fit a4` (or `letter`) scales pages onto one paper size, for printing. Leave it off to
  keep original sizes. Don't use it on fold-out sheets, which become unreadable.

## 4. Check and hand over

Render the cover and the first page of each part (`pdftoppm -r 60 -png`) and check that the
start pages on the cover are right. Report the path, page count, pages per part, what was
left out, and any conflicts.

Settings: `profile.env` and `combine-manuals.md` in the overlay
(`$USEFUL_USER_MANUALS_HOME`, `$CLAUDE_USER_DATA/useful-user-manuals/`,
`~/.claude-user-data/useful-user-manuals/`) win over these defaults.
