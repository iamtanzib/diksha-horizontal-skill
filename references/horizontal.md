# Horizontal pages: layouts, stage, design rules (Tushar Notebook Pages 1-6, approved 2026-11-11..14)

## What a page is
A 1920x1080 video at the **sequence fps** (Tushar: 25; never conform to 24, never re-stamp) that replaces the camera for one section of
the long-form episode. Same length and start word as the section (or the client's page it rebuilds). The episode has its own subtitles
and branding: **no captions, no Quest logo** on a page.

## Layouts (`project.json` "mode")
| mode | stage | panel world | status |
|---|---|---|---|
| **split** | speaker full frame -> on the slide-in word the 960x1080 panel slides in **from the right**: camera left 0-960, graphics right 960-1920, 6 px white seam with soft shadow; optional slide-out back to full frame | 960x1080, centre (480,540) | approved (Pages 1-6, Page 4 v5) |
| **full** | the panel (whole 1920x1080) slides in from the right over the camera on the same spring; seam only on its leading edge during the slide; optional slide-out | 1920x1080, centre (960,540) | NEW: confirm the entry/exit with the editor in the concept list of the first full page |

- The editor chose camera LEFT / graphics RIGHT (Page 4 v5: "Tushar on the left, graphics on the right"). Graphics left was v2-v4.
- Page 4 v1 (full-frame page with a transparent rounded camera window) was superseded by the split: do not offer it unless asked.
- Full mode is for sections where seeing the speaker adds nothing (dense diagrams, a list the whole frame needs, chapter-like beats).
  It gets the same house look; text sizes go up (below).

## The stage (`tools/layout.json` + the stage block in `index.src.html`)
- One spring drives panel x, seam, camera box width and camera reframe every frame (`SLIDE` w 6.5 in, 8 out, z 0.9); the panel is
  clamped so the overshoot never opens a gap; the camera reframe rides `max(0, u)`. After 1.6 s the value snaps to its target, so the
  last frame is exactly full frame (slide-out) or exactly split (hold).
- **Speaker first.** Start on the speaker full screen; slide in on the word where the first explained idea starts (`W(word) - 0.1`).
- **Slide-out or hold?** Ask / follow the brief. Pages 1, 2, 5: no slide-out (the editor cuts to Diksha; "hold this animation" - Page 3).
  Pages 3, 6: slide-out over the last words ("sometimes" on Page 6). With a slide-out the panel must be fully gone and the camera exactly
  full frame on the last frame (check frame D - 1/fps on the sheet).
- **Angle cuts** stay where the editor put them (keep Diksha's angle - editor's call). One layout row per cut; the framing switches hard
  on the cut frame (the footage cuts there too). Never slide within 1.6 s of an angle cut: `cam_layer.py` renders the slide per frame
  and an angle switch inside it breaks the composite.
- Animations near an angle cut go ON the cut (diksha-clip style.md "Animations near a cut go ON the cut").

## Camera framing (split mode; FRAMING in index.src.html, 1080p px, `#vin = translate(tx,ty) scale(s)`)
- Tushar studio (Tushar episode): guest Tushar `[1.1, -510, -108]`, host Diksha `[1.1, -730, -80]`. The editor checked both: centred and
  well composed in the left half. Same studio = reuse.
- New studio, from `qa/angles.jpg` (1080p coords: face centre x `fx`, hair top y `hy`): `s` 1.1 (1.05-1.2), `tx = 480 - s*fx`,
  `ty = 0.08*1080 - s*hy`; then clamp so the left half stays covered: `960 - 1920*s <= tx <= 0`, `1080 - 1080*s <= ty <= 0`.
  The head must not touch the seam; the face sits a little right of the half's centre (toward the panel) - the Tushar values do.
- Full mode: no reframe (the camera stays full frame under the panel).

## Panel design rules (each was a note on a page)
- **Text size next to a camera**: >= 28-30 px for any label (Page 5: labels under 30 px were a note); headlines 64-88 px (DM Sans 800,
  accent phrase italic 500 blue). Full mode: >= 36 px labels, headlines 88-110 px.
- **Centred group** in the panel world (split: 480,540; full: 960,540); >= 40 px from the panel edges at every moment including
  breathing, camera re-aims and spring overshoot. Nothing clipped by the panel edge during a pan (Page 2: the agents path was clipped).
- **People = line icons in accent discs** (Lucide-style strokes), never Memoji or emoji on pages (Page 4 v2: "line icons instead of Memoji").
- **No forced real UI.** Real UI only where the line is about that product (Page 4: a real Gmail web thread, rebuilt from the real
  Gmail logo, Material Symbols icons and Google Sans Flex, approved). No closing logo the line does not ask for (Page 2: GeneralMind
  wordmark at the end removed - "no need to show that").
- **No connector arrows / lines as decoration** ("why these lines? clutter, remove" - Page 1), no ring highlights or ring pulses
  (Pages 1, 3, 5), no magnifier sweeps (Page 6 v3: removed), no placeholder slots before the word (Page 6), no chip + bolt trails.
- **Hover** = the spoken item tints #dbeafe and grows ~4.5 %, only while it is said; the previous one lets go on the next item's word.
- **Births**: every new item is born where it visibly comes from - a dot popping on its word where it will live - never flying in from
  nowhere (Page 1 v3). The dot stays the icon disc and the white card opens around it (Page 1 KEEP: "YOO the morph is great").
- **Text**: Slide Blur Up (blur + fast rise, `wordsLand`/`riseIn`), word by word on the speech. The camera pulls out BEFORE a heading lands.
- **Hold** ~1 s on a finished contrast ("Them ? Us") before the next morph (Page 3). A control's knob is born with its control (Page 3).
- **Minimal recipe first** for abstract lists: square cards side by side, centred, dot -> disc -> card, hover + rising words, collapse
  into circles in place (Page 5 v3 approved after spotlight cards + tags and wide row cards were rejected).
- **Continuity**: near-still <= 15 % on the panel. Fill pauses with slow camera re-aim keys inside the panel (zoom <= 1.02-1.045),
  never with filler highlights.

## Rest-frame pass (look at every sheet tile for these before sending)
Half-covered dots peeking between parked icons, a line crossing a label (Page 2 "broken design"), text closer than 24 px to another
object, anything within 40 px of the panel edge or the seam, a group off the panel centre, labels under 28 px.

## First-output checklist (horizontal)
1. Mode + stage rows match the brief; speaker first; slide on a word; hold/slide-out as asked; angle rows on every cut; no slide near a cut.
2. Every morph per motion.md 3/4c/4d (one shape on springs, dot persists as the icon, content swapped mid-flight, chrome after landing).
3. No captions/logo, no Memoji/emoji, no forced UI, no arrows, no rings, no placeholders, text >= 28-30 px (full: 36).
4. `qa.py --render` PASS (near-still <= 15 %), one sheet looked at with the rest-frame pass, morph strips checked.
5. Last frame: exactly split (hold) or exactly full frame (slide-out).

## Disk and grade
The Mac's internal disk runs near full: delete ProRes/alpha MOVs, FFV1 work folders and the hyperframes extract cache once the 4K
deliverable is checked. Never apply a colour grade; the editor grades the raw (hand them the raw cut if they ask for one first).
