---
name: quick-start
description: Make a one- or two-page quick start guide for a product from its full manual, covering only unboxing to first successful use. Checks first whether the maker already publishes one. Use for "make me a quick start guide", "just get me up and running with this", "the manual has no quick start", "what do I do first".
---

# Quick start guide

Takes the reader from the closed box to the first successful use, then stops. For one later
task use `how-to-guide`; for the whole product, condensed, use `summary-manual`.

## 1. Get the source, and check for an official one

- `fetch-manual`, then `manual.py map <workdir>`.
- **Look for the maker's own quick start guide.** If there is a usable one in the user's
  language, offer it (through `trim-manual` if it's multilingual) before writing another. Go
  ahead when there is none, it's only wordless pictures, or the user wants their own.
- No manual at all: use `write-from-scratch`.
- Read the setup and first-use pages as images too (`pdftoppm -r 110 -png`). Button
  presses, light colours and part positions are often only in the drawings.
- Settings: `profile.env` and `quick-start.md` in the overlay
  (`$USEFUL_USER_MANUALS_HOME`, `$CLAUDE_USER_DATA/useful-user-manuals/`,
  `~/.claude-user-data/useful-user-manuals/`) win over these defaults.

## 2. Choose what goes in

Define "first successful use" in one line (vacuum: picks up dirt from a dry floor; router:
a phone is online). Keep only what is needed to reach it:

- what must be in the box, only if a missing part would stop the reader
- assembly, power or charging, pairing or basic settings
- the first use, and how to tell it worked
- how to switch it off
- hazards and irreversible mistakes on that path ("fit the wet filter before picking up water")

If the product has several modes, cover the one the user will use first. If you can't tell
which, ask. List the others in one line with their page in the full manual.

## 3. Write

Copy `${CLAUDE_PLUGIN_ROOT}/templates/example-quick-start.typ` to `<workdir>/out/quick-start.typ`.

- **Two pages at most.** If it runs over, cut content, not font size.
- 5–9 numbered steps, one action each, in the order the hands do them.
- `#cite-src[p. N]` after each step. `#gap[...]` and `#inferred[...]` as in the other guides.
- One drawing where it saves words. Rules: `docs/diagrams.md`.
- End with "Next": up to four pointers to pages in the full manual.

## 4. Render, check, deliver

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py render <workdir>/out/quick-start.typ \
  --out <dest>/<YYYY-MM-DD>_<maker-model>_quick-start.pdf
```

Look at the pages. Then walk through the steps as someone who has never seen the product:
every part and button named must have been introduced or be obvious. Report the path, and
any step the manual didn't cover.
