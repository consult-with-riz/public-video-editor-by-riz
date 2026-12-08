**7 Dec 2026: the p5.brush visuals joined the process.** brush.js, capture.mjs, dump.mjs, export.mjs, audio.py and node_modules moved to `engine/toolkit/` (brush/ and audio.py); film12/13 are in `engine/toolkit/brush/examples/`. The voice (Chatterbox, assemble.py, voice/) stays here, parked.

# p5.brush + Chatterbox test: "Timing problem" (7 Dec 2026)

A 47 s vertical (1080x1920) personal-finance short made with no camera footage:
- **Visuals:** only p5.brush (standalone build, `p5.brush/dist/brush.js`, no p5.js). `sketch/film.js` draws every frame:
  a single-stroke hand-lettering alphabet, pencil/marker strokes that draw on, watercolour fills, a gentle line boil.
  Each element is cued to a word in the voice-over (`sketch/times.js`).
- **Voice:** Chatterbox (resemble-ai/chatterbox, original English model, MIT, archived Aug 2026), cloned from 17 s of
  Riz's mic audio from the test-11 footage (`voice/riz-reference-norm.wav`). `exaggeration 0.45, cfg_weight 0.3`
  (the first take, `voice/take1-fast/`, ran at 3.7 words/s against Riz's 2.8; this one is 3.3).
  Chatterbox adds Resemble's inaudible Perth watermark to everything it generates.
- **Music:** Lo-Fi 01 (Mixkit, one of Riz's yes tracks), 22 dB under, ducked under the voice.

Rebuild:
1. `HF_HUB_DISABLE_XET=1 chatterbox/.venv/bin/python voice/generate.py [line ids]`   (script in `script.json`)
2. `"../../.venv/bin/python" assemble.py`   (joins lines, word timings → sketch/times.js)
3. `node capture.mjs stills <t…>` to check frames; `node capture.mjs frames 30 47.4` for all frames
4. the ffmpeg mix in this session (voice −16 LUFS, music bed, H.264) → `out/timing-problem.mp4`
