# Toolkit: face-following reframe, cut-out, beat finder, p5.brush drawings

Joined the process on 7 Dec 2026, after test-14 ("GitHub is Google Drive for code"). Riz: "This media pipe was
actually really nice. This REMBG cutout was also nice, and you placed it at a nice place. But 2027 was lighter. Should
have been darker… And this Beat Finder was also phenomenal. And this P5.brush was also great. Overall, I loved it."

**When to use each tool** is decided up front, in the treatment's "Tools for this edit" section, from the footage
report's "Footage traits". The rules for that choice are in `rules/docs/toolkit.md`. This file covers **how**.

| Tool | What it does | Runs in |
|---|---|---|
| `facetrack.py` + `reframe.py` (MediaPipe) | Landscape footage becomes a vertical (9:16 or 4:5) main track. The crop follows Riz's face, punch-ins centre on his face, the voice is cut with 8 ms fades | `engine/toolkit/.venv` |
| `cutout_scene.py` (rembg) | Opaque segments: Riz cut out in front of a drawing (text behind him), or a split with Riz on top and the drawing below | `engine/toolkit/.venv` |
| `beats.py` (beat_this) | Beats and downbeats of a track, and the offset that puts a downbeat on a chosen moment | `engine/toolkit/.venv` |
| `brush/` (p5.brush 3.3.2 standalone) | Hand-drawn graphics in Riz's palette, drawn on the words. One see-through clip per graphic for Edits | node + headless Chrome |
| `audio.py` | Voice at -16 LUFS, music bed (ducked, offset, out point), each role sound alone, a QA mix | the editor's `.venv` |

## Setup (already done on this Mac)
- `engine/toolkit/.venv`: uv, Python 3.11, with mediapipe 1.3.0, `rembg[cpu]` and beat_this (1.3 GB). To rebuild:
  `uv venv -p 3.11 engine/toolkit/.venv && uv pip install -p engine/toolkit/.venv mediapipe "rembg[cpu]" opencv-python
  "beat_this @ git+https://github.com/CPJKU/beat_this"`.
- Models: `models/blaze_face_short_range.tflite` (here, 228 KB). rembg keeps its models in `~/.rembg/models/` (1.2 GB;
  only u2net_human_seg is needed, so the BiRefNet download can be cleared). beat_this keeps its checkpoint in
  `~/.cache/torch/hub/checkpoints/beat_this-final0.ckpt`.
- `brush/node_modules`: puppeteer-core (drives the installed Google Chrome; `npm install` in `brush/` to rebuild).

## The route (test-14, the reference build)
Everything runs from the shoot's `working-files/` folder, with `T=../../../engine/toolkit`. The usual roles still
apply: assistant editor, then director (with the tool pick), then critic, build, QA, riz-proxy, hand-over, Edits.

1. **Cut + face track.** Write `work/cut.json`: `source`, keep `ranges` (measured pauses), `zoom` steps
   `[[t_out, 1.0], [t, 1.1], …]` placed on the beats where a sentence turns, `grade` (barely there:
   `eq=contrast=1.04:saturation=1.05,colorbalance=rs=0.015:bs=-0.015`).
   `$T/.venv/bin/python $T/facetrack.py raw/<clip> '<ranges as JSON>'` writes `work/face.json`, then
   `$T/.venv/bin/python $T/reframe.py work/cut.json work/main` writes `clean.mp4`, `voice.wav` and `frames.json`.
   Transcribe `work/main/voice.wav` (faster-whisper medium.en, word times) into `work/main/words.json`, and turn it into
   `sketch/times.js` (`window.TIMES=[{w, s, e}, …]`) so every drawing is tied to a word.
2. **Beats.** `$T/.venv/bin/python $T/beats.py ../../../references/sound/music/<track>.mp3 --land <hero start>` prints
   `MUSIC_OFFSET`. Put the punch-ins and the hero scene's start on downbeats.
3. **Drawings.** Copy `$T/brush/brush.js` and `$T/brush/examples/film14.js` into `sketch/`, and add a `film.html` that
   loads brush.js, times.js and film.js. The top of film14.js is the reusable part: the palette, the single-stroke
   lettering alphabet `G` (A-Y with gaps, digits 0-2, 5, 7, % and ?; **add a glyph before you use a letter**, because
   missing letters come out garbled) and the stroke helpers. Below that come the scenes. Each element belongs to a
   named group (`NN-what` or `NN-what-optional`) and starts on its word. Check stills:
   `FILM=sketch/film.html node $T/brush/capture.mjs stills 5.5 16 28`.
