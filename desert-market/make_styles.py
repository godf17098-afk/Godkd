"""Four code-drawn manners of one desert water-rights market at noon.

No image model is used: every SVG is written from shapes and palette classes,
then rendered through codeart2d's svg_render.py --crisp --strict-qc.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT.parent / "agent-sprite-forge" / "skills"
RENDER = SKILLS / "codeart2d" / "scripts" / "svg_render.py"

W, H = 384, 256

PALETTES = {
    "finegrain": {
        "sand": "#e8d3a8", "sand2": "#f3e4c2", "sand3": "#d8be8e", "plaza": "#dec89c",
        "tile": "#d98d5c", "tile2": "#f0c98f", "tile3": "#a75f3e", "water": "#4f9fb8",
        "water2": "#9ad7e3", "shade": "#b69268", "outline": "#3b2a22",
        "cloth": "#5c7fa3", "cloth2": "#e5b45b", "indigo": "#2f4d78", "linen": "#f2e6cf",
        "skin": "#d49b73", "hair": "#2b211c", "pigeon": "#fbf8ee", "copper": "#b96b3b",
        "jar": "#bf6f4b", "hatch": "#6d4c3b", "highlight": "#fff6dc",
    },
    "linocut": {
        "sand": "#f4ead5", "sand2": "#f4ead5", "sand3": "#d8c6a4", "plaza": "#ede0c4",
        "tile": "#c9553a", "tile2": "#f4ead5", "tile3": "#8e3829", "water": "#2b7b7a",
        "water2": "#f4ead5", "shade": "#c9b694", "outline": "#1b1714",
        "cloth": "#1b1714", "cloth2": "#c9553a", "indigo": "#1b1714", "linen": "#f4ead5",
        "skin": "#f4ead5", "hair": "#1b1714", "pigeon": "#f4ead5", "copper": "#c9553a",
        "jar": "#c9553a", "hatch": "#1b1714", "highlight": "#f4ead5",
    },
    "woodentoys": {
        "sand": "#f2c76a", "sand2": "#ffdc8a", "sand3": "#dba34a", "plaza": "#efb856",
        "tile": "#2ca6a4", "tile2": "#ffd166", "tile3": "#1c7a7c", "water": "#35b7d6",
        "water2": "#9ce6f5", "shade": "#c98b3e", "outline": "#4a2c1a",
        "cloth": "#e85d4a", "cloth2": "#ffd166", "indigo": "#2e5b9a", "linen": "#fff4d8",
        "skin": "#f0b48c", "hair": "#4a2c1a", "pigeon": "#fffdf5", "copper": "#d97b3c",
        "jar": "#e85d4a", "hatch": "#4a2c1a", "highlight": "#fffbe8",
    },
    "chalk": {
        "sand": "#e8d5b0", "sand2": "#f2e4c6", "sand3": "#d6be96", "plaza": "#e0caa6",
        "tile": "#c98f7a", "tile2": "#e5c1ab", "tile3": "#a67160", "water": "#8db6b5",
        "water2": "#c2d8d4", "shade": "#c7ac8e", "outline": "#8c7361",
        "cloth": "#c48d8a", "cloth2": "#e8c9b6", "indigo": "#6b7f9e", "linen": "#f4ebd9",
        "skin": "#d9ae95", "hair": "#7a6456", "pigeon": "#faf4e8", "copper": "#c08a67",
        "jar": "#c78f7c", "hatch": "#9e8570", "highlight": "#faf2de",
    },
}

MANNERS = {
    "finegrain": "32-colour crisp pixel art, one-cell warm outlines on figures and doorways, gentle four-step shading, detailed stalls, pale sand / lapis / saffron",
    "linocut": "three-ink linocut, black carved seams and cut notches, bare warm paper for sunlit ground, terracotta and teal ink, diagonal hatch marks",
    "woodentoys": "painted wooden toys, chunky rounded forms with thick dark-brown edges, glossy mustard / turquoise / coral / cream, bright highlights",
    "chalk": "chalk pastel on sand-coloured board, no lines, crumbly dusty edges and stippled chalk grain, pale gold / faded rose / dusty turquoise",
}


def _box(x, y, w, h, a, b=0, stroke=None, sw=1):
    if isinstance(a, (int, float)):
        r, c = a, b
    else:
        c, r = a, b
    s = f'<rect class="c-{c}" x="{x}" y="{y}" width="{w}" height="{h}"'
    if r:
        s += f' rx="{r}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


rect = rrect = _box


def poly(pts, c, stroke=None, sw=1):
    s = f'<polygon class="c-{c}" points="{" ".join(f"{x},{y}" for x, y in pts)}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


def line(x1, y1, x2, y2, c, sw=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"/>'


def circ(cx, cy, r, c, stroke=None, sw=1):
    s = f'<circle class="c-{c}" cx="{cx}" cy="{cy}" r="{r}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


def scene(name):
    p = PALETTES[name]
    out = p["outline"]
    hatch = p["hatch"]
    thick = 2 if name == "woodentoys" else 1
    box = rrect if name in ("woodentoys", "chalk") else rect
    rad = 3 if name == "woodentoys" else 1
    edged = name != "chalk"
    line_on = (lambda c: line(*c, out, thick)) if edged else (lambda c: "")
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">']

    # --- ground: bleached yellow clay, trodden square around cistern
    s.append(rect(0, 0, W, H, "sand"))
    s.append(box(28, 24, 328, 208, rad, "plaza"))
    # subtle lighter ground patches
    for x, y, w, h in [(10, 12, 46, 22), (330, 18, 44, 30), (8, 210, 40, 34), (340, 208, 36, 36)]:
        s.append(box(x, y, w, h, rad, "sand2"))

    # style-specific ground texture
    if name == "finegrain":
        for i in range(110):
            x = 7 + (i * 97) % 370
            y = 9 + (i * 61) % 238
            s.append(rect(x, y, 1, 1, "sand3" if i % 3 else "sand2"))
    elif name == "linocut":
        for i in range(36):
            x = 12 + (i * 83) % 356
            y = 12 + (i * 53) % 232
            s.append(line(x, y, x + 5, y - 2, hatch, 1))
    elif name == "chalk":
        for i in range(180):
            x = 6 + (i * 79) % 372
            y = 6 + (i * 47) % 244
            s.append(rect(x, y, 2 if i % 5 == 0 else 1, 1, "sand3" if i % 2 else "sand2"))
    else:
        for i in range(24):
            x = 12 + (i * 89) % 356
            y = 14 + (i * 67) % 230
            s.append(circ(x, y, 2, "sand2"))

    # --- noon cast shade strips under canopies (drawn before props)
    s.append(rect(44, 74, 84, 14, "shade"))
    s.append(rect(256, 70, 82, 14, "shade"))
    s.append(rect(130, 204, 118, 12, "shade"))

    # --- two shade canopies with striped kiln-tile piers (top row)
    for cx, cy, c1, c2 in [(46, 56, "cloth", "cloth2"), (258, 52, "cloth2", "cloth")]:
        # piers
        for dx in (0, 72):
            s.append(box(cx + dx, cy + 6, 8, 20, rad, "tile", out if edged else None, thick))
        # canopy top with stripes
        s.append(box(cx - 4, cy - 8, 88, 20, rad, c1, out if edged else None, thick))
        for k in range(0, 88, 10):
            s.append(rect(cx - 4 + k, cy - 8, 5, 20, c2))
        if name == "linocut":
            for k in range(0, 80, 8):
                s.append(line(cx + k, cy - 5, cx + k + 4, cy + 9, out, 1))
        if name == "woodentoys":
            s.append(rect(cx, cy - 5, 72, 3, "highlight"))
        if name == "chalk":
            for k in range(30):
                s.append(rect(cx + (k * 29) % 84, cy - 6 + (k * 7) % 16, 2, 1, "hatch"))

    # --- shallow walled cistern of striped kiln tile
    s.append(box(120, 92, 146, 96, rad, "tile", out if edged else None, thick))
    for x in range(122, 264, 12):
        s.append(rect(x, 94, 5, 8, "tile2"))
        s.append(rect(x + 6, 178, 5, 8, "tile3"))
    s.append(box(130, 102, 126, 76, rad, "water", out if edged else None, thick))
    # water glints / ripples
    for y in (110, 122, 140, 156, 168):
        for x in (138 + (y * 7) % 30, 182 + (y * 3) % 20, 222 + (y * 5) % 18):
            s.append(rect(x, y, 12 if name != "linocut" else 8, 2, "water2"))
    if name == "linocut":
        for y in range(106, 176, 10):
            s.append(line(134, y, 152, y, out, 1))
            s.append(line(204, y + 4, 220, y + 4, out, 1))
    # notched clay claim-posts around cistern
    for x, y in [(110, 98), (110, 168), (268, 98), (268, 168)]:
        s.append(box(x, y, 8, 18, rad, "jar", out if edged else None, thick))
        for notch in range(3):
            s.append(rect(x + 1, y + 3 + notch * 4, 5, 1, "highlight"))

    # --- two small pigeon loft towers of kiln tile
    for lx, ly in [(304, 96), (24, 148)]:
        s.append(box(lx, ly, 34, 38, rad, "tile", out if edged else None, thick))
        s.append(box(lx - 3, ly - 6, 40, 10, rad, "tile2", out if edged else None, thick))
        for k in range(0, 34, 8):
            s.append(rect(lx + k, ly + 2, 4, 34, "tile3"))
        s.append(box(lx + 9, ly + 16, 16, 14, rad, "outline" if name == "linocut" else "tile3"))
        # perched white pigeons
        s.append(circ(lx + 8, ly - 10, 4, "pigeon", out if edged else None, 1))
        s.append(rect(lx + 5, ly - 8, 2, 3, "copper"))

    # --- lower stall with woven hair-fibre canopy + clay water jars
    s.append(box(126, 186, 114, 18, rad, "cloth", out if edged else None, thick))
    for k in range(0, 114, 12):
        s.append(rect(126 + k, 186, 6, 18, "cloth2"))
    s.append(box(132, 204, 102, 12, rad, "jar", out if edged else None, thick))
    for jx, jy, jr in [(138, 222, 6), (154, 224, 5), (216, 222, 7), (230, 223, 5)]:
        s.append(circ(jx, jy, jr, "jar", out if edged else None, thick))
        s.append(rect(jx - 2, jy - jr - 2, 4, 3, "jar"))
        if name == "woodentoys":
            s.append(circ(jx - 2, jy - 2, 2, "highlight"))

    # --- stall keeper and boy with copper ladle
    def person(px, py, coat, has_ladle=False):
        # shadow
        s.append(rect(px - 6, py + 18, 14, 3, "shade"))
        s.append(box(px - 4, py + 6, 10, 13, rad, coat, out if edged else None, thick))
        s.append(circ(px + 1, py + 3, 5, "skin", out if edged else None, thick))
        s.append(rect(px - 4, py - 2, 10, 3, "hair"))
        if has_ladle:
            s.append(rect(px + 7, py + 6, 2, 13, "copper"))
            s.append(circ(px + 8, py + 4, 3, "copper", out if edged else None, 1))

    person(78, 134, "jar")
    person(282, 136, "cloth", True)

    # --- hero: slim young pigeon trainer, indigo coat, pale tunic, white pigeon on left shoulder
    hx, hy = 178, 138
    s.append(rect(hx - 8, hy + 46, 18, 4, "shade"))
    # legs
    s.append(rect(hx - 4, hy + 34, 3, 13, "hair"))
    s.append(rect(hx + 2, hy + 34, 3, 13, "hair"))
    # pale tunic + indigo short coat
    s.append(box(hx - 7, hy + 12, 15, 24, rad, "linen", out if edged else None, thick))
    s.append(box(hx - 8, hy + 14, 17, 14, rad, "indigo", out if edged else None, thick))
    s.append(rect(hx - 8, hy + 27, 17, 3, "copper"))  # woven belt
    # head + close-cropped dark hair
    s.append(circ(hx, hy + 7, 6, "skin", out if edged else None, thick))
    s.append(box(hx - 6, hy, 12, 5, rad, "hair", out if edged else None, thick))
    # white pigeon perched on left shoulder (viewer's right)
    s.append(circ(hx + 10, hy + 11, 4, "pigeon", out if edged else None, 1))
    s.append(poly([(hx + 13, hy + 10), (hx + 18, hy + 12), (hx + 13, hy + 13)], "pigeon", out if edged else None, 1))
    s.append(rect(hx + 11, hy + 14, 1, 3, "copper"))
    if name == "finegrain":
        s.append(rect(hx - 6, hy + 16, 2, 10, "highlight"))
        s.append(rect(hx + 6, hy + 15, 2, 10, "outline"))
    elif name == "woodentoys":
        s.append(circ(hx - 3, hy + 17, 2, "highlight"))
        s.append(circ(hx + 8, hy + 9, 1, "highlight"))
    elif name == "linocut":
        for k in range(3):
            s.append(line(hx - 6, hy + 18 + k * 3, hx - 2, hy + 16 + k * 3, out, 1))

    # two or three white pigeons in flight / on ground
    for px, py in [(224, 62), (100, 70), (68, 212)]:
        s.append(circ(px, py, 3, "pigeon", out if edged else None, 1))
        s.append(poly([(px - 7, py - 3), (px - 2, py - 1), (px - 5, py + 2)], "pigeon", out if edged else None, 1))
        s.append(poly([(px + 7, py - 3), (px + 2, py - 1), (px + 5, py + 2)], "pigeon", out if edged else None, 1))

    s.append("</svg>")
    return "\n".join(s)


def main():
    for name in PALETTES:
        folder = ROOT / "styles" / name
        folder.mkdir(parents=True, exist_ok=True)
        svg = folder / "sample.svg"
        svg.write_text(scene(name), encoding="utf-8")
        pal = folder / "palette.json"
        pal.write_text('{"colors": ' + __import__("json").dumps(PALETTES[name], indent=2) + '}', encoding="utf-8")
        out = folder / "render"
        if out.exists():
            import shutil
            shutil.rmtree(out)
        cmd = [sys.executable, str(RENDER), "render", "--svg", str(svg),
               "--palette", str(pal), "--output-dir", str(out), "--crisp", "--zoom", "3", "--strict-qc"]
        p = subprocess.run(cmd, capture_output=True, text=True)
        print(name, p.returncode, (p.stdout.strip() or p.stderr.strip())[:300])
        if p.returncode != 0:
            return p.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
