"""Motion QA gate, horizontal: how the graphics move in a rendered MP4 (1920x1080).

    python3 tools/motion_check.py renders/qa.mp4

Per "gfx" window of tools/layout.json (the graphics region = right half in split mode, whole frame in full mode):
  near-still %  frames where the graphics barely change. Target <= 15 % (notebook pages passed at 14 %); above it = "slideshow".
  hard stops    motion that dies within one frame away from a layout row. Fine for a fade-out or an impact, wrong for a halted move.
Exit 1 when near-still is above target.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

PROJ = json.loads(Path("project.json").read_text(encoding="utf-8"))
FPS, MODE = PROJ.get("fps", 25), PROJ.get("mode", "split")
STILL, TARGET_STILL = 0.2, 15.0
src = sys.argv[1] if len(sys.argv) > 1 else "renders/qa.mp4"
crop = "crop=iw/2:ih:iw/2:0," if MODE == "split" else ""        # scales with 1080p or 4K renders
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"{crop}scale=96:108,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, 108, 96).astype(np.float32)
d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))

rows = json.load(open("tools/layout.json"))["layout"] + [[len(a) / FPS, "end", None]]
cuts = [r[0] for r in rows]
near_cut = lambda t: min(abs(t - c) for c in cuts) < 2.5 / FPS
allseg = []
for (t, kind, _), (t2, *_r) in zip(rows, rows[1:]):
    if kind != "gfx":
        continue
    s, e = int(t * FPS) + (2 if MODE == "full" else int(1.0 * FPS)), int(t2 * FPS) - 1   # skip the slide itself
    seg = d[s:e]
    if len(seg) == 0:
        continue
    allseg += list(seg)
    still = float(np.mean(seg < STILL) * 100)
    stops = [round((s + k) / FPS, 2) for k in range(len(seg) - 1) if seg[k] > 1.0 and seg[k + 1] < 0.25 * seg[k] and not near_cut((s + k) / FPS)]
    print(f"[{t:6.2f}-{t2:6.2f}] near-still {still:4.0f}%  hard stops {stops}{'  <-- too still' if still > TARGET_STILL * 2 else ''}")
total = float(np.mean(np.array(allseg) < STILL) * 100) if allseg else 0.0
print(f"ALL graphics: near-still {total:.0f}% (target <= {TARGET_STILL:.0f}%)")
if total > TARGET_STILL:
    print("FAIL: add continuous motion (slow camera re-aim keys, settling tails) before review.")
    sys.exit(1)
print("PASS")
