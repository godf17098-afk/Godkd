"""Render desert-market noon effects with pixelfx, snapped to the game's 32-colour palette."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = ROOT.parent / "agent-sprite-forge" / "skills" / "generate2dsprite" / "scripts"
FX = SKILL / "fx_pixelfx.py"
PIXELFX = ROOT.parent / "pixelfx"
PAL = ROOT / "styles" / "finegrain" / "palette.json"

# Noon sun: warm clay -> honey -> pale cream (no neon).
RAMP = "#3b2a22,#8c623d,#d8be8e,#f0c98f,#ffe8a8,#fff6dc"

EFFECTS = [
    ("weather/god-rays", "noon-rays", "loop"),
    ("water/ripples", "cistern-ripples", "loop"),
    ("water/splash", "water-splash", "once"),
    ("critters/bird", "pigeon-flap", "loop"),
    ("holy/feather-burst", "feather-burst", "once"),
    ("holy/sunburst", "sun-glint", "loop"),
    ("status/haste", "sand-scuff", "once"),
]


def main():
    results = []
    for eid, label, kind in EFFECTS:
        out = ROOT / "fx" / label
        if out.exists():
            import shutil
            shutil.rmtree(out)
        cmd = [sys.executable, str(FX), "render", "--pixelfx", str(PIXELFX),
               "--id", eid, "--output-dir", str(out), "--ramp", RAMP,
               "--snap", str(PAL), "--alpha", "binary"]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0:
            print(label, "FAIL", (p.stdout.strip() or p.stderr.strip())[:400])
            return 1
        d = json.loads(p.stdout.strip())
        frames = sorted((out / "frames").glob("*.png"))
        results.append({"id": eid, "label": label, "kind": kind,
                        "frames": len(frames), "size": d.get("size") or d.get("frameSize"),
                        "qa": d.get("qa", {}).get("status")})
        print(label, "ok", len(frames), "frames", (d.get("qa") or {}).get("status"))
    (ROOT / "fx" / "manifest.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
