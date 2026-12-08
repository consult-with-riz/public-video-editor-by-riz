# The Edits app (Instagram Edits on Riz's Mac, driven through the `metapilot-native` MCP)

Riz finishes every edit in Edits (CapCut retired, 3 Dec 2026). This file holds what the pipeline needs to hand an
edit over, plus what was learned editing directly in the app ("Six", 3 Dec 2026: "absolute phenomenal job").
Merged from the former `~/Claude Code/Editing via Edits App/PLAYBOOK.md` (moved to the Trash 3 Dec 2026).

## 1. Assembling an export (the hand-over, every edit)

Every edit from this pipeline ends as an Edits project (SKILL.md step 7): `editor.export` writes
`~/Movies/Edits/<shoot>-<name>/` with a `timeline.json`. Build the project from it:

1. `newProject`, `setTitle "<topic> — <platform> (<shoot>)"`, `setCanvas` (aspect from the manifest, 30 fps).
2. `seek 0`, `addMedia video-clean.mp4` (role `main`). Keep its volume: it carries the voice.
3. Each `segment` and `overlay` item: `addOverlay path startSeconds=start x 0.5 y 0.5 scale 1` (a 1080x1350 clip
   fills the 4:5 canvas exactly; a 1920x1080 clip fills the 16:9 canvas, which Edits holds at 3840x2160: test-11). Segments are opaque and cover the main track while they play; set their volume
   to 0. Then `captions.mov` the same way at 0, last, so it sits on top.
4. `seek 0`, `addMedia music.wav audioKind music`.
5. Each `sfx` item: `addMedia audioKind soundEffect` (it lands after the music, whatever the playhead), then
   `move` it to its start (the first move opens an effects track; the rest share it), then `setVolume` to its
   `volume`. Parallel batches of ~12 adds, then 12 moves, then 12 volumes work. Check with `elements`.
6. `captureFrame` at every graphic's start + 1s and mid-hold, check `state` duration equals the manifest's,
   `saveProject`, `projects` to confirm the name. Tell Riz the project name.

## 2. Edits MCP quirks (learned the hard way)

- **Caption highlight colour is global.** `setCaptionHighlightColor` sets one colour for every caption; a per-caption
  `setEmphasis` colour is stored but not rendered. So: one accent colour in captions; colour-coding with meaning
  lives in the graphics.
- **Highlights are by word index**, not text: `setCaptionHighlights id words="8,13"` (0-based token indices from
  `captions` -> tokens). Passing words as text silently highlights nothing.
- `captions` output is huge: it is saved to a file; parse with Python.
- Caption colour can be set per caption: `setTextStyle id color` after `setCaptionHighlightColor` keeps the coral
  highlights. Use ink (`#22332C`) for captions over cream paper; white vanishes there (test-14).
- `generateCaptions` can time out on the first call and succeed on the second; check `captions` before retrying.
- A sound effect shorter than one frame reports `durationBelowMinimum` on add but still lands; move it as usual.
- Text sizes: ~58 pt = a 4-character headline about 0.3 of the 4:5 canvas width. Mono at 24 pt is ~0.028 canvas
  width per character. Side zones beside the head are only ~0.3 wide: size labels to fit.
- `setTextPosition` is the element centre. Text near the edges clips: keep x within ~0.17-0.83 for anything wide.
- Built-in text animations worth using: `fligFadeUpWord` (masked rise), `typewriter` (mono labels), `fligPop`
  (one-word hits). `fligReveal` is too slow.
- `addShape` makes a static full-canvas PNG; it can't animate a draw-on. Use an HTML overlay instead.
- `addOverlay` (editor screen only) places a video at canvas scale 1 = exactly the canvas. A 1080x1350 overlay maps
  1:1 onto the 4:5 canvas. **ProRes 4444 alpha is respected.**
- `duplicateProject` is only offered on the home screen and was not callable; make changes reversible instead
  (hide old text with `setTextVisibility` rather than deleting).
- The app sometimes drops back to the home screen between sessions: `openProject` by id.
- **A second full-length audio file** added with `addMedia` (any `audioKind`) lands on the same audio track
  *after* the first and is cut to 3 s. Fix: `move` it to 0 (it gets its own track), then `trim` side right with a
  negative delta to its full length.
- The local HTTP port refuses direct calls ("public MCP mode"); everything goes through MCP tools.

## 3. Editing directly in Edits (when Riz asks for an Edits-only edit, as for "Six")

1. **Rules from Riz** (as given for Six): never delete or trim any part of the take; split and cut freely.
   Create a new named project. Captions colour-coded, motion graphics, subtle sound effects at low volume.
2. **Media into ~/Movies.** Edits is sandboxed: it can only read files under `~/Movies` (or bundled assets).
   Copy footage to `~/Movies/Edits/<project>/` first. Overlays too.
