# Nuance: tutorial/screen-demo

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
A person stops because the first frame shows a result they want ("this makes any screen recording look
professionally edited"; a selfie turned into a drone shot). They stay because each step is short and they can see
exactly where to click. They save and share it because they will use it. For Riz that means a real n8n workflow or
Claude setup that a founder could copy. They scroll away the moment they can't read the screen, when the cursor
wanders through loading and waiting, or when it feels like a vendor demo.

## Director
- **Arc:** the result in the first second (the output, not the tool's homepage) → what it is, one line → 3-5 steps,
  each one action and its visible effect → the result again, now earned → stop. "That's it" is the ending; no
  comment-for-access line.
- **Hero moments:** two. The first-frame result and the step that surprises (the one click that does the hard
  part). Everything else is support and stays quiet.
- **Cold open (Instagram):** the output, full frame, with Riz's claim over it. 01 is the extreme: prompt → result
  pairs under 2s, six cuts in the first 3s. 02 holds one frame for 4s. Riz's version sits between: the result, then
  the first step, by 2s.
- **Length:** refs sit at 10-54s (median 53s). A trick or a single prompt fits in 10-20s (01). A walkthrough runs
  35-55s and only if every step shows something change. LinkedIn: 45-75s, same steps, longer holds.

## Critic: what "earned" means here
- **Fits:** the screen recording itself, cropped and zoomed to the action: the field being typed in, the node being
  connected, the output appearing. A highlight on real UI (a coral hand-drawn circle or underline via `Mark`, drawn
  around the actual button) when the eye needs to find something. Step numbers as small stickers in Riz's palette,
  only if there are 3+ steps. Riz as a cut-out at the bottom of the frame over the screen (02 does this; it reads as
  a person, not a webcam window), or cut to his face for one line of emphasis (03).
- **Never here:** a full desktop or a laptop mock-up shrunk into 9:16 so the UI is unreadable (03 does this; it is the
  "polished" ref and its screens are illegible on a phone); a gradient wallpaper behind a floating window; white
  rounded caption boxes (02 uses them; we don't); a fake UI rebuilt in Remotion when the real one can be recorded;
  Vox-style shape graphics for a step (a step is shown, not illustrated). A shape graphic is earned only for a
  number the screen can't show (time saved per week).
- **Tone limits:** plain and helpful. One strong claim at the start, backed by what follows. No "insane", no "this
  changes everything".

## Editor
- **Rhythm:** the refs split into two edits. Fast trick (01): 14.58 cuts per 10s, 0.72s median shot, 40% punch-ins,
  intensity 69. Calm walkthrough (02, flagged as the odd one out): 2.58 cuts per 10s, 2.7s median, no punch-ins,
  intensity 18. 03 sits between at 4.49 per 10s, 1.63s median, 21% punch-ins. Default for Riz: 03's rate with 02's
  readability. Cut every wait, load and spinner; never cut mid-action so the viewer misses the click.
- **Camera moves:** the zoom is the main move. Crop to the active area at 1.6-2.5x, ease in over ~0.4s, hold while
  the action happens, ease out before the next step. One zoom per step, not per click. No shake, no impact zoom on
  UI. Today the renderer zooms per shot (`zoom`, `push`), so split a recording into shots per step; a cursor-follow
  zoom is a new template and needs Riz's approval.
- **Readability on a phone:** UI text should be at least the height of a caption word at 9:16. If it isn't, zoom
  further or crop tighter; a full screen is shown at most once, for under a second, as orientation.
- **Transitions:** plain cuts between steps (they are on the beat 36-47% of the time). A quick zoom-blur from the
  result back to step one. No glow, no whip: the screen is the continuity.
- **Captions:** voice captions sit in the middle band (02) or bottom (01, 03), mixed case. On Riz's edits put them
  where the UI isn't: usually above Riz's cut-out and below the zoomed area. 3-7 words, readable, no box.

## Sound
- **Music:** a light bed with a steady pulse (refs 112-172 bpm), far under the voice. In a no-voice trick (01) it
  drives the cuts.
- **Effects that fit:** a soft mouse click on the click that matters in each step; a quiet keyboard run under a
  typed prompt; a small pop when a highlight or step sticker lands; a short ding when the output appears. Refs put a
  sound on 21-47% of cuts; stay near the low end.
- **Never here:** whooshes on every step cut; booms or impacts on UI; a click on every mouse move (it becomes noise);
  a boing.

## QA: what a human notices first when this is wrong
1. They can't read what's on the screen.
2. The zoom lands after the click, so they miss what happened.
3. Riz's face or a caption covers the button being clicked.
4. Dead time: a loading bar, a spinner, the cursor searching.
5. Clicks sound on every cut and turn into a metronome.

## Overrides of upstream defaults
- **Real material over motion graphics.** Upstream wants Vox-style graphics where a number or idea needs to be seen.
  Here the screen recording is the material and carries nearly every beat; a shape graphic appears at most once, for
  a number the screen can't show. Reason: a tutorial is trusted because you watch it happen.

## Evidence
`refs/01` (@cindiezhu, phone prompt → result, no voice, 10s), `refs/02` (@alassafi.ai, GitHub repo, cut-out face,
54s), `refs/03` (@kevinstratvert, Copilot in a laptop frame, paid partnership, 53s); `measured/fingerprint.md` (no
LinkedIn-tagged fingerprint), `measured/recipe-instagram.md`, `measured/recipe-linkedin.md`; transcripts in `measured/analysis/`.

## Test next time
- The zoom level that keeps n8n nodes readable without losing where you are on the canvas.
- Cut-out Riz over the screen vs a split (face top, screen bottom): which reads better at 9:16 and 4:5.
- Whether click sounds help on LinkedIn or should go.
