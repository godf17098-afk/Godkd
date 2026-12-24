"""Code-drawn game art for the desert water-rights market (no image model).

Writes portable pixel-art SVGs and renders them at 1x with codeart2d's svg_render.py.
All colours come from the single 32-colour noon palette in art/palette.json.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RENDER = ROOT.parent / "agent-sprite-forge" / "skills" / "codeart2d" / "scripts" / "svg_render.py"
ART = ROOT / "art"

PALETTE = {
    "sand": "#e8d3a8", "sand2": "#f3e4c2", "sand3": "#d8be8e",
    "plaza": "#dec89c", "plaza2": "#ead7b1", "clay_dark": "#c49a6c",
    "tile": "#d98d5c", "tile2": "#f0c98f", "tile3": "#a75f3e",
    "water": "#4f9fb8", "water2": "#9ad7e3", "deep_water": "#2d6f8a",
    "shade": "#b69268", "outline": "#3b2a22",
    "cloth": "#5c7fa3", "cloth2": "#e5b45b", "indigo": "#2f4d78",
    "linen": "#f2e6cf", "skin": "#d49b73", "hair": "#2b211c",
    "pigeon": "#fbf8ee", "copper": "#b96b3b", "jar": "#bf6f4b",
    "hatch": "#6d4c3b", "highlight": "#fff6dc", "wood": "#8a5a3c",
    "wood2": "#b38158", "palm": "#5b8a4a", "palm2": "#87b063",
    "date": "#9c5534", "dust": "#f7e8c8", "eye": "#1f1b18",
    "shadow": "#a8845c",
}

OUT = OUTLINE = PALETTE["outline"]


def r(x, y, w, h, c, stroke=None, sw=1, rx=0):
    s = f'<rect class="c-{c}" x="{x}" y="{y}" width="{w}" height="{h}"'
    if rx:
        s += f' rx="{rx}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


def p(pts, c, stroke=None, sw=1):
    s = f'<polygon class="c-{c}" points="{" ".join(f"{x},{y}" for x, y in pts)}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


def ln(x1, y1, x2, y2, c, sw=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"/>'


def c(cx, cy, rad, col, stroke=None, sw=1):
    s = f'<circle class="c-{col}" cx="{cx}" cy="{cy}" r="{rad}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges">\n' + "\n".join(body) + "\n</svg>")


def jar_at(s, x, y, scale=1):
    """Clay water jar, bottom-centred near (x, y)."""
    w, h = 8 * scale, 10 * scale
    s.append(r(x - w // 2, y - h, w, h, "jar", OUT))
    s.append(r(x - w // 2 + 1, y - h + 2, w - 2, 2, "tile2"))
    s.append(r(x - 2 * scale, y - h - 2 * scale, 4 * scale, 2 * scale, "jar", OUT))
    s.append(r(x - w // 2 + 1, y - h + 4, 2, h - 5, "tile2"))
    s.append(r(x + w // 2 - 3, y - h + 3, 1, h - 4, "tile3"))
    s.append(r(x - 2 * scale, y - h - 3 * scale, 4 * scale, 1, "water"))


def canopy(kind, c1, c2):
    """Shaded stall: braided camel-hair striped canopy, kiln-tile piers, low counter, jars."""
    s = []
    # ground shade cast to the south-east at noon (tight, short)
    s.append(p([(6, 32), (58, 32), (62, 38), (10, 38)], "shade"))
    # rear piers of striped kiln tile
    for x in (10, 50):
        s.append(r(x, 12, 5, 22, "tile", OUT))
        for k in range(0, 22, 5):
            s.append(r(x, 12 + k, 5, 2, "tile2" if (k // 5) % 2 else "tile3"))
    # low clay counter
    s.append(r(8, 26, 46, 8, "clay_dark", OUT))
    s.append(r(9, 26, 44, 2, "tile2"))
    for x in range(12, 52, 8):
        s.append(r(x, 29, 3, 4, "tile3"))
    # woven camel-hair canopy with striped bands and braided fringe
    s.append(p([(3, 12), (56, 12), (60, 20), (1, 20)], c1, OUT))
    for k in range(0, 56, 8):
        s.append(p([(4 + k, 12), (9 + k, 12), (11 + k, 20), (4 + k, 20)], c2))
    s.append(r(2, 19, 57, 2, "hatch", OUT))
    for k in range(3, 58, 5):
        s.append(r(k, 21, 2, 3, "cloth2"))
    # sunlit top highlight
    s.append(r(6, 10, 48, 2, "highlight"))
    # jars and copper ladle on counter
    jar_at(s, 18, 27)
    jar_at(s, 44, 27)
    s.append(r(30, 22, 2, 6, "copper"))
    s.append(c(31, 21, 3, "copper", OUT))
    if kind == "b":
        s.append(r(24, 23, 8, 3, "linen", OUT))
        s.append(r(35, 23, 6, 3, "tile3", OUT))
    return svg(64, 40, s)


def loft():
    """Pigeon loft tower of striped kiln tile, with white pigeons on the ledge."""
    s = []
    s.append(p([(4, 44), (28, 44), (32, 48), (8, 48)], "shade"))
    s.append(r(7, 14, 18, 30, "tile", OUT))
    for k in range(0, 30, 6):
        s.append(r(7, 14 + k, 18, 3, "tile2" if (k // 6) % 2 else "tile3"))
    s.append(r(4, 10, 24, 5, "tile2", OUT))
    s.append(r(6, 8, 20, 2, "highlight"))
    s.append(r(12, 24, 8, 10, "hatch", OUT))
    s.append(r(13, 25, 6, 8, "outline"))
    for x in (13, 17):
        s.append(r(x, 27, 2, 4, "wood2"))
    s.append(r(9, 36, 14, 3, "wood", OUT))
    # perched white pigeons
    for px, py in ((6, 8), (24, 7)):
        s.append(c(px, py, 3, "pigeon", OUT))
        s.append(p([(px + 2, py - 1), (px + 6, py), (px + 2, py + 2)], "pigeon", OUT))
        s.append(r(px + 1, py + 1, 1, 2, "copper"))
        s.append(r(px + 2, py - 1, 1, 1, "eye"))
    return svg(36, 50, s)


def claim_post():
    """Notched clay claim post with a copper water-rights tag."""
    s = []
    s.append(r(1, 20, 12, 3, "shade"))
    s.append(r(3, 3, 7, 19, "jar", OUT))
    s.append(r(4, 4, 2, 17, "tile2"))
    for k in range(6, 20, 4):
        s.append(r(4, k, 5, 1, "highlight"))
    s.append(r(2, 2, 9, 3, "tile3", OUT))
    s.append(r(10, 8, 5, 6, "copper", OUT))
    s.append(r(11, 10, 3, 1, "highlight"))
    return svg(18, 24, s)


def jar_prop():
    s = []
    s.append(r(1, 16, 12, 3, "shade"))
    jar_at(s, 7, 18)
    return svg(16, 20, s)


def basket():
    s = []
    s.append(r(1, 12, 14, 3, "shade"))
    s.append(r(3, 5, 12, 9, "wood2", OUT))
    for k in range(5, 14, 3):
        s.append(r(4, k, 10, 1, "hatch"))
    s.append(r(4, 3, 10, 3, "tile2", OUT))
    s.append(c(7, 4, 2, "date"))
    s.append(c(11, 4, 2, "tile3"))
    return svg(18, 17, s)


def palm():
    s = []
    s.append(p([(4, 44), (18, 44), (22, 48), (8, 48)], "shade"))
    s.append(r(9, 20, 4, 25, "wood", OUT))
    for k in range(21, 44, 4):
        s.append(r(9, k, 4, 1, "hatch"))
    # fronds radiating from (11, 20)
    fronds = [
        [(11, 20), (3, 16), (0, 19), (7, 20)],
        [(11, 20), (4, 10), (1, 12), (8, 18)],
        [(11, 20), (11, 8), (14, 8), (13, 18)],
        [(11, 20), (18, 10), (21, 13), (14, 19)],
        [(11, 20), (21, 17), (22, 21), (14, 21)],
        [(11, 20), (17, 24), (20, 27), (13, 23)],
        [(11, 20), (5, 25), (2, 27), (9, 23)],
    ]
    for i, pts in enumerate(fronds):
        s.append(p(pts, "palm" if i % 2 else "palm2", OUT))
    s.append(c(10, 20, 2, "date"))
    s.append(c(13, 21, 2, "date"))
    return svg(24, 50, s)


def rug():
    s = []
    s.append(r(1, 3, 34, 18, "tile3", OUT))
    s.append(r(3, 5, 30, 14, "cloth2"))
    for k in range(5, 33, 6):
        s.append(r(k, 5, 3, 14, "tile"))
    s.append(r(3, 9, 30, 2, "indigo"))
    s.append(r(3, 15, 30, 2, "indigo"))
    for k in range(6, 33, 6):
        s.append(p([(k + 1, 9), (k + 3, 12), (k + 1, 15), (k - 1, 12)], "linen"))
    return svg(36, 24, s)


def npc(robe, accent, ladle=False, argue=False):
    """Top-down-onnoon merchant: visible noon shadow, arms, robe, head hair."""
    s = []
    s.append(p([(4, 32), (18, 32), (20, 35), (6, 35)], "shade"))
    # legs
    s.append(r(7, 27, 3, 5, "hair"))
    s.append(r(12, 27, 3, 5, "hair"))
    # robe
    s.append(p([(7, 12), (15, 12), (18, 28), (4, 28)], robe, OUT))
    s.append(r(7, 12, 8, 4, accent))
    s.append(r(5, 21, 12, 2, "copper"))
    # arms (one raised if arguing)
    if argue:
        s.append(r(16, 14, 5, 3, robe, OUT))
        s.append(c(21, 15, 2, "skin", OUT))
    else:
        s.append(r(16, 16, 4, 3, robe, OUT))
        s.append(c(19, 19, 2, "skin", OUT))
    s.append(r(4, 16, 4, 3, robe, OUT))
    s.append(c(4, 19, 2, "skin", OUT))
    # head + turban / close hair
    s.append(c(11, 8, 5, "skin", OUT))
    s.append(r(6, 3, 10, 4, "linen", OUT))
    s.append(r(7, 2, 8, 2, accent, OUT))
    s.append(r(8, 8, 1, 1, "eye"))
    s.append(r(13, 8, 1, 1, "eye"))
    if ladle:
        s.append(r(20, 12, 2, 10, "copper"))
        s.append(c(21, 11, 3, "copper", OUT))
    return svg(26, 36, s)


def hero(facing, step):
    """Hero: slim pigeon trainer, indigo coat over pale linen, woven belt, white pigeon on left shoulder.

    Visible height 33 px (inside the codeart2d <=48 px envelope). facing: front/back/left/right.
    """
    s = []
    s.append(p([(6, 32), (18, 32), (20, 35), (8, 35)], "shade"))
    swing = (2, -2, 2)[step % 3]
    # legs with clear value contrast
    s.append(r(8 + swing, 26, 3, 6, "hair"))
    s.append(r(13 - swing, 26, 3, 6, "hatch"))
    # pale linen tunic
    s.append(r(7, 12, 10, 16, "linen", OUT))
    # indigo short coat (front/back/side variations)
    if facing in ("front", "back"):
        s.append(r(6, 12, 12, 12, "indigo", OUT))
        if facing == "front":
            s.append(r(11, 12, 2, 12, "linen"))
            s.append(r(10, 12, 1, 12, "tile2"))
        else:
            s.append(r(8, 14, 8, 1, "cloth"))
            s.append(r(8, 17, 8, 1, "cloth"))
    else:
        s.append(r(7 if facing == "left" else 9, 12, 8, 12, "indigo", OUT))
    # woven camel-hair belt
    s.append(r(7, 23, 10, 2, "copper"))
    s.append(r(9, 23, 2, 2, "cloth2"))
    s.append(r(13, 23, 2, 2, "cloth2"))
    # arms
    if facing == "right":
        s.append(r(15, 15, 3, 8, "indigo", OUT))
        s.append(c(16, 23, 2, "skin", OUT))
        s.append(r(7, 15, 3, 7, "indigo", OUT))
    elif facing == "left":
        s.append(r(4, 15, 3, 8, "indigo", OUT))
        s.append(c(5, 23, 2, "skin", OUT))
        s.append(r(14, 15, 3, 7, "indigo", OUT))
    else:
        s.append(r(4, 15, 3, 8, "indigo", OUT))
        s.append(c(5, 23, 2, "skin", OUT))
        s.append(r(17, 15, 3, 8, "indigo", OUT))
        s.append(c(18, 23, 2, "skin", OUT))
    # head + close-cropped dark hair
    s.append(c(12, 8, 5, "skin", OUT))
    if facing == "back":
        s.append(r(7, 3, 10, 7, "hair", OUT))
        s.append(r(8, 4, 8, 2, "hatch"))
    else:
        s.append(r(7, 2, 10, 5, "hair", OUT))
        s.append(r(8, 1, 8, 2, "hair"))
        ey = 8 + (0 if step == 1 else 0)
        if facing == "front":
            s.append(r(10, ey, 1, 1, "eye"))
            s.append(r(14, ey, 1, 1, "eye"))
        elif facing == "left":
            s.append(r(9, ey, 1, 1, "eye"))
        elif facing == "right":
            s.append(r(15, ey, 1, 1, "eye"))
    # white pigeon on LEFT shoulder (viewer's right when facing front)
    if facing == "front":
        px, py = 20, 12
    elif facing == "back":
        px, py = 4, 12
    elif facing == "right":
        px, py = 12, 11
    else:
        px, py = 12, 11
    s.append(c(px, py, 3, "pigeon", OUT))
    s.append(p([(px + 2, py - 1), (px + 5, py + 1), (px + 2, py + 2)], "pigeon", OUT))
    s.append(r(px + 2, py - 2, 2, 1, "highlight"))
    s.append(r(px + 1, py + 1, 1, 2, "copper"))
    s.append(r(px + 3, py - 1, 1, 1, "eye"))
    return svg(26, 36, s)


def ground():
    """Full 512x384 code-drawn ground, matching the layout's terrain shapes exactly."""
    W, H = 512, 384
    s = [r(0, 0, W, H, "sand")]
    # sand drifts & noon highlights at edges
    for x, y, w, h in [(0, 0, 96, 48), (416, 0, 96, 48), (0, 336, 96, 48), (416, 336, 96, 48)]:
        s.append(r(x, y, w, h, "sand2"))
    for x, y, w, h in [(104, 0, 304, 32), (104, 352, 304, 32), (0, 96, 24, 192), (488, 96, 24, 192)]:
        s.append(r(x, y, w, h, "sand3"))
    # plaza ellipse center (16,12) radius (13,9) in vertex coords -> world (256,192) r (208,144)
    s.append(f'<ellipse class="c-plaza" cx="256" cy="192" rx="208" ry="144"/>')
    s.append(f'<ellipse class="c-plaza2" cx="256" cy="192" rx="192" ry="128"/>')
    # trodden radial roads (west y192, east y192, north x256, south x256)
    s.append(r(0, 176, 192, 32, "plaza"))
    s.append(r(320, 176, 192, 32, "plaza"))
    s.append(r(240, 0, 32, 96, "plaza"))
    s.append(r(240, 288, 32, 96, "plaza"))
    # kiln-tile ring walkway rect [12,8,20,16] -> world 192..320, 128..256
    s.append(r(192, 128, 128, 128, "tile3", OUT))
    s.append(r(194, 130, 124, 124, "tile"))
    for x in range(196, 316, 12):
        s.append(r(x, 132, 6, 6, "tile2"))
        s.append(r(x + 4, 244, 6, 8, "tile3"))
    for y in range(136, 248, 12):
        s.append(r(196, y, 6, 5, "tile2"))
        s.append(r(310, y + 5, 6, 5, "tile3"))
    # cistern water solid (merged vertex squares) -> world 200..312, 136..248
    s.append(r(200, 136, 112, 112, "deep_water", OUT))
    s.append(r(208, 144, 96, 96, "water"))
    for y in range(150, 236, 14):
        for x in (214 + (y * 7) % 26, 248 + (y * 3) % 22, 278 + (y * 5) % 18):
            s.append(r(x, y, 10, 2, "water2"))
    # shade strips under the four canopies (short noon shadows)
    for x, y in ((78, 126), (386, 126), (78, 296), (386, 296)):
        s.append(p([(x, y), (x + 48, y), (x + 54, y + 10), (x + 6, y + 10)], "shade"))
    # fine sand grain (32-colour, deterministic)
    for i in range(520):
        x = 4 + (i * 137) % 504
        y = 4 + (i * 79) % 376
        if 192 <= x < 320 and 128 <= y < 256:
            continue
        s.append(r(x, y, 1, 1, "sand3" if i % 3 else "sand2"))
    return svg(W, H, s)


