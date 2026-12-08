# Nuance: cinematic/narrative-voiceover

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
Someone tells you a story in your ear while the pictures show it happening. People stop for the first line (a
question, or a premise like "Day 1 of 100 following the orders of an AI"). They stay because the voice keeps
moving and every sentence has a picture. They share it because the story turns, and the turn is about them too.
They scroll away when the footage only decorates the voice, or when it sounds like a motivational speech.

## Director
- **Arc:** the first line, spoken over the first frame (0-2s) → the situation, fast (2-10s) → the turn, one line
  that changes the meaning ("this was not a random command"; typing "I quit") → what it means (short) → the
  closing line over a wide or a held shot. The refs do not end with a lesson; 01 ends on "99 days to go".
- **Hero moments:** two. The turn, and the last line. The turn gets the strongest picture and the music change.
- **Cold open (Instagram):** none in the usual sense. The first spoken line is the hook, at 0s in every voiced ref.
  Write that line first; if it does not stop a scroll on its own, the piece is not ready.
- **Length:** voiced refs run 11.4s and 39.4s. 25-45s for a story with a turn; 12-15s for one thought.
- **The script is the edit.** Riz's voiceover is written and recorded before cutting. Short sentences, his
  cadence, no wrap-up line.

## Critic: what "earned" means here
- **Fits:** a shot for every sentence, often literal (says "run", shows running; says "glasses", shows a macro of
  the glasses); key phrases set large but placed in the world (projected onto a wall, tracked behind a runner,
  shown in a HUD green on the glasses, "Welcome to DAY 1" on the bedroom wall); in-world time stamps ("3:08 P.M.",
  "14:15"); real screens (the resignation email in 03, real UI); a recurring object (03's alarm clock).
- **Never here:** Vox-style dot grids or charts (wrong register, this is a story, not an explainer); Gen Z
  stickers; emoji; boxed captions; a big word floating on top of the frame with no relation to the space.
- **Tone limits:** honest, not inspirational. For heavy material (the Bolt story, being tired, quitting) the edit
  gets quieter, not more dramatic: no hits, no slow-motion crying. No motivational last line, ever.

## Editor
- **Rhythm:** faster than the notes guessed. Voiced refs cut 8.89 and 11.38 times per 10s (median shot 0.88s,
  0.63s) under a voice at 179-191 words per minute covering 84-93% of the reel. Cut on the voice's phrases, and
  on the beat where they agree (0.57-0.77 of cuts on beat). Slow down only at the last line.
- **Camera moves:** shots are mostly static (83-88%), framed with care; punch-ins rare (0-14%). Movement comes
  from the subject. A slow push on the last shot is allowed.
- **Transitions:** plain cuts, nearly always. A **match cut** where an object recurs (the clock, a screen). A
  **speed ramp** or quick time-lapse for a time skip ("after seven hours"). A **whip** at most once, at the turn.
  No glow, flash or zoom blur: they break the "this is real" feeling.
- **Captions:** two layers. A small subtitle line, centred, 4-6.5 words, 0.6-1.4s, mixed case, lower middle (03 is
  cinema-subtitle size, 68px). Plus 3-5 key phrases large, set into the space. The highlight colour in 01 is a
  warm yellow (#ffe080): use brand amber.
- **Grade:** consistent across shots; 03 is letterboxed and muted. Letterbox only for the reflective version.

## Sound
- **Music:** a bed with a pulse, 112-136 BPM, under Riz's voice. It changes at the turn (drops out for a line, or
  lifts) and swells under the last line.
- **Effects that fit:** foley from the world: a keyboard, a clock tick, footsteps, a gas hob igniting; a soft
  **whoosh** when a key phrase moves into the space; a **riser** into the turn; a cut to silence on the turn line.
- **Never here:** pops, boings, bells, rimshots, impacts on words. Nothing that winks at the viewer.

## QA: what a human notices first when this is wrong
1. A sentence plays over a shot that has nothing to do with it. The viewer stops believing the story.
2. The voice sounds like a different room from shot to shot, or the music climbs over it.
3. The large type floats on top of the picture instead of sitting in it.
4. The turn arrives without any change in picture or music, so it does not feel like a turn.
5. The ending tells the viewer what to feel.

## Overrides of upstream defaults
- **Literal echo (AI tell 1):** relaxed for 3-5 key phrases. Here the voice is the story and setting its key
  phrases in large type is the genre (ref 01). They are allowed only when placed in the shot's space (behind a
  subject, on a surface, as in-world UI), never on a card, and never more than five.
- **Grade (rule 16):** slightly stronger is allowed. Footage from many places needs one look to hold it together;
  the refs sit at contrast 36-65, warmth 6-27. Still natural skin, no vignette, no teal-and-orange.
- **Sound on graphics (rule 13):** a key phrase does not need a sound; foley carries it.
- **Poppy Gen Z titles (rule 9):** toned down; cinematic type instead.

## Evidence
`refs/01` (@_lucasrizzotto, "Day 1 of 100"), `refs/03` (@prabhhaattt), `refs/02` (@jxframes, no voice: the
fingerprint marks it the odd one out at 26%, and it reads as quote-over-broll); `measured/fingerprint-instagram.md`,
`measured/recipe-instagram.md`, `measured/recipe-linkedin.md`, `measured/analysis/01-captions.jpg`, transcripts in `measured/analysis/*-words.json`.
No LinkedIn references.

## Test next time
- Whether Riz records the voiceover separately (clean) or it is taken from the footage.
- How many in-world key phrases our renderer can place convincingly (tracking, depth) before they look fake.
- Whether 9-11 cuts per 10s suits Riz's slower, punchier delivery, or he needs 5-6.
