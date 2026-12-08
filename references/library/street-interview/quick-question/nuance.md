# Nuance: street-interview/quick-question

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
One stranger, one question, one honest answer. People stop because the question is on screen in the first second
and they answer it in their own head before the stranger does. They stay to find out if the stranger agrees with
them, and for the turn: the line nobody expected ("we just sold it to Pepsi", "people say I'm too loud"). They share
it to say "this is me" or to argue in the comments. They scroll away when the answer takes too long to start, or when
the edit makes the stranger the joke. The stranger is the show; the edit is a good microphone.

## Director
- **Arc:** the question (0-2s) → the take in one line (by ~3s) → the reasoning, in the stranger's words (15-40s) →
  one follow-up question that goes deeper → the best line → hard cut. No outro, no host summary.
- **Hero moments:** one or two. The take itself, and the turn (a reveal, a number, a confession). Nothing else is a hero.
- **Cold open:** the question is the cold open. Only if the question is weak on its own, lead with the turn line
  (≤1.5s), then the question. Never a montage of best moments: the viewer has to answer first.
- **Length:** the references run 62-212s (median 72s; 02 at 212s is padded). Keep Instagram at 35-60s. Cut the
  second follow-up before cutting the reasoning; the reasoning is why people stay.

## Critic: what "earned" means here
- **Fits:** the question as the first caption, larger and mid-frame, then answer captions smaller and lower (01 does
  exactly this); a mic flag in Riz's colours as the only branding; the physical question card in hand, if the series
  uses one (real material, and it is the hook); the turn's number carried by the caption and a punch-in, not by a graphic.
- **Never here:** Vox-style motion graphics or full-screen anything (they cover the one face the reel is about);
  stickers, emoji or marks on the stranger; reaction memes; a name card or job label on screen; a show title card;
  captions that editorialise ("😭", "bro said") on what the person said.
- **Tone limits:** the stranger is never the punchline. If an answer is odd, leave it plain; the edit does not wink.
  Comedy comes from what they say and from Riz's reaction, never from an effect pointing at them. On a serious answer
  (02 turns to famine), drop the music and keep the cut plain.

## Editor
- **Rhythm:** the references cut 1.76-5.15 times per 10s (typical 3.88), median shot 2.2s (0.98-4s). 01 is one
  framing held for 62s with jump cuts only (jump-cut share 0.91); that is the baseline. Aim for 3-4 cuts per 10s, all
  of them jump cuts that remove pauses inside the answer. Words per minute sit at 175-210; pauses over 0.4s at 8-31.
  Remove every pause except the one before the turn.
- **Camera moves:** with one camera, alternate a 1.0x / 1.15x punch-in on cuts (03: punch-in share 0.57) so the jump
  cuts feel intended. One impact punch-in (to ~1.3x) on the turn line. With two cameras (02), cut to the listener only
  for a real reaction.
- **Transitions:** plain cuts only. No glow, whip, zoom blur or flash: there is no section change in one answer, and a
  transition between the question and the answer slows the hook.
- **Captions:** on for the whole reel (98-100% in the references). Answer captions 3-4 words, ~0.8s each, lower
  third clear of Instagram's overlay, mixed case, one highlighted word per line at most (about one word in five; refs
  use red or yellow, ours is coral). The question sits higher and larger for its first 2s.

## Sound
- **Music:** a quiet bed (refs sit at 129-144 bpm), well under the voice. Street ambience stays in: it is proof the
  conversation is real. The music drops out under a serious or emotional answer.
- **Effects that fit:** almost none. At most one per reel: a soft low impact under the turn's punch-in. A small pop
  only if a physical card or prop gets a mark.
- **Effects that never fit here:** boings, buzzers, laugh tracks, record scratches (they all judge the stranger);
  whooshes on jump cuts; bells; risers.

## QA: what a human notices first when this is wrong
1. With the sound off, you can't read the question in the first second.
2. The answer starts after 2s, so the hook dies on "umm".
3. Anything on screen makes the stranger look silly.
4. The reel ends a beat after the best line instead of on it.
5. The street sounds gone, so it feels staged.

## Overrides of upstream defaults
- **Cold open (rule 4):** the question is the cold open, not a montage of best moments; the viewer must answer it first.
- **Sound design (rule 13):** a line from a stranger does not get a sound; sound is nearly absent by design.
- **Motion graphics (rules 6, 11):** the hero number is carried by the caption and a punch-in, never a graphic over the face.

## Evidence
`refs/01` (@doseofsociety, the calm baseline), `refs/02` (@subwaytakes, two guests, 212s; the analyzer flags it as
the odd one out on 25% of measures), `refs/03` (@trwlsh, walk-up with punch-ins), contact sheets and transcripts in
`measured/analysis/`; `measured/fingerprint-instagram.md`, `measured/fingerprint.md`, `measured/recipe-instagram.md`, `measured/recipe-linkedin.md`.

## Test next time
- Tallinn Tram Takes: tram noise against a lav. Does the voice stay clear without killing the ambience?
- Non-native English speakers: caption accuracy, and whether an Estonian answer gets English captions.
- The format is anonymous: confirm with the series bible that we never ask or show a name (01 ends on the name).
- Is one low impact on the turn too much? Try the reel with no effects at all.
