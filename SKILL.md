---
name: diksha-horizontal
description: 'Build 16:9 horizontal animations for the long-form episode of "The Quest with Diksha" in the house explainer style (white theme, #2563EB, DM Sans, dot -> card spring morphs, hover highlights, AE text rise, line icons), as 1920x1080 drop-ins that replace a section of the episode. Two layouts: SPLIT (speaker full screen, then the graphics panel slides in from the right into a half/half split, camera reframed on the left - the approved Tushar notebook pages) and FULL (the graphics cover the whole frame). Covers inputs, prep, build, QA, revisions and the sharp 4K camera composite. Use whenever the editor (Tahjib) asks for a notebook page, a long-form / horizontal / 16:9 / landscape animation, a "drop-in" for the podcast, or to rebuild a client page in our style. Vertical clips use diksha-clip.'
---

# Diksha horizontal

A horizontal page = one section of the long-form episode (usually 15-50 s) rebuilt as a 1920x1080 video the editor drops on the
sequence in place of the camera. Learned on Tushar Notebook Pages 1-6 (all approved, 2026-11-11..14). The motion engine, the kit and
the look are diksha-clip's; this skill adds the 16:9 stage, the prep, the QA crops and the 4K camera composite.

**Session plan = diksha-clip's** (one session per phase): session 1 builds v1 + HANDOFF.md and stops; each review round is a NEW session
(`/diksha-horizontal revise <WORK folder> <REVIEW.md>`); the final is a NEW session (`/diksha-horizontal final <WORK folder>`).
Several pages at once (`/diksha-horizontal batch ...`): diksha-clip SKILL.md "Batch mode" (shared BRIEF_COMMON.md, render_slot.sh,
one builder per page, all previews together).

Read, in this order and only when the step needs it (each once; never re-read):
- `references/horizontal.md` (this skill) - layouts, stage rules, panel design rules, the notebook lessons. Before planning.
- `~/.claude/skills/diksha-clip/references/motion.md` - the motion engine and every approved recipe (4c + 4d are the notebook ones).
  Before planning and before writing scene code.
- `~/.claude/skills/diksha-clip/references/concepts.md` - inventing concepts, rejected-concept flow. Before planning.
- `~/.claude/skills/diksha-clip/references/style.md` - only "Look", "Composition and spacing", "Assets inside graphics", "Real UI",
  "Seek-safety gotchas" (the rest is vertical-only). Before planning.
- `log/used.md` (this skill) - newest ~4 blocks. Before planning; append after delivery.
- `~/.claude/skills/diksha-clip/references/kit-api.md` - the helper API. Before writing scene code. Never read `tools/kit.js` itself.
Reference implementations (open ONLY the section you need, `grep -n` then <= 80 lines):
`<Tushar Episode>/Client Brief & Assets /ASSETS/Tushar Notebook Page Rebuild/Notebook Page N/WORK/tools/index.src.html` -
Page 1 `layCard` (dot -> card KEEP, hover, line -> frame), Page 6 `candidate wheel` / `wheel items` (picker wheel), Page 2 `slab`
(stacked slabs, toggle born with its control), Page 5 (square cards, collapse into circles). Patterns only; never copy their tools/kit.

## Step 0: sync (FIRST command of every session, one Bash call)
`(python3 ~/.claude/skills/diksha-horizontal/sync.py 2>/dev/null || python ~/.claude/skills/diksha-horizontal/sync.py); (python3 ~/.claude/skills/diksha-clip/sync.py 2>/dev/null || python ~/.claude/skills/diksha-clip/sync.py)`
Same rules as diksha-clip (SKILL UPDATED: tell the editor in 1-2 lines; SYNC WARNING: one line, carry on). Run it again as the last
command of a session that appended to `log/used.md` or edited a skill.
macOS: use `/usr/bin/python3` (numpy in its user site; `qa.py` adds `-I` only where numpy survives it). Windows: `python`.

