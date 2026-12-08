---
name: video-editor-by-riz
description: Edit Riz's raw footage into Instagram reels, LinkedIn videos and YouTube long form in the style of his reference library and series style bibles, and hand each edit over as an Instagram Edits app project. Use when Riz shares footage to edit, asks for a re-edit, or wants feedback applied to an edit.
---

# Video editor by Riz

The edit is made by four roles, in order. Each one writes a file in the shoot folder, so every decision is visible,
reviewable and repeatable. Never skip a role, and never let one role do another's job.

Inputs: a shoot folder `shoots/<shoot>/`. Its top holds only what Riz opens: `ABOUT.md` and the `Edits hand-over -
<name>` shortcut. Everything the roles and scripts read and write lives in `shoots/<shoot>/working-files/` (7 Dec 2026),
so every path and command below uses it.

**Setting up a shoot.** Riz pastes footage as a Drive link or a local path (in the sheet or the chat); he never makes the
folder. Make `shoots/test-N/working-files/raw/` (next free N). A local file is linked there (`ln -s <path> raw/`), never
copied or moved: it stays where Riz keeps it, and he must not delete it before sign-off. A Drive link is downloaded there
with gdown. Write `shoots/test-N/ABOUT.md` straight away (topic, platform, status) and keep it current at every
hand-off: status, the Edits project name, the hand-over shortcut, what was decided, what is still open, where the
working files are. It is the page Riz reads; `shoots/test-11/ABOUT.md` is the model.

Taste lives in five layers (`rules/docs/layers.md`); every
role reads them top-down, and the more specific layer wins where they disagree:
1. **Universal:** `rules/brand/taste-log.md` (scope: universal) and `rules/docs/ai-tells.md`
2. **Brand:** `rules/brand/riz.json` (colours, type, easing) and the taste log (scope: brand)
3. **Platform:** `rules/platforms/<platform>.json` and the taste log (scope: platform)
4. **Subcategory:** `references/library/<category>/<subcategory>/nuance.md` (what "earned" means for this kind of video:
   arc, hero moments, which transitions, sounds and graphics fit and which never do), plus its reference
   fingerprint and recipe. Check its status line: a *hypothesis* file has not been tested on Riz's footage yet, so
   QA watches its "Test next time" list closely.
5. **Series:** `rules/series/<series>/style-bible.md` when the shoot belongs to a series
`references/graphics/` holds graphics references.

## Experiments
A new tool or idea (a voice model, a drawing library…) is tried in `experiments-not-parts-of-process/<name>/`, never
straight into this process; see that folder's README.md. A video made with an experiment is still a normal shoot
and follows every step below, ending as an Edits project; only the making of a piece comes from the experiment.
Its learnings go to the experiment's LEARNINGS.md, and join this file or `rules/` only when Riz agrees.
Joined so far: the **toolkit** (`engine/toolkit/`, 7 Dec 2026, from test-14): MediaPipe face-following reframe, rembg
cut-out scenes, the beat_this beat finder and p5.brush drawings. Riz: "Overall, I loved it."

## Tools are picked up front
Which tools an edit uses is decided in the treatment (**Tools for this edit**), from the footage report's **Footage
traits** and the transcript, using `rules/docs/toolkit.md`. It is never discovered during the build. The critic
rules on every pick. Riz doesn't have to name tools: the sheet's Tools column is "Auto" unless he forces or forbids one.

