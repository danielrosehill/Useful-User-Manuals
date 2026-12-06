# Useful User Manuals

Public agent-skills plugin (`useful-user-manuals`). Release tier: **small** (tags `v1.0`, `v1.1`, …).

- Skills in `skills/*/SKILL.md`; all PDF work goes through `scripts/manual.py` (uv, PEP 723, pypdf).
- Diagram redraws, narration and the audio check go through `scripts/media.py` (stdlib; fal + ffmpeg).
  Settings come from the user's overlay `profile.env`; never put a voice, path or folder ID in the plugin.
- Typst layout in `templates/guide.typ`; the attribution cover in `templates/cover.typ`. Never
  remove the attribution footer, cover or `gap`/`inferred` separation; they are the point.
- Maker-specific download notes go in `docs/sources.md` (confirmed vs assumed, dated).
- Keep it generic: no personal paths, hosts or secret stores.