## Inputs (ask once if anything is missing)
In the page folder (`<Page>/Raw/`, `<Page>/...`): the editor's **graded raw of the section** (4K, the sequence fps - Tushar: 25 fps -
with the edit's angle cuts baked in; keep their angle cuts, it is their call), the **word transcript** (`srijon-word-transcript-v1`,
episode or segment) and the raw's start in transcript time (t0), the brief (which page, the start/end words, slide-in/out words, the
client's original page if it is a rebuild), real assets/logos if a product is named. Ask only: split or full, slide-out or hold,
must-have visuals. Never grade the footage yourself (rejected: "this sucks"): use their graded raw; if it is ungraded, ask for it.

## Workflow (session 1)
1. **Scaffold** (one Bash call, from the page folder; the horizontal template overlays the newest diksha-clip template):
   ```bash
   npx hyperframes init WORK --non-interactive --example=blank --skill=general-video && cp -r ~/.claude/skills/diksha-clip/template/* WORK/ && cp -r ~/.claude/skills/diksha-horizontal/template/* WORK/
   ```
   Fill `WORK/project.json` (mode, raw, transcript, t0, fps), then `cd WORK && /usr/bin/python3 tools/hprep.py | tail -8`: patches the
   kit's camera centre for the mode, makes `assets/cam.mp4` (1080p proxy), `voice.wav`, `words.json` (clip time), freezes black frames
   (`assets/black.json`), finds the angle cuts (`assets/cuts.json`) and writes ONE sheet `qa/angles.jpg` (tile 1 = t 0.5, then one per cut).
   Check the printed first/last words against the brief (wrong t0 = everything off). View the sheet once: label who each tile shows.
2. **Stage** (`tools/layout.json`, one Write): rows `[t, "cam"|"gfx", angle]` - slide-in row on its word (`W(word) - 0.1`, frame-snapped),
   one row per angle cut (keep the current cam/gfx), slide-out row only if the brief/editor wants one. New studio: set `FRAMING` in
   `tools/index.src.html` from the sheet (horizontal.md "Camera framing"). Same studio as an earlier page: reuse its FRAMING.
3. **Plan (text only)**: ONE table `# · time · spoken line · graphic + motion (word -> action) · transition into next · SFX`, morph chains
   named (A -> B -> C), new devices ★, then the checklist in horizontal.md. Default: send the editor a 5-8 line concept list and wait for
   OK (Notebooks 5/6 lost a round each to a concept the editor did not want). "No storyboard" / batch = build on.
4. **Build**: scene markup + scene code in `tools/index.src.html` (ONE Write; replace the demo; keep the stage block, FRAMING and SLIDE
   literal - `cam_layer.py` parses them). Panel world: split 960x1080 centre (480,540); full 1920x1080 centre (960,540). Everything
   per motion.md (boxTrack/setBox shapes, layBorn births, wordsLand text, hoverK highlights, camSpring, one driver calling `stage(t)`).
5. **QA** (text gates before any picture): `/usr/bin/python3 tools/qa.py` until no FAIL; then in the background
   `/usr/bin/python3 tools/qa.py --render --at <6-8 times as ONE comma list>`: 25 fps draft, motion_check (near-still <= 15 % on the
   graphics), qa_cuts, ONE sheet of the panel. Morph strips (motion.md section 7) in ONE stacked image. Rest-frame pass (horizontal.md).
   Never debug in the browser pane; never Read 4K frames.
6. **Preview**: `renders/<Page>_v1_1080p.mp4` = the draft with voice + SFX mixed (no `-shortest`), 1920x1080 at the project fps. Send
   it (SendUserFile) and ask for ALL notes in one review.
7. **Handoff**: `HANDOFF.md` (<= 60 lines): paths, mode, stage rows, FRAMING, one line per scene (anchor, time, what, morph chain),
   assets, decisions, KEEP list, the final commands below with this page's values. Tell the editor to start a new session for notes.

