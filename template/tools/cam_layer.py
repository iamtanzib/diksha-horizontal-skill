"""4K final: the sharp 4K camera laid under a graphics-only alpha layer (HyperFrames decodes <video> at CSS size = 1080p and upscales it,
which looked pixelated next to the 4K clips - Notebook Page 4 v4). Generalized from Notebook Pages 2/6.

It mirrors the stage block of tools/index.src.html exactly: the slide spring from tools/layout.json rows, FRAMING + SLIDE parsed from the
page source, hard framing switch on each angle row, black frames from assets/black.json replaced like the proxy. Frames whose camera pose
is constant become one trimmed segment; moving frames (slides) and black frames are rendered one by one. Output = raw size (4K).

Usage (project root):
  /usr/bin/python3 tools/cam_layer.py ALPHA_MOV OUT_MP4 [--work DIR]      # the composite (voice = assets/voice.wav)
  /usr/bin/python3 tools/cam_layer.py --check PREVIEW_1080P OUT_MP4      # sync test: best frame shift must be 0
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import ASSETS, FPS, PROJECT, input_path  # noqa: E402

SRC = Path("tools/index.src.html").read_text(encoding="utf-8")
lit = lambda name: json.loads(re.search(rf"const {name} = (\{{.*?\}});", SRC).group(1))
FRAMING, SLIDE = lit("FRAMING"), lit("SLIDE")
MODE = "full" if PROJECT.get("mode") == "full" else "split"
ROWS = json.loads(Path("tools/layout.json").read_text(encoding="utf-8"))["layout"]
D = json.loads((ASSETS / "words.json").read_text(encoding="utf-8"))["duration"]
N = round(D * FPS)
T = lambda t: round(t * FPS) / FPS

KEYS = [[0, ROWS[0][1] == "gfx" and 1 or 0, SLIDE["win"]]]
for (t, k, _a), prev in zip(ROWS[1:], ROWS):
    if k != prev[1]:
        KEYS.append([T(t), 1 if k == "gfx" else 0, SLIDE["win"] if k == "gfx" else SLIDE["wout"]])


def spring(d, w, z=SLIDE["z"]):
    if d <= 0:
        return 0.0
    wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * d) * (math.cos(wd * d) + (z * w / wd) * math.sin(wd * d))


def slide(t):   # = kit track() + the page's settle snap
    last = [k for k in KEYS if t >= k[0]][-1]
    if t - last[0] > SLIDE["settle"]:
        return float(last[1])
    v = KEYS[0][1]
    for prev, k in zip(KEYS, KEYS[1:]):
        u = spring(t - k[0], k[2])
        if not u:
            break
        v += (k[1] - prev[1]) * u
    return v


def angle(t):
    a = ROWS[0][2]
    for s, _k, n in ROWS:
        if t >= T(s) - 0.001 and n:
            a = n
    return a


def pose(n):
    t = n / FPS
    uu = max(0.0, slide(t))
    f = FRAMING.get(angle(t), [1, 0, 0]) if MODE == "split" else [1, 0, 0]
    return round(1 + (f[0] - 1) * uu, 5), round(f[1] * uu, 3), round(f[2] * uu, 3)


def probe(f):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                   "-of", "json", str(f)], capture_output=True, text=True).stdout)["streams"][0]
    return s["width"], s["height"]


def vf(p, W, H):
    """camera pose at the raw's size: 1080p transform x W/1920, origin top-left; the panel covers the padding on the right"""
    s, tx, ty = p
    if p == (1, 0, 0):
        return f"scale={W}:{H}" if (W, H) != RAW_WH else "null"
    k = W / 1920
    w, h, x, y = 2 * round(W * s / 2), 2 * round(H * s / 2), -round(k * tx), -round(k * ty)
    assert x >= 0 and y >= 0, f"framing moves the camera right/down ({p}): crop needs x, y >= 0"
    return f"scale={w}:{h}:flags=lanczos,pad={max(w, W + x)}:{max(h, H + y)}:0:0,crop={W}:{H}:{x}:{y}"


def gray(f, n):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=192:108,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 108, 192).astype(np.float32)[:n]


ap = argparse.ArgumentParser()
ap.add_argument("alpha", nargs="?")
ap.add_argument("out", nargs="?")
ap.add_argument("--work", default="renders/camwork")
ap.add_argument("--check", nargs=2, metavar=("PREVIEW", "OUT"))
a = ap.parse_args()
poses = [pose(n) for n in range(N)]
moving = [n for n in range(1, N - 1) if poses[n] != poses[n - 1] or poses[n] != poses[n + 1]]

