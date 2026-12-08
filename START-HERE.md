# Start here: what's where

Riz's video editor. Raw footage goes in, an Instagram Edits project comes out. The steps are in `SKILL.md`; the
plain-English version, the tools list and the request form are in the Google Sheet "Video Editing" (tabs: Edit
requests, Tools in plain words, Graphics guide, How it works, Tools (full list), Repos to explore, Experiments).

| Folder | What's in it | Do you open it? |
|---|---|---|
| `SKILL.md` | The process, step by step. Claude follows it exactly. | To see the process |
| `CLAUDE.md` | The short note Claude reads first when a chat starts here. | Rarely |
| `shoots/` | One folder per video (`test-1`, `test-2`…): `ABOUT.md` and the Edits hand-over shortcut on top, Claude's files in `working-files/`. | Yes: start with ABOUT.md |
| `Edits hand-overs` | Shortcut to ~/Movies/Edits: every video's hand-over files. | Yes: the output |
| `rules/` | How an edit should look and sound. | Yes: to see or change the rules |
| `references/` | What edits are measured against: reels by video type, graphics refs, music and sound effects. | Sometimes |
| `engine/` | The code that analyses, plans, renders, checks and exports. | No |
| `experiments-not-parts-of-process/` | New tools being tried (each with LEARNINGS.md). Not part of the process until you agree. | Yes: to see what's being tried |

The finished hand-over doesn't live here: it goes to `~/Movies/Edits/<shoot>-<name>/` (Edits can only read
`~/Movies`), and the Edits project is the delivery.

## shoots/<shoot>/: one video
What you open:
- `ABOUT.md`: one page: status, the Edits project name, what was decided, what's still open.
- `Edits hand-over - <name>`: shortcut to the files in ~/Movies/Edits (clean video, graphics, captions, music, effects).

Everything else is in `working-files/` (Claude's side), in the order it happens:
- `raw/`: the footage (a link to wherever you keep it). `assets/`: real material for graphics (screenshots, cut-outs).
- `footage-report.md` → `treatment-<platform>.md` → `critique-<platform>.md`: the decisions.
- `cut-<platform>.json` (often written by `build_cut.py`) → `plan-<platform>.json`: the edit as data.
- `qa/<name>/`: QA verdict and the Riz proxy's SHOW/FIX. `analysis/`, `speakers.json`, `moments.*`: transcript and measurements.
- `work/` and `out/` exist only while editing; they go to the Trash at sign-off.

**New footage:** paste a Drive link or a local path in the Edit requests sheet (or the chat). You don't make any folder:
Claude creates `shoots/test-N/`, links your file in (it is not copied or moved, so keep it where it is until you sign
off), and writes ABOUT.md.


## rules/
- `brand/taste-log.md`: every rule from Riz's feedback, numbered (40 so far). `brand/riz.json`: colours, fonts, easing, captions, sounds.
- `docs/riz-feedback.md`: Riz's own words, weighed above everything. `docs/ai-tells.md`: what reads as AI.
  `docs/devices.md`: each device (graphic, transition, sound) and when it's earned. `docs/layers.md`: which rule
  file a piece of feedback goes into. `docs/edits-app.md`: how to drive the Edits app.
  `docs/toolkit.md`: which tools an edit uses, picked up front from the footage.
- `platforms/`: Instagram, LinkedIn, YouTube differences. `series/`: style bibles (Walk with the Founder).

## references/
- `library/<category>/<type>/`: `nuance.md` (what fits this kind of video), `notes.md`, `refs/` (reference reels, local only),
  `refs.json`; `measured/` holds the machine-made measurements, fingerprint and recipe.
- `graphics/`: graphics references. `sound/`: `catalog.json` (every track and effect, with Riz's verdicts), `music/`, `sfx/`.

## engine/ (code: Claude's side)
`analyzer/` (measures reels), `editor/` (plan, preflight, render, QA, check, ship, export, denoise…), `renderer/`
(Remotion templates that draw every graphic), `earshot/` (sound effects made in code, its own repo and venv),
`toolkit/` (face-following reframe, rembg cut-out scenes, beat finder, p5.brush drawings; its own venv; joined 7 Dec
2026 from test-14, see its README.md),
`tests/`, `analysis-out/` (scratch output of the analyzer), `requirements.txt`, `README.md` (the analyzer in detail).

Commands still run from this top folder: `.venv/bin/python -m editor.plan …`. That works because
`.venv/lib/python3.12/site-packages/video-editor-engine.pth` adds `engine/` to Python's path. A fresh `.venv` needs
that file again: `echo "$PWD/engine" > .venv/lib/python3.12/site-packages/video-editor-engine.pth`.

Reorganised 7 Dec 2026 from a flat layout (inbox/, brand/, docs/, library/, assets/, analyzer/, editor/,
renderer/ … at the top). The process did not change.
