---
name: odoo-app-icon
description: Design Odoo app (home-menu) icons that match the official Odoo 17-19 icon style - flat geometric shapes, the Odoo palette, darker "overlap" where shapes cross - and install them in a module. Use whenever creating, redesigning or fixing an Odoo module/app icon, a menu web_icon, static/description/icon.png or icon.svg, or when someone says an app icon looks off, cheap, inconsistent or "not like Odoo's".
---

# Odoo App Icon

Make a custom app icon look like it ships with Odoo. Odoo's own icons follow strict rules;
follow them exactly instead of improvising. 16 finished examples are in `examples/` - open
2-3 of them before drawing.

## 1. Pick the metaphor (before any drawing)

- Read the module manifest/models to learn what the app actually does.
- Choose **one main object + one modifier** that tells the story, e.g.
  receipt + AI sparkle (expense bot), servers + shield (password vault),
  pin + map (field visits), task card + clock (time tracking), bubble + bell (reminders).
  See `examples/` - each file name says what it represents.
- Never use text, letters, logos, brand marks, or a copy of a third party's logo
  (for an integration, draw what the platform *does*, not its logo).
- If a stock Odoo app already uses the same metaphor (Expenses = $ + person, Project = tick),
  pick a different one so the two can be told apart.

## 2. Hard style rules

| Rule | Value |
|---|---|
| Canvas | `<svg width="50" height="50" viewBox="0 0 50 50">`, **transparent** background (Odoo draws the white tile) |
| Artwork bounds | roughly x 3-47, y 4-46; optically centred |
| Shapes | 2-4 simple geometric shapes: circles, rounded rects (rx 2-4), pills, quarter-circles, soft leaves/curves |
| Fills | flat solid colours only - no gradients, shadows, outlines, blur, opacity tricks |
| Overlap | where two shapes cross, draw the intersection as a **separate darker colour** (see pairs below) - this is the signature of the style |
| Detail | white (#fff) glyph details allowed: short rounded bars (h 3, rx 1.5), small circles, ticks, sparkles; stroke only with `stroke-linecap="round"` and width 2.4-3 |
| Colours | 2-3 palette colours + their overlap colour + white. Nothing else |
| Readability | must still read at 32 px; delete anything that doesn't |

### Palette (Odoo's)

| Name | Hex |
|---|---|
| teal | `#1AD3BB` |
| petrol (dark teal) | `#005E7A` |
| plum | `#985184` |
| sky | `#2EBCFA` |
| blue | `#088BF5` |
| navy | `#144496` |
| amber | `#FBB945` |
| orange | `#F97316` |
| coral | `#FC5B5B` |

### Overlap pairs (shape A + shape B -> intersection colour)

| A | B | Overlap |
|---|---|---|
| teal | plum | petrol |
| sky | plum | navy |
| amber | coral | orange |
| sky | teal | blue |
| sky (shape) | navy (fill level / liquid) | - (split, no third colour) |

Vary pairs across a set of apps so neighbouring icons don't all look the same.

## 3. Build the overlap with a clipPath (no geometry maths)

```svg
<svg width="50" height="50" viewBox="0 0 50 50" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <rect id="a" x="4" y="4" width="28" height="38" rx="4"/>   <!-- main object -->
    <circle id="b" cx="33" cy="32" r="13"/>                      <!-- modifier -->
    <clipPath id="ac"><use href="#a"/></clipPath>
  </defs>
  <use href="#a" fill="#1AD3BB"/>                       <!-- A -->
  <use href="#b" fill="#985184"/>                       <!-- B on top -->
  <use href="#b" fill="#005E7A" clip-path="url(#ac)"/>  <!-- B again, clipped to A = overlap -->
  <!-- white details last -->
</svg>
```

Draw white details last so they sit on top of every colour.

## 4. Render, check, compare

```bash
python3 scripts/icon_tool.py check  my_icon.svg           # style lint (palette, canvas, no gradients...)
python3 scripts/icon_tool.py render my_icon.svg -o icon.png  # 100x100 transparent PNG (Odoo's size)
python3 scripts/icon_tool.py preview my_icon.svg examples/map_pin.svg examples/task_timer.svg -o preview.png
python3 scripts/icon_tool.py compare old_icon.png my_icon.svg -o before_after.png   # before -> after tiles
```

`preview` draws the icons on white Odoo tiles at home-menu size and at 3x. **Look at the
preview image** next to stock-style examples before shipping; fix anything that looks heavier,
lighter, off-centre or busier than its neighbours. Renderers tried in order: rsvg-convert,
cairosvg, inkscape, headless chromium/chrome.

## 5. Install in the module

1. Save `static/description/icon.svg` (source) and `static/description/icon.png` (100x100 render).
   If the menu points to another file (e.g. `icon_v2.png`), overwrite that one too.
2. Root menu: `web_icon="<module>,static/description/icon.png"`.
3. Apply it: **upgrade the module** (`-u <module>`), which reloads `web_icon_data`.
4. Live hot-fix without upgrade (only if asked): set `ir.ui.menu.web_icon_data` to the base64 PNG,
   then **`env.registry.clear_all_caches(); env.registry.signal_changes(); env.cr.commit()`**.
   A separate `odoo-bin shell` does not notify running workers otherwise - the old icon stays
   until restart. Users then hard-reload (Ctrl+Shift+R).
5. Back up the old icon files first if the module is not under version control, and commit the
   new files to the module's repository so a reinstall doesn't bring the old icon back.

## 6. Done checklist

- [ ] One clear metaphor, no text/logos, distinct from stock apps
- [ ] `check` passes (50x50 viewBox, palette only, no gradients/filters/opacity)
- [ ] At least one overlap drawn in the darker pair colour
- [ ] Preview viewed next to examples at 70 px tile size
- [ ] icon.svg + 100x100 icon.png in `static/description/`, menu `web_icon` points to it
- [ ] Module upgraded (or cache signalled) and verified in the browser
