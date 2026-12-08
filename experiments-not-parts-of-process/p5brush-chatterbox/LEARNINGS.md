# Learnings: p5.brush visuals + Chatterbox voice

Started 7 Dec 2026. Riz's ask: "using only p5.brush … edit a video about personal finance entirely by yourself using
chatterbox for my voice … 40 to 60 seconds … so I can see the results".

## Round 1 (7 Dec): a finished mp4, outside the process (wrong)
- Built and delivered `~/Movies/Edits/experiments/p5brush-timing-problem.mp4` directly. Riz: "Why didn't this open in
  the edits app? Why didnt it follow the process?" → every video follows SKILL.md and ends as an Edits project,
  experiments included (memory: every-video-follows-process). Redone as shoots/test-12.

## Round 2 (7 Dec): through the process as test-12, delivered as an Edits project
- Footage report on a voice-only take: caught a too-fast hook (4.3 words/s), 7 clipped samples, a misheard word only an
  unprompted transcription shows ("sprint" for "spend"). Fixes: regenerate single lines (cfg 0.15-0.25, 3-4 seeds,
  keep the one an unprompted transcription hears right), `adeclip` + −1.5 dB before joining.
- Critic: brand palette only; carry drawings across sheets; a callback to the calendar; more sounds (Riz's role
  sounds on every mark, risers ending on their arrival); a full-length paper clip under the graphics; captions in ink.
- Proxy FIX: the payoff NO read as stray marks (outside the letter, pale, merged with a strike). Lesson: big final
  lettering needs its own clear space and two marker passes.
- QA by hand (editor.qa needs a Remotion plan): script check, blank frames (a fresh sheet's first frame is blank
  unless its first drawing starts under the cut), effect-over-music margins, frame count (a render died silently at
  289 frames once; capture.mjs now refuses an incomplete run).
- Export: p5.brush on a transparent canvas gives white halos (its paint mixing assumes white paper), so each graphic is
  drawn on paper and the paper lifted out (colour-to-alpha in the page); composites back at ~49 dB PSNR. One ProRes
  4444 clip per graphic; Edits respects the alpha.
- Edits: its own captions were accurate on the cloned voice; `setTextStyle` colour works on captions (ink on paper).
- What would change in the process if this joins: an engine path for "no camera" shoots (plan + QA that don't need a
  source video), p5.brush as a second renderer, Chatterbox as a voice step with Riz's approval of the likeness.

## Riz on test-12 (7 Dec 2026), verbatim
"This was phenomenal. I love it. I don't like my voice. It sounds too hard of a Pakistani accent, whereas my accent is a
bit neutral. Maybe Chatterbx is not a good one, or we can change the settings in Chatterbx. … Everything else was great."
→ The visuals and the edit landed; the voice clone over-pronounces his accent. Next: voice-only tests (settings,
reference clip, Turbo, voice conversion from a neutral read); another repo if none passes.

## Voice tests (7 Dec), `voice-tests/listen/`, same two lines, all level-matched
- A current settings (ref test-11 0:14-0:31, exaggeration 0.45, cfg 0.3): transcribed "the 28th" for "the 20th".
- B same model, new 25 s reference (test-11 1:39-2:04), exaggeration 0.3, cfg 0.5.
- C Chatterbox Turbo with reference B.
- D voice conversion: the model's built-in neutral voice reads it, ChatterboxVC turns it into Riz's voice (ref B), so
  rhythm and pronunciation come from the neutral read.
Riz (7 Dec), verbatim: "It's ok but it lacks soul. B, C D were good but they lack soul and emotions. For now, lets park it."
→ B, C and D fixed the accent; none carries emotion. **Parked.**

## Where to pick up (voice)
1. Emotion is the gap, not accent. Next tries, cheapest first:
   - D (voice conversion) from an *expressive* source: Riz reads the script himself on his phone, however rough, and
     conversion only cleans/levels it (keeps his soul), or an expressive TTS read converted to his voice.
   - Models with emotion control or more expressive delivery (see the "Repos to explore" tab in the Video Editing
     sheet, Voice rows): test each on the same two lines against `voice-tests/listen/0-your-real-voice.m4a`.
   - Chatterbox itself: higher `exaggeration` (0.7-1.0) with reference B and per-line emotion; a reference clip where
     Riz is animated, not explaining.
