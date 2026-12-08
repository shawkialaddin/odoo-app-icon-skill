# odoo-app-icon — agent skill

A skill for **Claude Code** and **Codex** that designs Odoo app (home-menu) icons in the official
Odoo 17–19 style: flat geometric shapes, the Odoo palette, and the darker "overlap" where shapes cross.
It also covers rendering, a style check, side-by-side previews, and installing the icon in a module.

## Before → after

Typical custom-module icons (glossy gradients, letters, clip-art, neon) redrawn with this skill.
All icons here are dummy samples.

![before and after](docs/before_after.png)

## Sample icons

![sample icons](docs/examples.png)

## Install

Claude Code (personal, all projects):

```bash
git clone https://github.com/shawkialaddin/odoo-app-icon-skill.git /tmp/odoo-app-icon-skill
cp -r /tmp/odoo-app-icon-skill/odoo-app-icon ~/.claude/skills/
```

Claude Code (one project, shared via the repo): copy `odoo-app-icon/` into `<project>/.claude/skills/`.

Codex: copy `odoo-app-icon/` into `~/.codex/skills/` (or your project's skills folder).

## Use

Ask the agent, for example: *"design an app icon for my field-visits module"* or
*"this module's app icon looks cheap, redo it in Odoo style"*. The skill is picked up automatically.

Helper script (Python 3 + one SVG renderer: `rsvg-convert`, `pip install cairosvg`, Inkscape, or Chrome/Chromium;
`preview` and `compare` need Chrome/Chromium):

```bash
python3 odoo-app-icon/scripts/icon_tool.py check   icon.svg
python3 odoo-app-icon/scripts/icon_tool.py render  icon.svg -o icon.png
python3 odoo-app-icon/scripts/icon_tool.py preview icon.svg odoo-app-icon/examples/map_pin.svg -o preview.png
python3 odoo-app-icon/scripts/icon_tool.py compare old_icon.png icon.svg -o before_after.png
```

## Contents

- `odoo-app-icon/SKILL.md` — style rules, palette, overlap pairs, clipPath technique, install steps, checklist
- `odoo-app-icon/scripts/icon_tool.py` — check / render / preview / compare
- `odoo-app-icon/examples/` — 16 sample icons to learn from
- `docs/` — the images above (the "before" icons are made-up bad examples)
