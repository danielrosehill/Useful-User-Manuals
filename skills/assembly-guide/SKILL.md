---
name: assembly-guide
description: Write illustrated step-by-step assembly instructions for a flat-pack or knock-down product that came with none (metal shelving, racks, desks, bed frames, cabinets, tents, gym gear), from photos of the parts and carton, retailers' photos of the finished unit, and instructions for the same kind of product. Looks for the official instructions first. Use for "this shelf came with no instructions", "how do I build this", "write an assembly manual for this", "make a structure manual", "find or write the installation instructions".
---

# Write assembly instructions from scratch

For products you *build*. For how to *use* a product with no manual, use `write-from-scratch`;
its fact levels and "never infer" list apply here too. If a booklet exists in any language,
use `simple-manual`.

## 1. Look for the official one

- **Read the carton first.** The importer's model number and company name are often printed only
  there, and they search better than the shop's title. "3 of 3" means there are other cartons.
- Run `fetch-manual` with that model number, the importer's name and the shop SKU.
- The same product is usually sold by many shops. Open several listings and look at **every
  gallery image**: one shop often has a real photo of the built unit where the rest reuse a
  render. Shopify shops list all images at `<product-url>.json`. Check for videos too.

Found one: attach that and stop, or offer `simple-manual`.

## 2. Collect three kinds of evidence

| Evidence | What it proves |
|---|---|
| Owner's photos of the unpacked parts | Which parts exist, their shape, holes, which way up |
| Real photos of the assembled unit (not renders) | What goes where: braces, bolt positions, orientation |
| Another maker's instructions for the **same joint type** | Step order and method only. Never its dimensions, bolt sizes, torque or load ratings |

Work from full-size files and zoom in on every joint: thumbnails hide the slots. Save the lot in
`<workdir>/evidence/`. Match the comparison manual on the joint (hooked beam in slotted post,
bolted angle, cam lock, rivet and keyhole), not on the product name, and say which it was.

## 3. Work out the build before writing

1. **Parts table:** part, number expected, seen in the owner's photos or not. Count from the
   assembled photo and say so. **A part that's needed but not in the owner's photos goes at the
   top of the guide** and in your message: they need to find it before starting.
2. **Orientation:** for each part, the one visible feature that says which way up and which way
   round it goes. Most rebuilds come from getting this wrong.
3. **Joint map:** number every bolt or hook position on one drawing. Check it against the real
   photo joint by joint.
4. **Order:** what can be built flat; when it first stands unaided; when it needs two people;
   when to go from finger-tight to tight (after squaring).
5. **Place:** does it fit through the door built? Is there room to reach the sides?
6. **The owner's plan:** if notes or a spec say what it's for, turn that into settings (shelf
   heights for their boxes). Check the arithmetic, and that the hardware allows it.

## 4. Draw the figures

Draw simple SVGs with a small script: exact, free, and correct in a way image models aren't.
Usually enough: right way up / wrong way up, the numbered joint map, a cross-section of the
joint, and the final dimensions. Set real photo crops beside them. Keep labels to a few words.
Don't generate pictures of the product with an image model: it invents holes and braces.

## 5. Write and render

Copy `${CLAUDE_PLUGIN_ROOT}/templates/example-assembly.typ` to `<workdir>/out/manual.typ`.

- One action per `#todo`, 6 to 12 steps, `#cite-src` on each step that rests on evidence.
- `#stop` only for: missing essential parts, the moment it can fall over, and fixing tall
  furniture to the wall before loading.
- Load limits only from the label or the maker. A shop's figure is `#claimed`.
- End with `#unknown` boxes (bolt size, exact hole numbers, wall type) and one `#inferred` box
  saying which steps are normal practice, not the maker's.

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/manual.py render <workdir>/out/manual.typ \
  --out <dest>/<YYYY-MM-DD>_<maker-model>_assembly-guide.pdf
```

Look at every page (`pdftoppm` + `montage`), then compare each figure with the photos again.

## 6. Deliver

File it with the product, titled "Assembly Guide (custom)", with a description saying it isn't
the maker's. In the message: where it is, which parts weren't in the photos, and the unknowns
that matter. If the owner reports a difference while building ("the bolts are M8"), it becomes
Observed: correct the guide and replace the file.

Settings: `profile.env` and `assembly-guide.md` in the overlay (`$USEFUL_USER_MANUALS_HOME`,
`$CLAUDE_USER_DATA/useful-user-manuals/`, `~/.claude-user-data/useful-user-manuals/`) win over
these defaults.

First made 2026-12-31, for a slotted-post metal shelving unit. The shop photo was a render; a
sixth retailer's gallery had the real photos that gave the brace layout.
