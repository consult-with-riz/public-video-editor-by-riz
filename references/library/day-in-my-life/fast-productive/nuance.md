# Nuance: day-in-my-life/fast-productive

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
A whole day squeezed into 15 seconds that feels good to watch. People stop because the first second already moves
(a title over flashing clips, or a satisfying sound). They stay because every cut lands on the beat with a
satisfying sound, and the rhythm itself is the pleasure (ref 01 has no face and no words). They share it because it
makes a full day look doable and a little enviable. They scroll away when the cuts drift off the beat, when a shot
holds while nothing happens, or when it turns into bragging ("look how busy I am").

For Riz the content is a founder's day in Tallinn: coffee, laptop, a client call, a build in n8n, a walk, the gym,
dinner. The edit has to make ordinary tasks feel crisp, not important.

## Director
- **Arc:** a title over flashing clips, or the first strong action sound (0-1.5s) → 6-12 tasks in time order, one
  shot or a two-shot mini-sequence each → one closing beat that ends the day ("good night!" over a lamp, ref 02). No
  stat at the end unless the day really produced one (a signed client, a shipped workflow); then that is the single
  hero.
- **Hero moments:** one or two. The opening title and, if there is one, the day's real result shown at its source
  (the Slack message, the signed proposal, the live workflow). Every other task gets the same small label.
- **Cold open (Instagram):** the title is the cold open. Ref 02 opens a frame that grows from a strip to full screen
  while 3-4 clips flash behind "mini vlog" in under a second. Do not open on a talking head.
- **Length:** references sit at 11.5-14.5s. Keep Instagram at 12-20s. Past 20s the pace becomes tiring, not crisp.

## Critic: what "earned" means here
- **Fits:** a big poppy opening title in brand type (Montserrat 800, stacked, with a small Fraunces italic word
  beside it, ref 02's "A Day / mini vlog / In My Life"); a time stamp plus a 1-3 word task label on each task (time
  left, label right, small, ref 02: "12:45pm · Grocery Store"); split screens and two-panel layouts for a task with
  two halves (ref 02's grocery collage); one small fixed label for the whole reel (ref 01's "Routine"); the day's
  result as real material.
- **Never here:** Vox-style motion graphics (no time to read them); a running clock or counter in the corner (a
  counter for its own sake); stickers or emoji on every task; marks or arrows; long sentence captions; a list of
  achievements at the end.
- **Tone limits:** light and a bit self-aware, never hustle-bro. No "5am grind", no "while you were sleeping". One
  wink is fine (a coffee count, a cat interrupting the call).

## Editor
- **Rhythm:** median 12.4 cuts per 10s across the refs (range 4.8-19.9; the refs disagree); median shot 1.17s
  (0.5-1.83). Both refs agree on the beat: 0.89 of cuts land on it, and a sound hit sits on 0.87 of cuts. Tempo
  129-136 bpm. Pick one of two modes and hold it: ASMR mode (ref 01, about 1.8s per shot, each cut on a natural
  sound) or montage mode (ref 02, 0.5s per shot, cut on every beat). Static shots dominate (0.54), no handheld shake.
- **Camera moves:** none added to most shots. Top-down and locked-off framings carry the type. One punch-in at most,
  on the result. Speed ramps only to compress a long task (two hours of building into 1s of screen time-lapse),
  at most once per reel.
- **Transitions:** plain cuts on the beat are the default. Match cuts from action (a hand leaves frame, the next
  shot starts with a hand entering) where the footage gives them. A frame that grows from a strip, or a two-panel
  wipe, for the opening title only. One whip is allowed where the day changes place (home to office). Never a glow,
  zoom blur or flash on ordinary cuts.
- **Captions:** no speech captions (ref 02's "speech" is song lyrics). Task labels sit in the upper-middle band,
  one per task, on for the length of the task; mixed case; time first.

## Sound
- **Music:** the driver. An upbeat track at 129-136 bpm with clear beats, cut to it. In ASMR mode the music sits
  low and the natural sounds carry the rhythm.
- **Effects that fit:** foley from the action itself, on the cut: a pour, a kettle click, a keyboard burst, a
  laptop closing, a sizzle, a zip, a door, a barbell set down. Use the real sound from the clip first; add a clean
  foley sample only where the clip's sound is weak. A soft swoosh on the one whip.
- **Effects that never fit here:** cartoon sounds (boings, pops on labels), bells, risers, trailer hits, a ticking
  clock under the time stamps.

## QA: what a human notices first when this is wrong
1. A cut lands off the beat. In this type one late cut is felt by everyone.
2. A shot holds on nothing happening (typing that doesn't change, a still screen). Every shot shows an action.
3. Labels are hard to read at this speed: too many words, too small, or moving around the frame.
4. It reads as bragging: too many work shots, a stat list at the end, or hustle words.
5. The sounds feel added on top instead of coming from the action.

## Overrides of upstream defaults
- **Sound on every cut (AI tell 11):** overridden. The refs put a sound on 0.87 of cuts; here the sound is the
  rhythm. It must be the action's own sound (or matching foley), never a whoosh or pop added because a cut happened.
- **Motion graphics (rule 11):** none. There is no proof beat that needs explaining, and nothing is on screen long
  enough to read one.
- **LinkedIn cut cap (4.5 per 10s) and sound-hit cap (0.4):** overridden for this type, because pace is the whole
  promise. On LinkedIn cut at about 6-8 per 10s, keep foley hits on the cuts, and add one written line of context at
  the start. The LinkedIn recipe's "calm" wording and its bans on speed ramps and sound on cuts do not apply here;
  `rules/platforms/linkedin.json` (energetic, a notch below) is the source.
- **LinkedIn length (30s minimum):** this type does not stretch. Post at 15-25s, or don't make a LinkedIn version.
- **Grade:** no override. Ref 01 is heavily graded (saturation 148, deep shadows); do not copy it. Keep rule 16
  and get the punch from the cutting.

## Evidence
`refs/01` (@smitzlean, ASMR routine, no face) and `refs/02` (@celfstudies, "mini vlog" with time stamps), contact
sheets of eight frames each plus a ten-frame sheet of ref 02's opening second, `measured/fingerprint-instagram.md`,
`measured/recipe-instagram.md`, `measured/recipe-linkedin.md`. There is no LinkedIn fingerprint. Two references only, and they
disagree on pace; confidence is lower than for aesthetic-slow.

## Test next time
- ASMR mode or montage mode for Riz's footage? It depends on whether his clips have good natural sound.
- Does a founder's day work without his face or voice at all, or does it need one line from him?
- Is the LinkedIn override right, or does Riz want this type kept off LinkedIn?
- Ref 01 is encoded sideways (the whole frame, label included, is rotated 90°). Do not copy that; it is either an
  upload mistake or a "turn your phone" gimmick.
