# Nuance: talking-head/podcast-clip

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
A podcast clip feels like overhearing two people at the next table. People stop for a question they want answered
("How long does it take to spot a psychopath?" "About five seconds.") or a line that sounds like it was not meant
for a camera ("Uncle Randy sucks. He's always gonna suck."). They stay for the exchange: the other person's face,
the pushback, the laugh. They share it for the one line. They scroll away when the clip starts mid-thought ("like
I said earlier..."), when the cutting ping-pongs on every sentence, or when it looks like a studio's promo.

## Director
- **Arc:** the question or the strongest line (0-3s) → the context, briefly → the answer building → the payoff
  line → a button: the listener's reaction, a laugh, a short reply. Then end. The reaction is part of the arc,
  not decoration.
- **Hero moments:** two or three. The payoff line, the best reaction, and, if the guest names a tool or a
  document, the real thing on screen (02's "Download Claude" page, full screen for 3s).
- **Cold open (Instagram):** the question plus the shortest killer answer (05's "About five seconds."), then cut
  back to the start of the exchange. On LinkedIn, open on the question with a title held at the top.
- **Length:** refs run 57-131s (LinkedIn typical 114s, Instagram 103-131s). That is long for Riz: aim for 45-75s
  on Instagram and 60-110s on LinkedIn. Cut whole tangents, not the pauses inside a good answer.

## Critic: what "earned" means here
- **Fits:**
  - A title as a question or a claim at the top for the first 2-3s (01, 02, 04; title card on 75% of the LinkedIn
    refs), in Montserrat on the footage, not in the white boxes the refs use.
  - The guest's name and one credential once, early (04): name in Fraunces italic, credential in Geist Mono.
  - Speaker colour-coded captions (03's blue and orange): Riz in cream, the guest in white, so a muted viewer
    knows who is talking.
  - Real material when the guest names something real: the product page, the screen, the document.
  - A stacked two-shot (top/bottom) when both people matter at once: the question and the face hearing it.
- **Never here:** show logos and watermarks; glitch, scanline or hologram treatments (05's red scan-line
  b-roll); several fonts at once; Vox graphics for every claim the guest makes; stickers on the guest; emoji;
  stock b-roll as illustration. The guest is the material.
- **Tone limits:** the guest is the hero. Riz's role on screen is the listener: one reaction, one follow-up. Comedy
  comes from the room; nothing is added to make a line funnier than it was.

## Editor
- **Rhythm:** the LinkedIn refs agree: 1.92 cuts per 10s (1.57-2.64), median shot 3.35s (2.8-4.6), and most cuts
  are a change of camera, not a jump (new-shot share 0.62). Instagram ranges from 1.99 (03) to 6.63 (05) per 10s.
  Pauses over 0.4s stay in: 15-18 per reel. For Riz: Instagram 2.5-4 cuts per 10s, LinkedIn ~2. Hold a great
  answer: 04 holds one shot 17s and 01 holds 10s.
- **Camera moves:** cut on a change of speaker and on a reaction, never on a timer. With one wide camera, crop
  singles A and B plus a stacked two-shot. A slow push across the guest's best line; punch-ins rare (0 on the
  LinkedIn refs). An impact zoom only on a real laugh.
- **Transitions:** plain cuts. A conversation has no section changes to mark. A rise-in for real material and
  back is the only move. Glow, whip, zoom blur and flash never; the stacked layout coming in is change enough.
- **Captions:** Instagram 4 words, ~1s each (both refs agree), colour by speaker. LinkedIn ~6 words, sentence
  case, lower band. Keep captions at chest height, clear of mics and hands.

## Sound
- **Music:** a low bed or none. It drops out under the payoff line so the room tone carries it. Level the two
  voices to each other first; a jump in loudness between speakers is the first thing a listener hears.
- **Effects that fit:** very few. A soft pop when the title or the name lands; a soft click or short swoosh when
  real material rises in and leaves.
- **Never here:** boings, bells, impacts on reactions, laugh tracks, record scratches, risers, whooshes on cuts.
  The reaction on a face is the effect.

## QA: what a human notices first when this is wrong
1. It's unclear who is talking: the caption colour or the shot is on the wrong person.
2. The reaction shot comes late, after the face has already moved on.
3. Levels jump between speakers, or the room tone drops out between cuts.
4. The clip opens on a reference to something earlier, so the viewer feels they joined late.
5. The pauses have been cut so hard the conversation sounds rehearsed.

## Overrides of upstream defaults
- **Instagram pattern breaks (taste log 4):** here the pattern break is a change of speaker or a reaction, not an
  added zoom or transition. Reason: added moves make a conversation look staged.
- **Sound design on punchlines and reveals (taste log 13):** the guest's best line gets no effect; at most a pop
  for a title. Reason: it is someone else's line in someone else's room, and a sound puts the editor in it.

## Evidence
`refs/01-05` (Adam Grant / Kristen Bell, Allie K. Miller, Simon Sinek / Rob Lowe, Mel Robbins / Morgan Housel,
Diary of a CEO), `measured/fingerprint-instagram.md` (03, 05), `measured/fingerprint-linkedin.md` (01-04), recipes, transcripts in
`measured/analysis/*-words.json`. Contact sheets: 8 frames per reel. Every reference is a multi-camera studio production;
none matches what Riz is likely to shoot.

## Test next time
- Riz's own clips will often be one or two cameras, or a walk. Do cropped singles from one wide hold up?
- Speaker colours: cream vs white may be too close on a bright frame; coral for Riz may be clearer.
- Does the button (the reaction after the payoff) loop well on Instagram, or should the clip end on the line?
