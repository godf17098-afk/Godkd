"""Generate the four style samples through route_media.py, then lay them side by side."""
import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT.parent / "agent-sprite-forge" / "skills"
ROUTE = SKILLS / "generate2dmedia" / "scripts" / "route_media.py"
WORDS = SKILLS / "generate2dmap" / "scripts" / "scene_words.py"
NAMES = ["finegrain", "woodentoys", "inkline", "chalk"]


def one(name):
    out = ROOT / "look" / name
    if out.exists():
        return {"name": name, "status": "exists"}
    cmd = [
        sys.executable, str(ROUTE), "image",
        "--prompt-file", str(ROOT / "look" / f"{name}.txt"),
        "--size", "1536x1024",
        "--out-dir", str(out),
        "--purpose", "style sample: desert water-rights market at noon",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return {"name": name, "code": p.returncode, "out": p.stdout.strip(), "err": p.stderr.strip()}


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(one, NAMES))
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    if any(r.get("code") not in (None, 0) for r in results):
        return 1
    pictures = []
    for name in NAMES:
        folder = ROOT / "look" / name
        gen = next(iter(sorted(folder.glob("generated.*"))), None)
        if gen is None:
            print(json.dumps({"error": f"no generated image in {folder}"}))
            return 1
        pictures += ["--picture", f"{name}={gen}"]
    lay = [sys.executable, str(WORDS), "lay", "--hero", "224", "--wide", "768",
           "--output", str(ROOT / "look" / "side_by_side.png")] + pictures
    p = subprocess.run(lay, capture_output=True, text=True)
    print(p.stdout.strip() or p.stderr.strip())
    return p.returncode


if __name__ == "__main__":
    raise SystemExit(main())