4. **Segments.** Render a scene's drawing frames (`FILM=… FRAMES=work/p5-paper FROM=<start> EXCLUDE='optional'
   node $T/brush/capture.mjs frames 30 <duration>`; it refuses an incomplete run). Then:
   - Text behind Riz: `$T/.venv/bin/python $T/cutout_scene.py behind --start <s> --frames work/p5-paper --out
     work/seg-paper.mp4` plus the room fixes the frames need (`--wall-above`, `--drop …`). Look at a strip of every
     frame around hand moves before you move on.
   - Split: `… cutout_scene.py split --start <s> --frames work/p5-split --out work/seg-split.mp4 --y 1060`, with the line
     below his chin.
5. **Sound.** `FILM=sketch/film.html OUTDIR=out/toolkit node $T/brush/dump.mjs` lists the graphics and the role sounds
   the film asks for. Then `OUTDIR=out/toolkit VOICEDIR=work/main MUSIC=<track> MUSIC_OFFSET=<s> MUSIC_OUT_AT=<s>
   ../../../.venv/bin/python $T/audio.py`. `VOICEDIR` needs `voice.wav` plus `timings.json` only for `MUSIC_OUT` by word.
6. **Hand-over.** `FILM=sketch/film.html OUTDIR=out/toolkit ONLY=optional NO_MAIN=1 node $T/brush/export.mjs
   ~/Movies/Edits/<shoot>-<name>` writes the see-through optional graphics. Then copy `video-clean.mp4` (clean.mp4
   with the -16 LUFS voice), the segments (`NN-…-segment-at-MmSS.Ss.mp4`), music, sfx and captions.srt, and write
   `timeline.json` in the `editor.export` format. Render a QA mp4 from the timeline (main + overlays at their starts +
   mix), then run QA and the riz-proxy as usual.
7. **Edits.** Follow `rules/docs/edits-app.md` section 1. Captions over the cream paper must be ink (`#22332C`), set with
   `setTextStyle` per caption after `setCaptionHighlightColor`, and moved to `y 0.79` so they sit under the drawing's labels.

## What test-14 taught (keep doing / don't)
- **MediaPipe:** filter false hits from hands and the painting (keep detections within 400 px of the median x and
  200 px of the median face height). A Hanning low-pass over ~1.6 s makes the crop follow without jitter. Riz: "really nice".
- **rembg:** u2net_human_seg on the CPU takes ~1 s a frame. BiRefNet takes 20-37 s a frame on the CPU, and the CoreML
  provider hung: don't use it on this Mac. Keep Riz full size and move him down (a scaled-down cut-out shows crop
  edges). No smoothing over time, because it ghosts fast hands. A busy room leaks in (a chair, a grey wall, a
  painting): the options in `cutout_scene.py` fixed each one. A plain background needs none of them. The riz-proxy
  sent this scene back twice, so budget for a frame-by-frame check. Riz: "nice, and you placed it at a nice place".
- **Text behind him must be dark enough to hold its own** (taste log 40). The 2027 was a light, see-through coral
  marker and read too pale. Use full-strength coral or ink, two passes, no transparency.
- **beat_this:** quick on the CPU. Coffee or Tea is 103 bpm, offset 1.9 s, so a downbeat lands on the paper arrival.
  Riz: "phenomenal".
- **p5.brush:** draw on the word, and keep labels at 40-46 px in two pen passes (marker passes go splotchy at that
  size). Over a split, keep the drawing under his chin. Optional labels can land far from their subject (BUT FOR CODE
  sat far right of GOOGLE DRIVE): put each label beside the thing it names. Riz: "great".
- Edits: `generateCaptions` can time out on the first call and work on the second. A sound effect shorter than one
  frame reports an error but still lands.

## Still to build (not done yet)
- `editor.export` doesn't read this route's output yet. The hand-over in step 6 is assembled by hand to the same
  format. Folding it into `editor.export` (and the QA render into `editor.qa`) is the next engine job.
- A darker coral preset for "text behind" in film14.js (rule 40) for the next shoot that uses it.