if a.check:   # out frame n vs preview frame n + s on the moving frames: the camera must match at s = 0
    pv, ov = gray(a.check[0], N), gray(a.check[1], N)
    idx = [n for n in moving if 1 <= n < min(len(pv), len(ov)) - 1] or list(range(1, min(len(pv), len(ov)) - 1))
    score = {s: float(sum(abs(ov[n] - pv[n + s]).mean() for n in idx) / len(idx)) for s in (-1, 0, 1)}
    best = min(score, key=score.get)
    print("mean abs diff by shift:", {k: round(v, 2) for k, v in score.items()}, "->", "PASS (in sync)" if best == 0 else f"FAIL: camera is {best:+d} frame(s) off")
    sys.exit(0 if best == 0 else 1)

raw = input_path(PROJECT["inputs"]["raw"])
RAW_WH = probe(raw)
W, H = probe(a.alpha)
assert (W, H) == RAW_WH or RAW_WH[0] < W, f"alpha {W}x{H} vs raw {RAW_WH}: render the alpha at the raw's size (landscape-4k)"
black = json.loads((ASSETS / "black.json").read_text())["spans"] if (ASSETS / "black.json").exists() else []
srcmap = list(range(N))
for b0, b1 in black:
    for n in range(b0, min(b1, N - 1) + 1):
        srcmap[n] = b0 - 1 if b0 > 0 else b1 + 1
per = sorted(set(moving) | {n for n in range(N) if srcmap[n] != n})
per_set = set(per)
wd = Path(a.work)
shutil.rmtree(wd, ignore_errors=True)
(wd / "f").mkdir(parents=True)
run = lambda *x: subprocess.run(["ffmpeg", "-v", "error", "-y", *x], check=True)

# 1. per-frame frames: one decode pass pulls every needed source frame, then each gets its own pose
need = sorted({srcmap[n] for n in per})
if need:
    sel = "+".join(f"eq(n\\,{s})" for s in need)
    run("-i", str(raw), "-vf", f"select='{sel}'", "-fps_mode", "passthrough", "-c:v", "ffv1", "-pix_fmt", "yuv444p", str(wd / "src.mkv"))
    for n in per:
        i = need.index(srcmap[n])
        run("-i", str(wd / "src.mkv"), "-vf", f"select=eq(n\\,{i}),{vf(poses[n], W, H)}", "-frames:v", "1", "-c:v", "ffv1", "-pix_fmt", "yuv444p",
            str(wd / "f" / f"f{n:05d}.mkv"))

# 2. segments in order: constant-pose trims of the raw, per-frame runs as concat inputs
segs, inputs, runs, n = [], ["-i", str(raw)], [], 0
while n < N:
    m = n + 1
    if n in per_set:
        while m < N and m in per_set:
            m += 1
        lst = wd / f"run{len(runs)}.txt"
        lst.write_text("".join(f"file 'f/f{k:05d}.mkv'\n" for k in range(n, m)))
        inputs += ["-f", "concat", "-safe", "0", "-i", str(lst)]
        runs.append(lst)
        segs.append(f"[{len(runs)}:v]setpts=N/{FPS}/TB,format=yuv444p[s{len(segs)}]")
    else:
        while m < N and m not in per_set and poses[m] == poses[n]:
            m += 1
        segs.append(f"[0:v]trim=start_frame={n}:end_frame={m},setpts=N/{FPS}/TB,{vf(poses[n], W, H)},format=yuv444p[s{len(segs)}]")
    n = m
ia, iv = len(runs) + 1, len(runs) + 2
fc = ";".join(segs) + ";" + "".join(f"[s{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,setpts=N/{FPS}/TB[cam];" \
    f"[cam][{ia}:v]overlay=0:0:format=auto,format=yuv420p[v]"
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
run(*inputs, "-i", a.alpha, "-i", str(ASSETS / "voice.wav"), "-filter_complex", fc, "-map", "[v]", "-map", f"{iv}:a", "-r", str(FPS),
    "-frames:v", str(N), "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", a.out)
shutil.rmtree(wd, ignore_errors=True)
print(f"{a.out}: {N} frames, {len(segs)} segments, {len(per)} per-frame (slides {len(moving)}, black {len(per) - len(set(moving))}), keys {KEYS}")
