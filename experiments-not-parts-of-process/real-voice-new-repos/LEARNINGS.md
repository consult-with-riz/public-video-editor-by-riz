# Learnings: real voice + new repos (test-14, 7 Dec 2026)

**JOINED the process, 7 Dec 2026.** Riz: "This media pipe was actually really nice. This REMBG cutout was also nice,
and you placed it at a nice place. But 2027 was lighter. Should have been darker… And this Beat Finder was also
phenomenal. And this P5.brush was also great. Overall, I loved it… Package the learnings for this so we can do this
going forward." The code is now in `engine/toolkit/` (how-to and these learnings in its README.md), the choice of tools
in `rules/docs/toolkit.md`, "darker" in taste log 40. test-14's working files moved to `shoots/test-14/working-files/`
(work/, sketch/, out/toolkit/). What follows is the history as written during the experiment.

Riz was away and gave a free hand. Video: shoots/test-14 ("GitHub is Google Drive for
code", Instagram 9:16, 40.6 s, his real voice and footage from the test-11 take).

## What each repo did
| Repo | Used for | Verdict so far |
|---|---|---|
| MediaPipe Tasks FaceDetector (blaze_face_short_range, `models/`) | 4K 16:9 → 9:16 crop that follows his face; punch-ins centred on the face | Works well. False hits (hands, the painting) need filtering: keep detections within 400 px of the median x and 200 px of the median height. A Hanning low-pass over ~1.6 s makes it follow, never jitter. `facetrack.py`, `reframe.py`. |
| rembg | Cut Riz out so the hand-drawn "2027" sits behind him (paper scene, 5.1-8.6 s) | Usable with cleanup. **u2net_human_seg on CPU** (~1 s a frame). BiRefNet was 20-37 s a frame on CPU and the CoreML provider hung: don't use it on this Mac. `compose.py paper`. |
| beat_this (final0, CPU) | Beats/downbeats of the music bed (Coffee or Tea ≈ 103 bpm) | Works, quick. Used to offset the music 1.9 s so a downbeat lands on the paper arrival. Beats saved in `work/beats-*.json`. |
| p5.brush 3.3.2 | Paper drawings (2027, Drive → repository split), optional labels | Same engine as p5brush-chatterbox; added glyphs B, C, L, U, 7. |

## rembg mask cleanup (what the proxy caught, two FIX rounds)
1. Raw masks give blobs, ghost hands and a crop edge if Riz is scaled down. Fix: keep him full size, moved down 320 px
   so the torso runs off the frame.
2. **No temporal smoothing (EMA)** of masks: it ghosts fast hands.
3. The room leaks in: the office chair beside his beard, the grey wall above his hair, the dark painting next to the
   hair. What fixed it, per frame: drop low-colour pixels where they can't be him (grey wall above the face; dark and
   grey pixels in a box right of the beard), a morphological **opening** (31 px ellipse) to cut thin necks, keep the
   **largest piece**, then AND back with the un-opened mask (dilated) to keep fine hair edges.
4. While the head moves in the first frames, AND the mask with a settled frame's head shape **moved to follow his body
   centre** (the centre measured below the hair, where the painting can't affect it).
5. These boxes are tuned to this room and framing. A new shoot needs them re-measured, or a better model on a GPU.
   Check 0.5 s around every hand move frame by frame. The strip view (`work/fix-check.png` style) is how the artefacts
   were found.

## Split layout
The line between Riz (top) and the drawing (bottom) must sit below his chin (y 1060), not through the mouth. Labels at
46 px in two pen passes read; marker passes look splotchy at that size.

## If this joins the process (not agreed)
- MediaPipe reframe → `engine/` as an auto-reframe step for 16:9 footage going to 9:16 (the strongest candidate).
- beat_this → a music-offset helper next to the music picker.
- rembg text-behind-subject → only with the cleanup above and a frame-by-frame QA step; a static background is much easier.

## Downloads (to clear if dropped)
- `.venv` here: 1.3 GB (mediapipe, rembg, beat_this, torch).
- `~/.rembg/models/`: 1.2 GB (u2net_human_seg, plus the BiRefNet that was tried; BiRefNet alone can go), `~/.cache/torch/hub/checkpoints/beat_this-final0.ckpt` (80 MB with the torch cache).

## Edits project notes
- White Edits captions vanish on cream paper. `setTextStyle color #22332C` on just the captions over the paper works
  per caption (after `setCaptionHighlightColor`, so the coral stays). `setTextPosition y 0.79` keeps them under the
  drawing's labels.
- `generateCaptions` timed out on the first call and worked on the second.
- A sound effect shorter than one frame (the 30 ms cut-hit at the very end) errors on add ("durationBelowMinimum") but
  still lands. Move it as usual.
