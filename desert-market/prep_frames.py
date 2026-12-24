"""Cut out the 6 supplied walk frames and size them for the desert-market game canvas."""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
PICS = ROOT / "pictures"
ORIG = PICS / "original"
ORIG.mkdir(parents=True, exist_ok=True)

NAMES = [
    "frame_1_start_contact.png",
    "frame_2_down.png",
    "frame_3_passing.png",
    "frame_4_contact.png",
    "frame_5_down.png",
    "frame_6_passing.png",
]
BG = np.array([239, 238, 233])
HERO_H = 66  # logical px in the 512x384 game world


def cutout(path, height=HERO_H):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    # Global colour key against the slightly textured off-white studio background.
    alpha = np.where(np.max(np.abs(a - BG), axis=2) <= 18, 0, 255).astype(np.uint8)
    rgba = np.dstack([a.astype(np.uint8), alpha])
    out = Image.fromarray(rgba, "RGBA")
    # Crop to the figure's bounding box so all 6 frames share a stable ground line.
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    # Scale to the same visible height across frames (keeps feet planted).
    w = max(1, round(out.width * height / out.height))
    return out.resize((w, height), Image.Resampling.LANCZOS)


def main():
    sizes = []
    for name in NAMES:
        src = PICS / name
        if not src.exists():
            raise SystemExit(f"missing {src}")
        backup = ORIG / name
        if not backup.exists():
            shutil.copyfile(src, backup)
        out = cutout(backup)
        out.save(src, optimize=True)
        sizes.append(out.size)
        print(name, out.size)
    # Normalise width to the widest frame so the anchor is consistent.
    maxw = max(w for w, _ in sizes)
    for name in NAMES:
        src = PICS / name
        im = Image.open(src).convert("RGBA")
        if im.width < maxw:
            canvas = Image.new("RGBA", (maxw, im.height), (0, 0, 0, 0))
            canvas.paste(im, ((maxw - im.width) // 2, 0))
            canvas.save(src, optimize=True)
    print("normalised width", maxw)


if __name__ == "__main__":
    main()
