#!/usr/bin/env python3
"""Odoo app icon helper: check (style lint), render (100px PNG), preview (tiles next to examples).

Usage:
  icon_tool.py check   icon.svg [more.svg ...]
  icon_tool.py render  icon.svg -o icon.png [--size 100]
  icon_tool.py preview a.svg b.svg ... -o preview.png [--labels]
  icon_tool.py compare before1.svg after1.svg [before2.svg after2.svg ...] -o before_after.png
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

PALETTE = {"#1AD3BB", "#005E7A", "#985184", "#2EBCFA", "#088BF5", "#144496",
           "#FBB945", "#F97316", "#FC5B5B", "#FFFFFF", "#FFF"}
BANNED_TAGS = {"linearGradient", "radialGradient", "filter", "text", "image", "mask", "pattern"}


def _tag(el):
    return el.tag.split("}")[-1]


def check(path):
    errors, warns = [], []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [f"not valid XML: {e}"], []
    if root.get("viewBox", "").split() != ["0", "0", "50", "50"]:
        errors.append(f"viewBox must be '0 0 50 50' (got {root.get('viewBox')!r})")
    colours = set()
    for el in root.iter():
        t = _tag(el)
        if t in BANNED_TAGS:
            errors.append(f"<{t}> not allowed (flat colours only, no text/images)")
        for attr in ("opacity", "fill-opacity", "stroke-opacity", "filter"):
            if el.get(attr) not in (None, "1"):
                errors.append(f"{attr} not allowed on <{t}>")
        if el.get("style"):
            warns.append(f"inline style on <{t}> - prefer fill/stroke attributes")
        for attr in ("fill", "stroke"):
            v = el.get(attr)
            if v and v.lower() not in ("none",) and not v.startswith("url("):
                colours.add(v.upper())
        if t == "rect" and el.get("x") == "0" and el.get("y") == "0" and el.get("width") == "50":
            warns.append("full-canvas rect found - background must be transparent")
    off = sorted(c for c in colours if c not in PALETTE)
    if off:
        errors.append("colours outside the Odoo palette: " + ", ".join(off))
    non_white = {c for c in colours if c not in ("#FFF", "#FFFFFF")}
    if len(non_white) < 2:
        warns.append("only one colour - the style needs 2-3 colours plus an overlap colour")
    if len(non_white) > 5:
        warns.append(f"{len(non_white)} colours - keep it to 2-3 plus overlap")
    if "clip-path" not in open(path).read() and len(non_white) >= 2:
        warns.append("no clip-path found - is the darker overlap drawn?")
    return errors, warns


def _renderers():
    yield "rsvg", shutil.which("rsvg-convert")
    try:
        import cairosvg  # noqa: F401
        yield "cairosvg", True
    except ImportError:
        pass
    yield "inkscape", shutil.which("inkscape")
    for b in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"):
        if shutil.which(b):
            yield "chrome", shutil.which(b)
            break
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.exists(mac):
        yield "chrome", mac


def _chrome_shot(binary, html, out, w, h, transparent):
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "p.html")
        open(page, "w").write(html)
        cmd = [binary, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
               f"--screenshot={os.path.abspath(out)}", "file://" + page]
        if transparent:
            cmd.insert(2, "--default-background-color=00000000")
        subprocess.run(cmd, capture_output=True, timeout=60)
    return os.path.exists(out)


def render(svg, out, size=100):
    svg = os.path.abspath(svg)
    for name, tool in _renderers():
        if not tool:
            continue
        try:
            if name == "rsvg":
                subprocess.run([tool, "-w", str(size), "-h", str(size), svg, "-o", out], check=True)
            elif name == "cairosvg":
                import cairosvg
                cairosvg.svg2png(url=svg, write_to=out, output_width=size, output_height=size)
            elif name == "inkscape":
                subprocess.run([tool, svg, "-w", str(size), "-h", str(size), "-o", out], check=True, capture_output=True)
            else:
                html = f'<html><body style="margin:0;background:transparent"><img src="file://{svg}" width="{size}" height="{size}"></body></html>'
                _chrome_shot(tool, html, out, size, size, True)
            if os.path.exists(out):
                return name
        except Exception:
            continue
    sys.exit("No SVG renderer found: install librsvg (rsvg-convert), `pip install cairosvg`, inkscape or Chrome.")


def preview(svgs, out, labels=False):
    tool = next((t for n, t in _renderers() if n == "chrome" and t), None)
    if not tool:
        sys.exit("preview needs Chrome/Chromium; use `render` per icon instead.")
    def tiles(box, img):
        return "".join(
            f'<div class="t"><div class="b" style="width:{box}px;height:{box}px"><img src="file://{os.path.abspath(s)}" '
            f'style="width:{img}px;height:{img}px"></div>{os.path.splitext(os.path.basename(s))[0] if labels else ""}</div>' for s in svgs)
    css = ("<style>body{margin:0;background:#e9e6f0;font-family:sans-serif;padding:20px}.r{display:flex;flex-wrap:wrap;gap:22px;margin-bottom:24px}"
           ".t{text-align:center;font-size:12px;color:#333;max-width:190px}.b{background:#fff;border-radius:6px;"
           "box-shadow:0 1px 3px rgba(0,0,0,.15);display:flex;align-items:center;justify-content:center;margin:0 auto 6px}</style>")
    html = f"<html><body>{css}<div class='r'>{tiles(70, 52)}</div><div class='r'>{tiles(170, 126)}</div></body></html>"
    n = len(svgs)
    w = max(600, min(1800, n * 192 + 40))
    per_small, per_big = max(1, (w - 40 + 22) // 92), max(1, (w - 40 + 22) // 192)
    small_rows, big_rows = -(-n // per_small), -(-n // per_big)
    lab = 18 if labels else 0
    _chrome_shot(tool, html, out, w, 40 + small_rows * (92 + lab) + 24 + big_rows * (192 + lab) + 10, False)
    return out


def compare(paths, out):
    """Before -> after pairs on Odoo tiles, one pair per row."""
    tool = next((t for n, t in _renderers() if n == "chrome" and t), None)
    if not tool:
        sys.exit("compare needs Chrome/Chromium.")
    if len(paths) % 2:
        sys.exit("compare takes pairs: before after [before after ...]")
    tile = lambda p: (f'<div class="b"><img src="file://{os.path.abspath(p)}"></div>')
    pairs = [paths[i:i + 2] for i in range(0, len(paths), 2)]
    rows = "".join(f'<div class="p">{tile(b)}<div class="a">&#8594;</div>{tile(a)}</div>' for b, a in pairs)
    css = ("<style>body{margin:0;background:#e9e6f0;font-family:sans-serif;padding:24px}"
           ".h{display:flex;gap:0;font-size:15px;color:#555;font-weight:600;margin-bottom:12px}.h div{width:90px;text-align:center}.h .s{width:50px}"
           ".g{display:grid;grid-template-columns:repeat(3,auto);gap:20px 48px;justify-content:start}.p{display:flex;align-items:center}"
           ".a{width:50px;text-align:center;font-size:24px;color:#8a8399}.b{width:90px;height:90px;background:#fff;border-radius:8px;"
           "box-shadow:0 1px 3px rgba(0,0,0,.15);display:flex;align-items:center;justify-content:center}.b img{width:66px;height:66px}</style>")
    head = "".join('<div class="h"><div>Before</div><div class="s"></div><div>After</div></div>' for _ in range(min(3, len(pairs))))
    html = f"<html><body>{css}<div class='g'>{head}{rows}</div></body></html>"
    nrow = (len(pairs) + 2) // 3
    _chrome_shot(tool, html, out, 24 * 2 + min(3, len(pairs)) * 230 + 96, 80 + nrow * 110, False)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "render", "preview", "compare"])
    ap.add_argument("svgs", nargs="+")
    ap.add_argument("-o", "--out")
    ap.add_argument("--size", type=int, default=100)
    ap.add_argument("--labels", action="store_true", help="preview: show file names under tiles")
    a = ap.parse_args()
    if a.cmd == "check":
        bad = False
        for s in a.svgs:
            e, w = check(s)
            print(("FAIL " if e else "OK   ") + s)
            for x in e:
                print("  error:", x)
            for x in w:
                print("  warn: ", x)
            bad |= bool(e)
        sys.exit(1 if bad else 0)
    if a.cmd == "render":
        if len(a.svgs) == 1:
            out = a.out or os.path.splitext(a.svgs[0])[0] + ".png"
            print("rendered with", render(a.svgs[0], out, a.size), "->", out)
        else:
            for s in a.svgs:
                out = os.path.join(a.out or ".", os.path.splitext(os.path.basename(s))[0] + ".png")
                print("rendered", s, "->", out, "via", render(s, out, a.size))
        return
    if a.cmd == "compare":
        print("compare ->", compare(a.svgs, a.out or "before_after.png"))
        return
    print("preview ->", preview(a.svgs, a.out or "preview.png", a.labels))


if __name__ == "__main__":
    main()
