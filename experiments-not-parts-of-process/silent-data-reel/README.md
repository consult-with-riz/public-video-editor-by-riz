**Dropped 7 Dec 2026** (see LEARNINGS.md, "Riz's verdict"). ace-step/ with its ~10 GB of models, node_modules/, the music beds and the renders went to the Trash; the scripts and film/ stay as the record.

# Experiment: the silent data reel (7 Dec 2026)

Riz: "Can you design a new experiment which may not involve my video?" Then: "Can we not try something other than
p5.brush?" and "You can decide yourself."

A 30-35 s Instagram reel with no camera and no voice: one personal-finance truth told with real public data,
on-screen text and music made to fit. Shoot: `shoots/test-15`. It follows SKILL.md end to end and lands in Edits.

What it tests (each a new tool from the "Repos to explore" tab):
| Tool | Question |
|---|---|
| **GSAP** (with SplitText), in headless Chrome | Can kinetic type carry the story with no voice, and still feel like Riz, not a template? |
| **three.js** | Does one tactile 3D object (a stack of €100 coins losing coins month by month) hit harder than a flat chart? |
| **ACE-Step 1.5** (local music generation, Apple Silicon) | Does music made to the reel's exact length and tempo beat a library track cut to fit? |
| beat_this (toolkit) | Story beats on the generated track's downbeats |

Swap from the plan shown to Riz: Motion Canvas renders only from its editor window, so the charts are GSAP + SVG,
rendered frame by frame like the p5.brush drawings (fully automatic).
Data: Eurostat HICP monthly index, Estonia, Jan 2021 - Dec 2025 (`shoots/test-15/working-files/data/`).
Downloads: `ace-step/` (repo + its uv venv) and its model checkpoints; `node_modules/` (gsap, three, fonts, puppeteer-core).
Learnings: LEARNINGS.md.
