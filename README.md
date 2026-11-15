# diksha-horizontal — Claude Code skill

Builds 16:9 horizontal animations for the long-form episode of *The Quest with Diksha*: 1920x1080 drop-ins that replace a section of
the episode. Two layouts: **split** (speaker full screen, then the graphics panel slides in from the right; camera left, graphics right)
and **full** (graphics cover the whole frame). The sharp 4K camera is composited in ffmpeg under a graphics-only alpha layer.

Sister skill of [diksha-clip](https://github.com/iamtanzib/diksha-clip-skill): it reuses that skill's motion engine, kit, references
and template, so install both.

## Install
Clone into `~/.claude/skills/diksha-horizontal` (a git clone is what lets `sync.py` keep devices identical), next to `diksha-clip`.

## Layout
- `SKILL.md` - workflow (session 1, revise, final 4K composite)
- `references/horizontal.md` - layouts, stage, framing, panel design rules
- `log/used.md` - pages already made (anti-repeat)
- `template/` - overlays diksha-clip's template: `tools/index.src.html` (stage + demo), `tools/hprep.py`, `tools/cam_layer.py`,
  horizontal `qa.py` / `motion_check.py` / `qa_cuts.py`, `project.json`, `tools/layout.json`
- `sync.py` - commit, pull, push this skill (run at the start and end of a session)
