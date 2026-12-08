# Public video editor by Riz

An AI video-editing workflow for short-form reels (Instagram, LinkedIn, YouTube), run with
[Claude Code](https://claude.com/claude-code). You give it raw footage. Claude works through it like a small editing team:

1. **Assistant editor.** A subagent watches the whole clip and writes a footage report.
2. **Director.** Plans the edit (the treatment) and picks the tools up front.
3. **Critic.** A separate subagent reviews the treatment before anything is built.
4. **Build and QA.** Cuts, captions, graphics, sound and a quality check.
5. **Creator proxy.** A subagent stands in for the creator and says SHOW or FIX before a human sees it.
6. **Hand-over.** A clean video plus one see-through clip per graphic, for finishing in an editing app.

I built it for my own channel (@VibeWithRiz). It's shared under the MIT licence: take it, change it, and make it yours.

## Start here
- `SKILL.md`: the process, step by step. Claude follows it.
- `START-HERE.md`: what lives in which folder.
- `.claude/agents/`: the three subagents (assistant editor, critic, creator proxy).
- `engine/`: the code (analysis, planning, rendering, QA, export).
- `engine/toolkit/`: face-tracking reframe (MediaPipe), cut-outs for text behind the person (rembg), a beat finder
  (beat_this) and hand-drawn animation (p5.brush). Setup is in its README.
- `rules/docs/toolkit.md`: which tool fits which footage.
- `references/library/`: notes on 23 reel styles: what works and what to avoid.
- `experiments-not-parts-of-process/`: tools that were tried, each with a LEARNINGS.md (some joined, some were dropped).

## Make it yours
Everything that describes me is in a handful of files. Swap in your own:

| File | What it holds | What to do |
|---|---|---|
| `rules/brand/riz.json` | Colours, fonts, caption style, sounds | Copy `rules/brand/default.json` and set your own brand |
| `rules/brand/taste-log.md` | Numbered rules learned from my feedback | Keep the general ones, delete mine, and add yours as you give feedback |
| `rules/docs/riz-feedback.md` | My verdicts, word for word | Start it empty; paste your own reactions to each edit |
| `.claude/agents/riz-proxy.md` | The reviewer that stands in for me | Rewrite it to judge the way you do |
| `rules/series/` | My recurring formats | Replace with yours |
| `SKILL.md` "Requests come from the sheet" | Edit requests from a Google Sheet | Point it at your own sheet, or skip it and ask in the chat |

## What's not included
- **Footage and finished edits.** `shoots/` and the hand-over folders stay on my machine.
- **Other creators' reels.** The `refs/` folders are empty. Add your own examples.
- **Licensed music and Mixkit sound effects.** Download your own. The catalogue in `references/sound/catalog.json`
  shows where each one came from. The seven `es-*.wav` effects are generated with
  [earshot](https://github.com/Leonxlnx/earshot) (MIT) and are included.
- **The Edits-app hand-over.** It drives the Instagram Edits app through a Mac automation tool that only runs on my setup. Without
  it, use the hand-over folder (clean video, graphic clips, captions, music, effects) in any editor.

## Setup (macOS)
- Python 3.11 with [uv](https://docs.astral.sh/uv/): run `uv venv .venv --python 3.11` then `uv pip install -r engine/requirements.txt`.
- Node 20+ for the renderer (`engine/renderer`) and p5.brush capture (`engine/toolkit/brush`): run `npm install` in each.
- ffmpeg and Google Chrome.
- Open Claude Code in this folder and say "New video: the footage is in <path>. Follow the process."
