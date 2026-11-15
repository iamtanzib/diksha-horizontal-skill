"""Prepare a horizontal page project from the editor's inputs (one command, run from the project root after the scaffold):
    /usr/bin/python3 tools/hprep.py

Reads project.json and writes:
  tools/kit.js       VCX/VCY patched for the mode (split: panel 960x1080 -> 480,540; full: 1920x1080 -> 960,540)
  assets/cam.mp4     1080p proxy of the raw (graded, angle cuts baked in), black frames frozen (assets/black.json for the 4K pass)
  assets/voice.wav   the voice (separate audio file, or the raw's own audio), exactly the raw's length
  assets/words.json  transcript words inside the segment, shifted by t0 to clip time ({duration, keep, words})
  assets/cuts.json   angle cuts found in the raw + qa/angles.jpg (one frame after each cut) to label them in tools/layout.json
Deletes the vertical-clip tools this format does not use (conform, framing, align_audio, captions, sync_check).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import ASSETS, FPS, PROJECT, input_path  # noqa: E402
from blackfix import black_frames, fix  # noqa: E402

run = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True)
cfg, mode = PROJECT["inputs"], PROJECT.get("mode", "split")
assert mode in ("split", "full"), f"project.json mode must be split or full, not {mode}"

# 1. kit camera centre for the panel world
kit = Path("tools/kit.js")
k = kit.read_text(encoding="utf-8")
vc = "const VCX = 480, VCY = 540;   // horizontal split: the graphics panel is 960x1080 (camSpring keys centre here)" if mode == "split" else \
     "const VCX = 960, VCY = 540;   // horizontal full: the graphics panel is the whole 1920x1080 frame"
k, n = re.subn(r"^const VCX = .*$", vc, k, count=1, flags=re.M)
assert n == 1, "VCX line not found in tools/kit.js (template kit changed?)"
kit.write_text(k, encoding="utf-8")
for f in ("conform.py", "framing.py", "align_audio.py", "captions.py", "sync_check.py"):
    Path("tools", f).unlink(missing_ok=True)


def probe(f, entries, stream="v:0"):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", entries, "-of", "json", str(f)],
                         capture_output=True, text=True).stdout
    return json.loads(out or "{}")


# 2. camera proxy + voice
raw = input_path(cfg["raw"]) if cfg.get("raw") else None
audio = input_path(cfg["audio"]) if cfg.get("audio") else raw
assert audio and audio.exists(), f"no audio: set inputs.raw or inputs.audio in project.json ({audio})"
if raw:
    assert raw.exists(), f"raw not found: {raw}"
    st = probe(raw, "stream=width,height,r_frame_rate,nb_frames")["streams"][0]
    num, den = map(int, st["r_frame_rate"].split("/"))
    assert abs(num / den - FPS) < 0.01, f"raw is {num / den:.3f} fps but project.json fps is {FPS}: set fps to the sequence fps (never re-stamp)"
    frames = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                                 "-of", "csv=p=0", str(raw)], capture_output=True, text=True).stdout.strip())
    D = frames / FPS
    print(f"raw {st['width']}x{st['height']} {FPS} fps, {frames} frames = {D:.3f} s")
    if st["width"] < 3840:
        print(f"WARNING raw is {st['width']} px wide: the 4K pass will upscale it. Ask the editor for the 4K export.")
    run("-i", str(raw), "-vf", "scale=1920:1080:flags=lanczos", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(FPS), "-movflags", "+faststart", str(ASSETS / "cam.mp4"))
    spans, _ = black_frames(str(ASSETS / "cam.mp4"))
    (ASSETS / "black.json").write_text(json.dumps({"spans": spans}))
    if spans:
        fix(str(ASSETS / "cam.mp4"))
        print("black frames in the raw (frozen in the proxy; cam_layer.py freezes them in the 4K pass too):", spans)
else:
    D = float(probe(audio, "format=duration", "a:0")["format"]["duration"])
    D = round(D * FPS) / FPS
    print(f"no camera (audio only): {D:.3f} s")
run("-i", str(audio), "-map", "0:a:0", "-af", f"apad,atrim=0:{D:.6f}", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(ASSETS / "voice.wav"))
for f in ("sfx.wav", "sfx_whoosh.wav", "sfx_ui.wav"):   # silent placeholders until tools/sfx.py writes the real stems (lint needs the file)
    if not (ASSETS / f).exists():
        run("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{D:.6f}", "-c:a", "pcm_s16le", str(ASSETS / f))

# 3. words inside the segment, in clip time
tx = json.loads(input_path(cfg["transcript"]).read_text(encoding="utf-8"))
allw = ([{"w": w["word"], "s": w["start"], "e": w["end"]} for seg in tx["segments"] for w in seg["words"]] if "segments" in tx
        else tx["words"])
t0 = float(cfg.get("t0", 0))
words = [{"w": w["w"].strip(), "s": round(w["s"] - t0, 3), "e": round(w["e"] - t0, 3)} for w in allw if t0 - 0.05 <= w["s"] < t0 + D]
assert words, f"no transcript words between t0 {t0} and t0 + {D:.2f}: wrong t0 or wrong transcript"
(ASSETS / "words.json").write_text(json.dumps({"duration": round(D, 6), "keep": [[0, round(D, 6)]], "words": words}, indent=0), encoding="utf-8")
print(f"words {len(words)}: \"{' '.join(w['w'] for w in words[:8])} ...\" -> \"... {' '.join(w['w'] for w in words[-6:])}\"")

# 4. angle cuts (scene changes in the raw) + one labelled sheet
cuts = []
if raw:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ASSETS / "cam.mp4"), "-vf", "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    cuts = [round(round(float(x) * FPS) / FPS, 3) for x in re.findall(r"pts_time:([\d.]+)", err)]
    (ASSETS / "cuts.json").write_text(json.dumps({"cuts": cuts}))
    ts = ",".join(f"{t:.2f}" for t in [0.5] + [c + 0.2 for c in cuts][:15])
    subprocess.run([sys.executable, "tools/sheet.py", str(ASSETS / "cam.mp4"), ts, "--fps", str(FPS), "--w", "320", "--out", "qa/angles.jpg"], check=True)
    print("angle cuts (s):", cuts or "none", "-> label each in tools/layout.json (sheet: qa/angles.jpg, tile 1 = t 0.5, then one per cut)")
print("PREP DONE  mode", mode, "| duration", round(D, 3), "| next: plan, then tools/layout.json rows")