ASSETS = {
    "canopy_a": (64, 40, lambda: canopy("a", "cloth", "cloth2")),
    "canopy_b": (64, 40, lambda: canopy("b", "cloth2", "cloth")),
    "loft": (36, 50, loft),
    "claim_post": (18, 24, claim_post),
    "jar": (16, 20, jar_prop),
    "basket": (18, 17, basket),
    "palm": (24, 50, palm),
    "rug": (36, 24, rug),
    "merchant_blue": (26, 36, lambda: npc("indigo", "cloth2", argue=True)),
    "merchant_red": (26, 36, lambda: npc("jar", "linen", argue=True)),
    "boy_ladle": (26, 36, lambda: npc("cloth2", "tile3", ladle=True)),
    "merchant_green": (26, 36, lambda: npc("palm", "tile2")),
}


def render_svg(svg_text, out_png):
    tmp = out_png.parent / (out_png.stem + ".svg")
    tmp.write_text(svg_text, encoding="utf-8")
    out = out_png.parent / ("render_" + out_png.stem)
    if out.exists():
        shutil.rmtree(out)
    cmd = [sys.executable, str(RENDER), "render", "--svg", str(tmp),
           "--palette", str(ART / "palette.json"),
           "--output-dir", str(out), "--crisp", "--strict-qc"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        print("FAIL", tmp, (p.stdout.strip() or p.stderr.strip())[:300])
        return False
    src = out / "base" / (out_png.stem + ".png")
    shutil.copyfile(src, out_png)
    shutil.rmtree(out)
    tmp.unlink()
    return True


def main():
    (ART / "props").mkdir(parents=True, exist_ok=True)
    (ART / "hero").mkdir(parents=True, exist_ok=True)
    (ART / "palette.json").write_text(json.dumps({"colors": PALETTE}, indent=2), encoding="utf-8")
    # ground
    if not render_svg(ground(), ART / "ground.png"):
        return 1
    print("ground ok")
    # props
    for name, (_, _, build) in ASSETS.items():
        if not render_svg(build(), ART / "props" / (name + ".png")):
            return 1
        print("prop", name, "ok")
    # hero: 4 facings x 3 walk steps
    for facing in ("front", "back", "left", "right"):
        for step in range(3):
            name = f"hero_{facing}_{step}"
            if not render_svg(hero(facing, step), ART / "hero" / (name + ".png")):
                return 1
        print("hero", facing, "ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