3. **Project.** `newProject`, then rename. `renameProject` alone did not stick: also call `setTitle` while the
   project is open, then `saveProject`. Check with `projects`.
4. **Canvas.** LinkedIn: `setCanvas aspect 4:5, 30 fps` (2160x2700). Landscape 4K source: `setTransform fitMode fill`
   gives scale ~2.222; Riz sits at source x 0.49.
5. **Transcript.** `transcribeClip` (background, poll `jobStatus`); the result is large, so it lands in a file. Parse
   words with timings in Python. Fix model errors: "cloud code" = Claude Code, "anyten"/"N10" = n8n,
   "cloud.md" = CLAUDE.md.
6. **Cuts without deleting.** Clause boundaries = mid-gap after punctuation. `splitAt` takes all times in one call.
   Then a punch-in staircase with `setTransforms` (one call, JSON array): wide 2.2222, P1 2.40, P2 2.555 (max 1.15x
   for LinkedIn), `focusX 0.49`, punch-ins `focusY 0.42`. Reset to wide at each section start; punch on the
   lines that land; keep hero-graphic stretches wide. Check that the duration is unchanged at the end (`state`).
7. **Captions.** `generateCaptions` (source video). Style **"Fade In V2"** (Filson Soft Heavy, two-line phrases,
   sentence case) read best for LinkedIn. Delete pre-roll junk captions; fix words with `editCaption`.
8. **Grade.** One `addAdjustmentLayer` spanning everything + `setColorGrade`: exposure 0.12, contrast 0.08,
   temperature 8, shadows 0.06, vibrance 0.08, blacks -0.04. Subtle: good camera, not a filter.
9. **Motion graphics.** Both kinds (taste log 38, 39): shape/diagram/real-material graphics built in this pipeline
   (Remotion, one clip per graphic via `editor.export`, then `addOverlay`; Six built them as HTML:
   `references/library/talking-head/explainer/rated/six/`), plus animated text on top (Edits' own text animations below, or
   the renderer's `label`/popup/title kinds as their own clips). More is fine: Riz deletes what he doesn't want.
10. **Sound.** `searchSoundEffects`, then for each cue `seek` + `addSoundEffect` (same parallel batch works; they run
    in order), then `setVolume`. Levels that worked: whoosh/pop/whip 0.30, notification 0.35, key clicks 0.20.
11. **Ending.** `addTransition` with only `fromId` = last clip (dissolve 1s) + `setFade fadeOut 1`.
12. **QA.** `captureFrame times=...` at every graphic, `frameSheet` (no id) across the whole edit. Look for
    clipping at the frame edge, overlap with the face or captions, and legibility on a phone.

## 4. Layout map for a centred talking head on 4:5 (canvas fractions)

- Face: x 0.33-0.67, y 0.08-0.50. Never cover it.
- Side zones: x < 0.30 or x > 0.70, y 0.05-0.40, for small items (years, labels, a site thumbnail).
- Captions ("Fade In V2"): default sits around y 0.745, and a two-line caption's second line reaches ~0.77.
  When bottom-band graphics are used, move every caption to **y 0.70** (`setTextPosition` per caption id); it
  then clears cards that start at 0.76 and still sits under the chin on 1.15x punch-ins.
- **Bottom band below the captions: y 0.76-0.91 (px 1026-1230 at 1080x1350), full width.** Best home for wide
  graphics (cards, grids, pipelines). LinkedIn's controls sit below ~0.91.

## 5. Visual language that worked (Six)

- Dark GitHub-style cards (`rgba(13,17,23,.93)`, border `#30363d`, radius 14) because the subject was GitHub: real
  product UI, not generic white boxes.
- One accent with meaning: green `#3DDC84` = the GitHub way / done; red `#FF4D4D` = the old way; orange `#FF8A5C` =
  a hand-drawn mark on real material. Caption keywords in yellow `#FFD23F`.
- Real material first: Riz's actual contribution graph (data), commit history, repo file names, the
  "consult-with-riz and claude" co-author line, the live site. Rebuild a UI as HTML with the real names when it
  needs to animate row by row; use the screenshot itself when authenticity is the point (the commit row).
- No emoji in graphics.

## 6. Taste in Edits (the full rules are in `rules/brand/taste-log.md`)

- Every element earns its place in the story; nothing for the sake of editing.
- Captions: plain, legible, keyword colour; no boxes.
- Sound: subtle, each effect tied to a graphic landing; low volume, under the voice. Keep the voice level as
  recorded (he uses a mic).
- Grade: barely there.
- Music: Riz picks it (his taste is specific: laid-back lo-fi/hip-hop). Don't guess a bed he hasn't heard.
- If Riz liked a version, keep it recoverable before changing it.
