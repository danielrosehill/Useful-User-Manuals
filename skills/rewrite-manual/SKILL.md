---
name: rewrite-manual
description: Rewrite a product manual into a clean, single-language PDF covering only what the user cares about. Uses text extraction and OCR, reads the diagrams, keeps step order and warnings, drops boilerplate, and cites the original section for each part. Use for "make me a proper manual for this", "this manual is useless, rewrite it", "one clean English manual from this multilingual leaflet", or when trim-manual can't separate the content by page.
---

# Rewrite a manual

The output is a new document in the plugin's Typst layout. Every page carries the
attribution footer, and the title block cites the original.

## 1. Gather the source

- `fetch-manual` → `<workdir>/original.pdf`. Look for the *full* user guide as well as the
  quick start, and check the manufacturer's online help articles. Quick start leaflets are
  often almost entirely pictures.
- `manual.py map <workdir>` (add `--ocr always --ocr-langs <lang>` for scanned manuals).
- **Read the diagrams.** Render pages (`pdftoppm -r 110 -png`; crop big posters into
  quarters) and look at them. Button presses (×1, ×2, 2 s), LED colours and spoken prompts are
  often only in the pictures. Text extraction alone misses them.
- **Diagrams for the output:** crop them from the original; redraw one (fal, English labels)
  only when the crop won't work for the reader. Rules and the check: `docs/diagrams.md`.
- Settings: `profile.env` and `rewrite-manual.md` in the overlay
  (`$USEFUL_USER_MANUALS_HOME`, `$CLAUDE_USER_DATA/useful-user-manuals/`,
  `~/.claude-user-data/useful-user-manuals/`) win over these defaults, e.g. where to deliver.

## 2. Agree the scope

Ask, or infer from the request:

- language
- which sections (default: setup, everyday use, controls, indicator lights, troubleshooting,
  care, specs)
- the reader's variant, if the manual covers several models (drop the other models' steps)
- depth: a one-page summary or a full manual

## 3. Write

Copy `${CLAUDE_PLUGIN_ROOT}/templates/example-manual.typ` to `<workdir>/out/<name>.typ` and
fill it in. Rules:

- **Faithful.** Keep the manufacturer's steps, values, timings and warnings. Reword for
  clarity, never for meaning. Put a `#cite-src[...]` after each step or block naming the
  original section or page.
- **Safety stays** unless the user asks to skip it (then drop it and say so in one line) if it bears on the content kept (batteries, charging, mains power,
  heat, water), shortened but not softened. Legal and regulatory boilerplate goes.
- **Separate what isn't from the manual.** Use `#gap[...]` where the manual is silent on
  something the user needs, and `#inferred[...]` for general knowledge you add. Never blend
  the two into the manual's own content.
- Use `#controls(...)` for button tables, `#warn` / `#note` / `#tip` for callouts.
- Set `source-url` to the original PDF's URL from `source.json`. Set `extra-sources` to
  any other official pages you used.
- `generator` is the agent's name (default `Claude`). `date` is today's date.

## 4. Render, check, deliver

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py render <workdir>/out/<name>.typ \
  --out <dest>/<YYYY-MM-DD>_<maker-model>_manual.pdf
```

Render the result to PNG and look at every page: check the layout, the footer, and that
nothing was cut off. Save it where the user asked (ask if they didn't say), and report the
path and page count, along with anything the original didn't cover.