## Requests come from the sheet
Riz files edits in the Google Sheet "Video Editing", tab
**Edit requests**, one row per video (7 Dec 2026). When he says "check the sheet" (or shares footage without a row,
add one for him): read every row with Status `New`, give it the next free `test-N` in ID, set Status `Picked up`,
then `Editing` when the treatment starts, `Ready in Edits` with the project name once the Edits project is saved.
He sets `Changes asked` or `Signed off`. Write open questions and what you left out (and why) in Claude notes.
Columns map to the process: Platform and ratio → platform/aspect; Video type → the library subcategory ("Let
Claude pick" = the director chooses); Cutting → uncut (`raw: true`, every word) / light / tight / short;
Tools → "Auto" (the director picks, `rules/docs/toolkit.md`) or his force/forbid, which wins;
Noise reduction → `python -m editor.denoise shoots/<shoot>/working-files <level>` on `work/source.mp4` before the cut is built
(for Strong or Super strong, first send `--preview 20` before/after clips and wait for his OK); Graphics amount →
light (heroes only) / normal / lots (rule 39); Graphics wanted → names from the **Graphics guide** tab, each with
the words it goes with; Other instructions → the treatment's constraints. Copy **Your review** verbatim into
`rules/docs/riz-feedback.md` and route it (After Riz reviews). A standing preference written in a row goes into the
rules, not left in the sheet. Keep the Graphics guide tab in step when a template is added or Riz rules on one.

## 0. Prep: assistant editor (`.claude/agents/assistant-editor.md`) → `footage-report.md`
The assistant editor watches every second before anyone decides anything, and writes the footage report the
director reads first. It contains: the full transcript (with any lines recovered from quiet stretches flagged, and
the gaps listed); the moment log (performed vs setup); the performed bits; punchline/setup pairs and natural loop
points; the proof and assets supplied; the **footage traits** the tool picks rest on (`rules/docs/toolkit.md`); and what Riz's own reels in this subcategory (`references/library/<cat>/<sub>/riz/`)
show. Steps:
1. Analyse the footage: `.venv/bin/python -m analyzer.analyze shoots/<shoot>/working-files/<clip> --out shoots/<shoot>/working-files/analysis`
   Several clips (a before and an after, multiple takes): pick the moments first, then join the clips into one
   graded proxy in `work/source.mp4` and analyse that; the cut's times are in the joined file.
   **Raw takes (posing, multiple takes, no script): build a moment log first**:
   `python -m editor.moments <clips…> --out shoots/<shoot>/working-files/moments.md` labels every half second as performance
   (`mark`) or setup (`close`, `down`, `covered`, `empty`, `edge`). Then inventory the performed bits from
   labelled 1-fps sheets of the mark stretches, and check every candidate at 8 fps. Picks come only from
   performed bits; a bit the creator repeats across takes is one he built on purpose (taste log 18-19).
2. Speaker turns and transcript fixes in `speakers.json` (check names against public sources: "Iida", not "Ida").
3. Real material, per the bible's prep checklist: public website and product screens (browser screenshots), cut-outs
   of the guests (`python -m editor.cutout`), logos visible in the footage. Into `shoots/<shoot>/working-files/assets/`.

## 1. Director → `treatment-<platform>.md`
Read the footage report and the transcript start to finish before deciding anything, then the subcategory's `nuance.md` (its viewer's
promise and Director section). Write:
- **The one feeling** the viewer should leave with, in a sentence.
- **The arc**, using the bible's episode shape: cold open, opener, product, proof, ask, callback; with source times.
- **Hero moments (2-3 max)**: for each, what makes it a hero, the visual idea, and the real material it uses.
  The hero number is made tangible or shown at its source, never a bare counter.
- **Supporting marks (4-8)**: small marks on the footage (circle, arrow, underline, mono label, cut-out sticker).
- **The motif**: where the motif device appears (opener and callback at least).
- **The reason for every element**, in one line. An element without a reason is cut.
- **Tools for this edit** (`rules/docs/toolkit.md`): each tool used or not, the footage trait that earns it (or why
  not), and where it's used. Build only with the tools named here.
- **Devices: chosen and rejected** (`rules/docs/devices.md`): each device used and the thing in this footage that earns
  it; each device considered and rejected, and why. Includes the loop, music, designed scenes, the title.
- **Sound**: the track, where the music lands, which moments own a sound effect (from the families the nuance
  allows), and each section change's transition (glow, whip, zoom blur, flash, or a plain cut) with its reason.
  - Effects use Riz's role sounds (`rules/brand/riz.json` → `sound.roles`).
  - Music is a shortlist of 3 from the tracks he said yes to (catalogue `riz_verdict`, taste log 36). After the
    first render, `python -m editor.music <plan>` writes each one under the edit's voice to
    `shoots/<shoot>/working-files/music-shortlist/`, and Riz picks.
  - Name the ending type: ease out (a story) or hard cut (a line that lands; `"ending": "hard"`, taste log 22).

