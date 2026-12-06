# Diagrams: crop first, redraw only when you must

Used by `simple-manual` and `rewrite-manual`.

1. **Crop the original** (`pdftoppm -r 150-200` + `convert -crop`). Prefer a cleaner edition of
   the same manual if one exists. An unaltered crop is always the first choice.
2. **Redraw only when the crop doesn't work for the reader:** a grey photo that won't print,
   callouts in a language they don't read, numbers keyed to a legend on another page.

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/media.py redraw crop.png --out fig-03.png \
  --labels "Filter: turn anticlockwise, lift out" "Lower spray arm" \
  --note "inside the tub from above: spray arm, round filter with a turning arrow, salt cap"
```

- Default endpoint `google/nano-banana-2.1/edit` (about $0.044 per image, 2026-12-06), set by
  `UUM_DIAGRAM_ENDPOINT`. Needs `FAL_KEY`. A `.json` sidecar records endpoint, seed and prompt.
- **List every label in `--labels`.** Image models spell given text well and invent text badly.
  Keep labels short (2–6 words); put long explanations in the step text instead.
- `--note` says what the drawing shows. It anchors the model to the real parts.
- **Check the result against the crop, side by side, every time.** Same parts, same arrow
  directions, nothing added or removed, every label pointing at the right part, nothing cut off
  at the edge. A part you don't recognise may still be real: look at the crop before calling it
  invented (2026-12-06 pilot: a cross-shaped spray-arm hub looked invented and wasn't).
  If it fails, change the seed or the note and try once more; after two failures use the crop.
- **Mark it as a redraw** in the document: caption it "Redrawn from <manual> p. N" with
  `#cite-src`, so the reader knows it is not the maker's artwork.

## Lessons (2026-12-06, first three appliance manuals)

- **Symbols and icons are where redraws fail.** A control panel redrawn from a photo got the
  grill, fan and defrost symbols wrong on the first try and invented a stopwatch and lamp on the
  second. Fix that worked: paste the real symbols, cropped from the manual, over the redraw, and
  say so in the caption. Better still, show symbols as crops beside the text and redraw only
  the panel layout.
- **Numbered callouts keyed to a legend** (a detergent drawer, a panel) redraw well when the
  labels are passed in `--labels`; so does cropping the foreign-language key out and setting an
  English key beside the original drawing, which costs nothing.
