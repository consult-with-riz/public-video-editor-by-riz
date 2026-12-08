# Video editor by Riz

This folder is Riz's video editor. When Riz shares footage (a file path or a Google Drive link) or asks for an edit,
re-edit, or feedback on one, follow `SKILL.md` exactly: assistant editor → director → critic → editor (cut file,
preflight) → render → QA → riz-proxy → `python -m editor.ship`. The agents are in `.claude/agents/`; run them through
the general-purpose agent pointed at the role file. Use `.venv/bin/python` from this folder (top level): the code is
in `engine/` and a `.pth` file puts it on the path, so `python -m editor.<x>` works from here. Folder map: `START-HERE.md`
(shoots/ = one folder per video, rules/ = taste and brand, references/ = reels, graphics refs, sound; engine/ = code).

Requests: "check the sheet" = the Edit requests tab of the Video Editing Google Sheet (SKILL.md, "Requests come from
the sheet"). Read before the first edit of a session: `SKILL.md`, `rules/docs/layers.md`, `rules/docs/riz-feedback.md` (his words, weighed
above everything), `rules/brand/taste-log.md`, `rules/docs/devices.md`, `rules/docs/ai-tells.md`, `rules/docs/toolkit.md` (tools are picked up front, in the treatment).

Downloads from Drive: `.venv/bin/python -m gdown --folder <link> -O shoots/<shoot>/working-files/raw` (the folder must be shared by
link). New shoots go in `shoots/test-N/` (next free number): `ABOUT.md` and the hand-over shortcut on top, everything else in
`working-files/` (SKILL.md, "Setting up a shoot"). A pasted local footage path is linked into `working-files/raw/`, never moved. Sound effects bank: `engine/earshot` (its own venv). Toolkit (MediaPipe reframe, rembg cut-outs, beat finder,
p5.brush drawings): `engine/toolkit/` (its own venv; how-to in its README.md).
After shipping: `editor.export` (one clip per graphic, in ~/Movies/Edits/<shoot>-<name>/), then build the Edits app
project from its `timeline.json` (SKILL.md step 7, `rules/docs/edits-app.md`). Riz finishes edits in Edits; CapCut is retired (3 Dec 2026).

Everything video-related lives in this folder. New tools and ideas are tried in `experiments-not-parts-of-process/<name>/`
(rules in its README.md): they don't change SKILL.md or `rules/` until Riz agrees, learnings go in the experiment's
LEARNINGS.md, and a video made with one still follows SKILL.md end to end and lands as an Edits project.