## 2. Critic → `critique-<platform>.md`
Run as a separate agent that did not write the treatment (`.claude/agents/critic.md`). It reads the treatment, the five layers (taste log, AI tells, brand,
platform, the subcategory's `nuance.md`, the series bible), and for every element answers: does it earn its place, does it echo the words, is it real or
synthetic, is it on brand, is it forced? Then a **subtraction pass**: would the reel be worse without it? If not,
cut it. It weighs Riz's own posted edits and verdicts (`rules/docs/riz-feedback.md`, `references/library/<cat>/<sub>/riz/`) above
the rules: the pipeline's bias is to add. It returns a verdict per element (keep / change / cut) with the reason, and
any missing moment a senior creative director would add. The director revises the treatment until the critic has no
cuts left. Record both versions.

## 3. Editor → `cut-<platform>.json`, then the plan
Translate the approved treatment into the cut file: keep ranges, cold open, graphics with word cues, sound, music.
Only use templates from `engine/renderer/src/` that exist; a new template needs Riz's approval before it ships.
Keep ranges take an optional transition and speed (`[a, b, note, "flash", 0.5]` = half-speed slow motion);
`music.offset_s` lines a track's drop up with a cut; `source_volume: 0` mutes the camera's room sound.
Matching a reference cut: keep ranges take a sixth item, the framing for that range (`[a, b, note, tr, speed, 1.3]`);
`snap_to_words: false` keeps exact cut points (a third of Riz's own cuts are mid-word); caption presets:
`caption_font` (`poppins` = Riz's, measured), `caption_size`, `caption_y`, `caption_case`, `caption_colours`
(keyword → colour, from the cover), `caption_words: 1` with `caption_min_s`.
`align: {section: "person" | "room"}` lines a match cut up across takes (flip / shift, measured); `fade_out_s`
(default 1.2) eases every ending out.

Cut-file toolbox added on test-5 to test-7 (read the code comments in `engine/editor/plan.py` for the details):
- **Format:**
  - `platform: "youtube"` for 16:9 long form (no burned captions; ship the SRT);
  - `aspect` picks another of a platform's formats (`"4:5"`, `"16:9"`);
  - `layout: "band"` puts the whole landscape shot across a taller frame so gestures stay in, with `title` held above
    (`title_hold_s`, `title_style: "bold"`, and `title_reason` declares a title so QA accepts it) and `caption_y` below;
  - `captions_off`.
- **Cuts:**
  - `exact_cuts: true` trusts edges you measured on breaths in the audio (transcript word edges smear across
    pauses); preflight still checks every edge;
  - `accepted_cuts: [[src_t, "why"]]` for a deliberate chop;
  - `no_tighten_from` leaves a sign-off and its hold untouched;
  - `raw: true` is an uncut cut that keeps every pause.
- **Sound:**
  - `ending: "hard"` cuts to black with the ending hit;
  - `role_sounds: true` puts Riz's sound on every cut (`rules/brand/riz.json` → `sound.roles`);
  - `mute_sfx_at`;
  - `music.plays` for dropouts (out under a key line);
  - `music_drives` for montages;
  - `volumes: [[from, to, gain]]` (below 0.5 = ambience: no captions, ducking or word checks).
- **Graphics:** the approved `curve`, `clock`, and `label` with `reveal` cues and a `scrim`. `gap` and the band
  layout are new and await Riz's approval.

Smeared transcript timings are the most common failure: when a cut lands in sound, check the envelope, fix the
word's time in `analysis/*-words.json` (mark it `fixed`), or measure the edge and use `exact_cuts`.
Build the plan: `.venv/bin/python -m editor.plan shoots/<shoot>/working-files shoots/<shoot>/working-files/cut-<platform>.json`.
Timing rules the planner applies: graphics lead their word by 3 frames, snap to the music beat when one is within
0.12s, hold at least long enough to read, exit faster than they enter.
The ending gets a landing: at least `landing_s` (1.5s) after the last word, from the source's own silence where
there is any, then a held frame; the music fades over the last second only.

**Toolkit route.** When the treatment picks toolkit tools (face-following reframe, text behind him, drawn splits),
the build follows `engine/toolkit/README.md` ("The route"): cut and face track, beats, drawings, segments, sound, then a
hand-over in the same format as `editor.export` (video-clean, one clip per graphic, music, sfx, captions.srt,
timeline.json). Until `editor.export`/`editor.ship` read this route, the gate is the same in substance: the QA render
passes QA (script check, every frame of every cut-out scene around hand moves) in `qa/<name>/qa.md`, and the riz-proxy
writes SHOW in `qa/<name>/proxy.md`, before anything reaches Riz. Never skip either.

## 4. QA → `qa-<platform>.md`
0. Preflight runs on its own after every plan and before every full render (`python -m editor.preflight <plan>`,
   under a second). It fails captions that miss or repeat a kept word, and cuts with sound on both sides (a chopped
   word). A chop made on purpose goes in the cut file's `accepted_cuts` with the reason. Treat a LISTEN line as a
   cut to hear before rendering. Every bug a review finds should become a preflight check.
   The renderer kills and retries a render that stops making progress for 3 minutes, and QA's transcriber gives up
   and retries after 3 minutes, so a hang can no longer sit unnoticed.
1. Render an animatic (half resolution, fast): `python -m editor.render <plan> --animatic`.
   Then run `python -m editor.qa <plan> --moments shoots/<shoot>/working-files/moments.json` on every render: it fails setup
   footage, stray elements (a title card, graphics the cut didn't ask for), blank frames and an off-beat drop, and
   writes the sheets to `qa/<name>/`. Look at the sheets in full; write the verdict into `qa/<name>/qa.md`.
2. Review frames at every graphic's entry, hold and exit, and at every transition, against `rules/docs/ai-tells.md`, the
   nuance file's QA list and the bible. Fix and re-render until clean.
3. Self-check against the recipe: `python -m editor.check <plan>`. Note where the edit departs on purpose.
   When a reference exists (Riz's own edit first), measure against it: `python -m editor.compare <render>
   <reference>` (cut rhythm against the words, per-cut framing, caption font/size/position/words, audio).
4. Last, the **riz-proxy** agent (`.claude/agents/riz-proxy.md`) reviews the render as Riz would, from his
   verbatim notes (`rules/docs/riz-feedback.md`), the taste log and the nuance. FIX means fix and re-run QA; only a
   SHOW goes to Riz.
5. **Only `python -m editor.ship <plan>` shows Riz a render.** It refuses unless QA (including the script check:
   every planned word heard, none clipped) passed on this render, the riz-proxy wrote SHOW for this render, and
   any named reference was compared. Never open a render for Riz any other way.
6. After shipping, `python -m editor.export <plan>` writes the hand-over to `~/Movies/Edits/<shoot>-<name>/` (Edits
   is sandboxed to ~/Movies), linked from `shoots/<shoot>/Edits hand-over - <name>` (the shortcut at the top of the shoot). Riz edits further in the **Edits app**
   (CapCut retired, 3 Dec 2026); `out/` is internal (QA, proxy and ship check it), the export is what he gets:
   - `video-clean.mp4`: Riz full-frame for the whole take (cut, zoom staircase, voice). No split windows.
   - `graphics/NN-<what>-at-MmSS.Ss`: one clip per graphic. A split-layout graphic is an opaque `.mp4` segment
     (graphic + Riz in his window, full frame to full frame) that covers the main track; a strip, popup or title
     is a transparent ProRes 4444 `.mov` overlay. Deleting any clip leaves Riz full-frame.
   - `captions.mov` (transparent, full length) + `captions.srt`; `music.wav` (bed with ducking and fades);
     `sfx/NN-<sound>-at-MmSS.Ss.wav` (each effect alone); `README.txt`. No finished `final.mp4`: Riz
     works on top of the Edits project and exports the video himself (4 Dec 2026). Never export from Edits for him.
   - `timeline.json`: every piece with its role, start, end and linear volume.
   `--only=video,graphics,captions,music` re-renders just those pieces.
7. **Into Edits:** build the project from `timeline.json` with the `metapilot-native` MCP, following
   section 1 of `rules/docs/edits-app.md` (the app's MCP quirks are in section 2). Check frames at every graphic, save, and tell
   Riz the project name. That project is the delivery.
   (`editor.export_capcut`, `editor.rawtimeline` and `editor.capcutpack` are the retired CapCut tools.)

## Variations
When Riz asks for N versions, the director proposes candidates (`picks.md`), the critic (a separate agent) rules on
each from the 8-fps strips (performed? same bit? complete?), and only the survivors are built. Fewer than N is the
right answer when fewer pass; say so (taste log 20). Name each cut (`"name"` in the cut file); describe it in
`"variation"`, never in `"title"` (a title is an on-screen card).

## Working with Riz
- If Riz has already seen and liked a render and QA then flags something small, show him the flag and both versions
  before re-rendering; save the file he saw under another name first.
- Commit and push only when he asks. Other creators' footage stays local and never goes to git. English only.
- When he asks how long, check the processes first (a frozen render looks like a slow one), then answer.
- Shoot media can be deleted after a test once the lessons are in the rules; keep the text files (cut, plan,
  treatment, critique, footage report).
- **When Riz signs off on a video's Edits project:** move that shoot's `working-files/out/` and `working-files/work/`
  to the Trash, and set ABOUT.md and the sheet row to Signed off (Finder, never `rm`). Keep the text files, `qa/*.md`, `assets/` and the export folder in
  ~/Movies/Edits (his working copy). Before sign-off, superseded renders in `out/` can go to the Trash once a newer
  render has passed QA. Never touch another session's test-N folder.

## After Riz reviews
Add his words, verbatim, to `rules/docs/riz-feedback.md`. Every piece of feedback is written down before the edit is changed, in the one layer it belongs to
(`rules/docs/layers.md`, "Routing feedback"): true of every video → `rules/brand/taste-log.md` (scope universal); Riz's look or
voice → taste log (scope brand); Instagram vs LinkedIn → taste log (scope platform); only this kind of video → the
subcategory's `nuance.md`; only this show → the series bible. After the first reviewed edit of a subcategory, change
its nuance status from *hypothesis* to *tested on <shoot>*.
