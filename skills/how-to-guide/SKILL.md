---
name: how-to-guide
description: Answer one specific "how do I…" question about a device from its user manual, and deliver the answer as a short custom PDF guide with steps, controls and a citation to the original page. Says plainly when the manual doesn't cover it. Use for "how do I pair this with two devices", "make me a guide just for resetting the router", "I only want to know how to do X with my Y".
---

# One-task how-to guide

## 1. Pin down the task and the device

Restate the task in one line, along with the exact model and variant. If the request
bundles two tasks, decide whether they belong in one guide.

## 2. Get the source and find the answer

1. `fetch-manual` (or take the user's file) → `<workdir>/original.pdf`, then
   `manual.py map <workdir>`.
2. Search `pages/*.txt` for the task's keywords in the manual's language(s). Then **look at
   the pages that matter**: render them (`pdftoppm -r 110 -f N -l N -png`, cropping big
   sheets) and read the diagrams for button presses, LED states and voice prompts.
3. **If the manual doesn't answer it**, or only partly does, check the manufacturer's
   online help articles, FAQ and firmware release notes for the model before going
   further. Release notes often hold features the printed manual never got. Record each URL
   you use.
4. Sort what you found into three groups:
   - **documented**: in the manual or an official manufacturer page, with a citation
   - **not documented**: the user's question has no official answer
   - **inferred**: general knowledge about this class of device, or about the operating
     system on the other end

## 3. Write the guide

Copy `${CLAUDE_PLUGIN_ROOT}/templates/example-how-to.typ` to `<workdir>/out/<task>.typ`.

- Open with a 2–3 line **In short** that answers the question directly, including "there
  is no documented way to…" if that's the truth.
- Numbered steps, one action each, with the device's own words for buttons, prompts and
  LED colours, and a `#cite-src[...]` after each.
- `#gap[...]` states what the manual and the official pages don't cover, and the date you
  checked. `#inferred[...]` holds anything not from the manufacturer. Keep inferred content
  out of the numbered steps.
- Include only the controls table and notes the task needs. A how-to fits on one or two
  pages.
- Set `source-url` and `source-title` from `source.json`. Put each official web page you
  used in `extra-sources` as `("label", "url")`.

## 4. Render, check, deliver

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py render <workdir>/out/<task>.typ \
  --out <dest>/<YYYY-MM-DD>_<maker-model>_<task>.pdf
```

Look at the rendered pages. Save the PDF where the user wants it (ask if they didn't say).
Reply with the short answer itself, not just the path, and say which parts are documented
and which are inferred.