## Revise session (`/diksha-horizontal revise <WORK> <REVIEW.md>`)
diksha-clip's revise rules apply unchanged: read HANDOFF.md + REVIEW.md only, change only what the notes name (KEEP parts byte-identical),
a rejected concept gets 2 options via AskUserQuestion (concepts.md), ONE patch (`tools/patch.py`), render only the changed moments, update
HANDOFF.md, stop. A note on one page that states a rule ("no ring pulse", "hover not box") goes into BRIEF_COMMON.md for every page.

## Final session (`/diksha-horizontal final <WORK>`) - the sharp 4K composite
HyperFrames decodes `<video>` at CSS size (1080p) and upscales it, which looked pixelated next to the 4K clips (Page 4 v4). So the camera
is composited in ffmpeg from the 4K raw under a graphics-only alpha layer. Run in the background, from WORK:
```bash
PIN=$(grep -o 'hyperframes@[0-9.]*' package.json | head -1); FPS=$(python3 -c "import json;print(json.load(open('project.json'))['fps'])")
mkdir -p qa/hold && mv assets/cam.mp4 qa/hold/ && /usr/bin/python3 tools/build.py && npx --yes $PIN render --format mov -q delivery --resolution landscape-4k --fps $FPS -o renders/gfx_alpha_4K.mov; mv qa/hold/cam.mp4 assets/ && /usr/bin/python3 tools/build.py
/usr/bin/python3 tools/cam_layer.py renders/gfx_alpha_4K.mov "../Export/Claude Export/<Page>_4K.mp4" && /usr/bin/python3 tools/cam_layer.py --check renders/<Page>_vN_1080p.mp4 "../Export/Claude Export/<Page>_4K.mp4"
cp assets/sfx_whoosh.wav "../Export/Claude Export/<Page>_SFX_whoosh.wav" && cp assets/sfx_ui.wav "../Export/Claude Export/<Page>_SFX_ui.wav" && cp assets/sfx.wav "../Export/Claude Export/<Page>_SFX_all.wav"
```
(build.py drops the camera `<video>` when its file is missing, so the MOV has only the graphics over transparency.) `--check` must print
PASS (best frame shift 0); a +-1 means the stage times drifted - fix before delivering. `ls ../Export` first: the editor's folder may be
`Claude Export ` with a trailing space. The MP4 carries the voice; SFX always as separate stems. A 4K render needs ~15 GB temp.
After the check: delete `renders/gfx_alpha_4K.mov`, `renders/camwork`, drafts and `$TMPDIR/hyperframes-extract-cache-*` (the disk ran
full mid-render). Then 5-8 lines in `log/used.md` (newest first, + `python3 ~/.claude/skills/diksha-clip/tools/usage.py` total), sync.

## Cost discipline
diksha-clip's table and rules apply: phase sessions, chained shell steps, <= 3 images per round (angles sheet, panel sheet, strips),
read by section, decide once in the plan, no research. The 4K pass is two background commands - never debug it in context.

## Editable in Cutroom (so the editor can change it by hand)
Cutroom opens this HyperFrames code as layers the editor moves, retypes and re-times, and writes those edits back into the code. Keep it editable; it costs nothing extra:
- Give every element that shows, moves or holds text an `id`; put timed blocks on `class="clip" data-start data-duration`.
- Animate with GSAP calls on the main timeline with literal values where you can: `tl.to("#id", { y: 0, duration: 0.6, ease: "power2.out" }, 1.2)` (a number for the position, not a computed one).
- One plain text per element (no mixed child tags) for anything the editor may retype.
- Keep `crEase(...)` eases and the `<script data-cutroom="ease">` helper if present: they are curves the editor set in the graph editor.
- Read "Human edits (keep these)" in HANDOFF.md and keep those values unless a note asks to change them.
