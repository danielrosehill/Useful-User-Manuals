---
name: simple-manual
description: Turn a manual that's hard to follow (photos or a scan of a paper booklet, any language, pages in any order) into a dead-simple English step-by-step PDF: one action per checkbox, big numbered steps, the original diagrams, STOP boxes only where a mistake is costly. Then print, file or share it. Use for "translate this manual and make it idiot-proof", "I photographed the instructions, make me an English version", "simple English manual from this Hebrew/Chinese/German booklet", "just the steps, skip the safety warnings".
---

# Simple manual (photos or scans, any language)

`rewrite-manual` makes a faithful, complete manual from an official PDF. This skill is for
the person with a paper booklet in a language they don't read who wants to *do the job*:
fewest words, one action per line, nothing to interpret. First made 2026-11-27 from a
21-page Hebrew assembly booklet for a standing-desk frame.

## 1. Gather the source

- **Photos / scan:** get the files (a phone share, a scanned PDF, an attachment in an
  inventory app). Render a PDF with `pdftoppm -r 110 -png in.pdf <tmp>/p`.
- **Fix the page order before reading.** Scans often come out reversed or shuffled. Use the
  printed page numbers, and note missing pages (a blank p. 2 is common).
- Read the pages as images, 4 per contact sheet to save context:
  `montage p-01.png p-02.png p-03.png p-04.png -tile 2x2 -geometry +4+4 sheet1.png`.
  Typed text in the scan is readable at 110 dpi; zoom with a crop if it isn't.
- **Look for a cleaner edition of the same manual** (`fetch-manual`). Booklets for
  imported products are often a translation of the maker's English or Chinese manual with
  the same drawings. If the drawings match, crop the diagrams from the clean PDF
  (`pdftoppm -r 150` + `convert -crop`) instead of using a blurry photo. Check that the
  steps really match; say which edition the pictures come from.
- **No usable drawing?** (a grey photo, callouts in another language, a legend on another
  page): redraw it with English labels, then check it against the original. `docs/diagrams.md`.
- Settings: `profile.env` and `simple-manual.md` in the overlay
  (`$USEFUL_USER_MANUALS_HOME`, `$CLAUDE_USER_DATA/useful-user-manuals/`,
  `~/.claude-user-data/useful-user-manuals/`) win over these defaults, e.g. where to deliver.
- Want it as audio too? Write the steps first, then run `audio-manual` from them, keeping
  the step numbers.

## 2. Agree the scope (ask only if unclear)

- Output language (default English).
- **Safety text:** by default keep only hazards that change what the reader does (two
  people to lift, unplug first, don't overtighten, drill depth). If the user says to skip
  the safety warnings, drop them, and add one footer line that general safety warnings were
  left out at the user's request. Legal, warranty, disposal and regulatory text always goes.
- Their setup, if they've told you (table size, tools they own). Put it in the steps
  ("the top is 28 mm thick, so drill no deeper than 15 mm").

## 3. Write it simple

Copy `${CLAUDE_PLUGIN_ROOT}/templates/example-simple.typ` to `<workdir>/out/<name>.typ`.

- **One action per `#todo`.** Imperative, under ~15 words. "Put in 4 screws S-A. Tighten
  with the Allen key." Not paragraphs.
- Keep the manual's **part letters and screw-bag codes**, and add a plain name the first
  time ("A: long middle bar").
- Split steps at natural pauses (a new part, a new tool). 10–20 steps is normal.
- Open with a one-sentence summary of the whole job, time, and how many people.
- `#stop[...]` only for things that break the product or hurt someone. More than one per
  page and readers stop seeing them.
- Translate the meaning, not the words. If the original contradicts itself (e.g. drawings
  that flip the frame halfway), choose the safe, simple order and mark the change.
- Anything not in the original (a drill-bit size, a measurement, the reset procedure from
  another manual) goes in a `#tip`, `#gap` or `#inferred`, and is listed in one closing line.
- `#cite-src[booklet p. N]` after each step, small and grey.
- Pictures: `#step(3, "…", img: image("img/step-3.png"))[…]`. Write `image(...)` in your own
  file; a bare path string would resolve against the template folder and fail.

## 4. Render, look, deliver

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py render <workdir>/out/<name>.typ --out <dest>/<YYYY-MM-DD>_<maker-model>_simple-manual.pdf
```

Make a thumbnail sheet of every page (`pdftoppm -r 30` + `montage -tile 7x`) and check for
orphaned headings, images split from their step, and mostly blank pages. Then deliver what
the user asked for:

- **Print:** single- or double-sided as the user says; say the page count first if it's more than a few pages.
- **File it** with the product: the project repo, the inventory record (attachment type
  `manual`, title "Simple English manual", description naming the source), or a shared drive.
- **Live coaching:** the same steps work as the guide for a voice/camera assistant. Keep
  the step numbers identical everywhere the user might use them.

Report the path, page count, and what you added that wasn't in the original.
