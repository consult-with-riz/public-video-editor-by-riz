# Nuance: talking-head/split-frame

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
People stop because the top of the frame shows something they have not seen yet, before anyone speaks: humanoid
robots in a ring, a lab bench covered in hand-tracking overlays. They stay because the picture keeps changing every
second or two while one calm voice explains what it means. They share it because it is news and Riz has a take on
it. They scroll away when the top half is logos on white cards and stock footage, or when the face is the only
thing moving. In this type the material is the show and Riz is the guide.

## Director
- **Arc:** the visual hook, full frame, no face (04 opens on the robot fight; 02 on the tracked lab bench), 0-2s →
  Riz's half comes in with the claim → 3-5 beats, each with new material on top → why it matters (Riz's own
  angle: what it means for a founder, for Soch's kind of work) → end on Riz, full frame, one line. No follow-card
  collage (02 and 04 share it: an agency template).
- **Hero moments:** two or three. The hook visual, the hero number shown on its source (01's "7 BILLION" over the
  real pricing table; 04's "$1.4 MILLION" on the gold belt), and one proof (the article, the post, the demo).
- **Cold open (Instagram):** the most striking real footage of the story, with no face and no title. Riz's first
  line can start over it.
- **Length:** refs sit at 35-103s (typical 66s). Aim for 45-75s. A story with only two things to show is 35s.

## Critic: what "earned" means here
- **Fits:**
  - Real material on top: screen recordings, the actual article, the product UI, the real footage of the event.
  - The hero number typed over its source in Montserrat 900, not on a blank card.
  - A Vox-style built graphic only where no footage exists (01's ring of 600+ model logos around a centre is
    the right idea: it shows scale).
  - A full-frame Riz shot for his opinion: the layout change marks "this is my take", not just "this happened".
  - Marks on the material (a circle on the key line of the article, an underline on a price).
- **Never here:** stock footage that is not the thing (02's generic lab b-roll); neon number cards and strobing
  glows (03); white cards with a logo and one word for every line (01's weak beats, a literal echo); political
  bait in the hook; "5 crazy things you need to know" hype framing; a comment-keyword CTA.
- **Tone limits:** newsy and curious, a little sceptical. Riz is the friend who read the whole article, not a
  hype account. No "insane", no "crazy" in titles.

## Editor
- **Rhythm:** the Instagram refs agree: 5.61 cuts per 10s (3.95-7.02), first cut by 1.9s, one cut in the first 3s
  in every reel, median shot 1.75s, new-shot share 0.56. Most of those cuts are the top half changing; Riz's half
  is one take with jump cuts (share 0.43). Speech ~194 wpm, pauses over 0.4s about 1 per reel.
- **LinkedIn:** there is no calm reference. The LinkedIn fingerprint reuses the same reels (6.32 cuts per 10s,
  intensity 51-55), so take LinkedIn pacing from `measured/recipe-linkedin.md`: roughly 3-4 changes per 10s on top, longer
  holds on proof.
- **Camera moves:** Riz's half stays still (punch-in share 0.01). Movement lives on top: a slow push on stills,
  a pan down an article, a crop into the key line of a screen.
- **Transitions** (top half; chosen per section, never cycled):
  - **Plain cut on the beat** between pieces of material inside a beat.
  - **Zoom blur** or a short **whip** between news beats (point one to point two).
  - **Layout change** (split to full-frame Riz) as a clean cut when he gives his take.
  - **Glow** and **flash** never; 03's strobes are the clearest "template" tell in the set.
- **Captions:** on the seam, middle band (all refs agree), 2-6 words, ~0.6s each, no highlight words (all refs
  agree on zero). Big numbers belong in the top half on their source, not in the caption.

## Sound
- **Music:** a driver here, not a bed: all three Instagram refs sit at 144 bpm with ~0.68 of cuts on the beat.
  Ducked well under the voice. On LinkedIn, the same track lower, or a calmer one.
- **Effects that fit:** whooshes on top-half section changes (not on every material swap); a click or tick when
  UI or a number appears; a soft impact when the hero number lands; a pop when a mark lands on an article.
- **Never here:** boings, bells, laughs, cartoon sounds (this is news, not a bit); risers into every beat; a
  sound on every top-half cut (the refs measure 0.56 sound-hit-on-cut; keep it to section changes and heroes).

## QA: what a human notices first when this is wrong
1. The top half is generic: stock, logos, or a card with one word on it.
2. Two things to read at once: a caption on the seam and text in the top half fighting for the eye.
3. The hero number appears as plain type instead of on its source.
4. The top half changes off the beat, or so fast a screenshot cannot be read.
5. Riz's half looks pasted in: different grade, or a hard, unmatched edge at the seam.

## Overrides of upstream defaults
- **Covering the footage (AI tells 4):** half the frame is given to material for most of the reel, by design.
  Reason: in this type the material is the show and Riz's face is the narrator; full screen is still kept for
  the hook visual and for Riz's own take.
- **LinkedIn energy (platform):** no LinkedIn reference exists for this type, so the platform profile sets the
  calm and every LinkedIn split-frame should be treated as untested.

## Evidence
`refs/01-04` (Nick Saraev, Rowan Cheung, Vaibhav Sisinty, Greg Isenberg), `measured/fingerprint-instagram.md` (01-03),
`measured/fingerprint-linkedin.md` (01-04, same energy), recipes, transcripts in `measured/analysis/*-words.json`. Contact sheets: 8
frames per reel. None measures clean (intensity 51-55).

## Test next time
- Can Riz source enough real footage for a Soch story (a client workflow, a launch) to fill the top half?
- Does a full split for 60s feel like his, or should the face half come and go more (04 drops it for long runs)?
- Find one calm split-frame reference for LinkedIn before the first LinkedIn edit.