2. Keep the test harness: `voice-tests/make.py` (same two lines, level-matched, one "all in order" file to listen to).
3. The visuals side (p5.brush film, export, Edits build) is done and liked ("phenomenal"): reuse as is.

## What works
- **p5.brush standalone build** (`dist/brush.js`, no p5.js) renders in headless Chrome (puppeteer-core + the system
  Chrome, `--use-angle=metal`). ~30 ms a frame at 1080x1920: 1,422 frames in 43 s.
- Deterministic redraw per frame: every element re-seeded with its own seed each frame, partial polylines for
  draw-on, watercolour opacity ramps for fills; `boil = floor(t*6) % 3` added to the stroke seed gives a gentle
  hand-drawn line boil.
- p5.brush has no text: a ~20-glyph single-stroke alphabet (`sketch/film.js`, `G`) drawn with brush strokes works for
  hand-lettered keywords. Pencils (`HB`, `2B`, `pen`) read too thin on a phone at `scaleBrushes(5)`: weights ×1.5-1.8.
- **Chatterbox** (original English model) clones from 17 s of mic audio (test-11, loudnormed to −20 LUFS).
  `exaggeration 0.5, cfg_weight 0.5` ran 3.7 words/s against Riz's 2.8; `0.45 / 0.3` gives 3.3. Every word came out
  as scripted (checked by faster-whisper). Generating one line per script line, then joining with the script's own
  pauses, gives exact cue times for every graphic.

## Version that made test-12 (keep it)
p5.brush 3.3.2 (git df7e4a4), the standalone build `dist/brush.js`. The look Riz called "phenomenal" is this version; a newer
release can change how strokes and fills look, so pin it before upgrading.

## Gotchas
- Hugging Face's xet download stalled at 0 bytes; `HF_HUB_DISABLE_XET=1` downloads normally.
- zsh doesn't word-split `$VAR` or `$(…)` lists: use `${=VAR}` or `while read`.
- Moving a venv breaks its absolute paths (editable `.pth`, `bin/` shebangs); ripgrep-style search skips hidden
  `.venv`, so fix with `find … | xargs grep -l`.

## Open questions for Riz
- Does the voice sound like him? (Not checkable by Claude.)
- Captions: p5.brush can't set type; full captions would come from Edits' own caption tool or the SRT.

## Downloads (where they live)
| What | Where | Size |
|---|---|---|
| Chatterbox model | `~/.cache/huggingface/hub/models--ResembleAI--chatterbox` (shared cache) | 1.0 GB |
| Chatterbox code + Python env | `chatterbox/` here | 1.1 GB |
| p5.brush clone | `p5.brush/` here | 29 MB |
| puppeteer-core | `node_modules/` here | 54 MB |
| Chatterbox Turbo model | `~/.cache/huggingface/hub/models--ResembleAI--chatterbox-turbo` | 3.8 GB |
Frames are rebuilt each run and go to the Trash afterwards.

## test-13 voice (7 Dec): expressive neutral read → ChatterboxVC into Riz's voice
- Built-in voice read at exaggeration 0.65 / cfg 0.3, 3 seeds per line, converted with reference B; picked per line by
  an unprompted transcript (all words), pace and pitch movement. Lines then slowed with atempo: first 0.82, twenty 1.0,
  where 0.96, nojob 0.90, give 0.82, cushion 0.87 (expressive reads ran 3.5-4.4 words/s; Riz talks at 2.8).
- The neutral reader is American: "mum" comes out "mom". Pitch movement (12 st) is higher than Riz's own (7.8), so
  pitch range does not measure "soul": only Riz's ears can.
- Key words dipped ~9 dB ("one", "ten", "touch"): gentle compression before loudnorm; faint room tone under pauses.
- Export: the first export.mjs run for test-13 exited early (error cut off); a re-run produced all 40 pieces. If it happens again, capture the full log.

- Edits: `setCaptionHighlightColor` resets caption text colour. Set the highlight colour first, then `setTextStyle` colour on each caption.
- test-13 shipped to Edits 7 Dec ("The money never had a job", 29 s): critic + proxy (FIX → SHOW) as in test-12.
