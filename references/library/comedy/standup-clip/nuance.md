# Nuance: comedy/standup-clip

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
You were in the room. People stop because a comic is mid-sentence with a crowd around them. They stay because
the room is laughing and they want to be in on it. They share because the bit is about their job, their country,
their family. The comic's timing is the product; the edit's only job is to protect it. They scroll away when the
setup is long and nothing has landed yet, or when the edit adds anything the room did not hear.

## Director
- **Arc:** in on the first line of the bit, mid-set (first word at 0-2s) → the setup, trimmed to what the
  punchline needs → the punchline → the full laugh → a tag or two if they are strong → out on a laugh or a beat.
  An end card only if there is something real to promote (ref 03: "Full special out now on YouTube").
- **Hero moments:** the punchline and the biggest laugh. The laugh is a hero: it is the proof the joke worked.
- **Cold open (Instagram):** none. No cuts in the first 3s in any ref. Never pull the punchline to the front.
  The hook is the first line: an audience question ("Where do you work?") or a premise ("If I do my job
  incredibly well...").
- **Length:** refs run 44-171s, median 92s. One bit with its tags, 45-100s. Longer only for crowd work that keeps
  escalating.

## Critic: what "earned" means here
- **Fits:** big, clean captions on Riz's chest, clear of face and mic; speaker-coloured captions for crowd work
  (ref 01: the audience member's lines in another colour); the audience in shot (ref 04 keeps heads in the
  foreground); a crowd shot on the laugh if one exists; a plain promo card at the very end.
- **Never here:** any graphic, sticker, emoji, motion graphic or mark during the set; title cards; a punchline
  caption styled bigger or coloured to sell it; zooms that land before the punchline; added laughter.
- **Tone limits:** crowd work is only kind if the room consented to it; cut any exchange where the audience
  member looks hurt rather than in on it. Riz's material about being Pakistani in Estonia is his to tell; the
  edit adds no comment on it.

## Editor
- **Rhythm:** the slowest comedy edit. 0.29-1.09 cuts per 10s, median shot 9.06s (5.6-26.4s); first cut at
  4.3-32s. Pauses over 0.4s: 12-47 per clip. Keep them. Trims (jump cuts, 17-80%) remove dead material between
  bits, and the cut is hidden inside a laugh, where the noise covers the join. Never trim the pause before a
  punchline. Never cut a laugh before it has peaked and started to fall.
- **Camera moves:** no digital punch-ins in any ref (0%); they cut between real cameras (wide, close, profile).
  With two cameras: close on the punchline, wide for the laugh. With one camera, one punch-in (1.15-1.2x) on the
  word of the punchline or just after it, never before; release it during the laugh.
- **Transitions:** plain cuts only. No glow, whip, zoom blur, flash, speed ramp or match cut.
- **Captions:** on screen 66-76% of the time, following speech closely (0.84-0.89), 4.5 words median, about 1.5s
  each, middle band, mixed case on both platforms. The punchline caption lands on the word, never before it.
- **Grade:** stage light stays stage light. Keep the black background black (shadows 0-6 in the refs); tame
  coloured light on skin. Brightness 34-51 is normal here.

## Sound
- **Music:** none under the set. The analyzer reports "voice + music bed" for all four refs; on the frames and
  transcripts this is almost certainly room tone and laughter. A short music sting only under the end promo card.
- **Effects that fit:** none. The laugh is the sound effect.
- **Never here:** rimshots, boings, record scratches, laugh tracks or sweetened laughter, whooshes, risers,
  impacts. Every one of them tells the viewer the room was not enough.
- **Levels:** Riz's mic at its recorded level; the laugh may come up louder than his voice, and that is right.
  Do not squash it under a compressor.

## QA: what a human notices first when this is wrong
1. A laugh is cut short. The joke feels like it died.
2. The beat before the punchline is shorter than on the night. The timing is off and Riz will hear it at once.
3. The caption shows the punchline before he says it.
4. Something was added (a sound, a zoom, a sticker) that the room never heard.
5. The trim between bits is audible: room tone jumps, or a laugh starts mid-breath.

## Overrides of upstream defaults
- **Sound design (rule 13):** overridden. No sound effects; punchlines are landed by the room.
- **Music under the voice (audio principles):** no music at all during the set.
- **Instagram cold open and pattern breaks (rule 4):** overridden. No cold open; the comic's timing sets the
  pace, not a pattern-break rule.
- **Transitions per section (rule 14):** plain cuts only.
- **Lead by 2-4 frames (AI tell 9, planner rule):** punchline captions land on the word, not before.
- **Motion graphics (rule 11):** none during the set.

## Evidence
`refs/01-04` (@jarcuri, @mightbevivek, @richspalding11, @itsmaddykelly; 02-04 tagged both),
`measured/fingerprint-instagram.md`, `measured/fingerprint-linkedin.md` (02-04 only: intensity 6-21, all clean),
`measured/recipe-instagram.md`, `measured/recipe-linkedin.md`, transcripts in `measured/analysis/*-words.json`. Ref 01 measures -8.5 LUFS,
far louder than the others; do not copy that level.

## Test next time
- How many cameras Riz's shows give us, and whether a phone punch-in looks cheap next to a real close-up.
- Whether Riz wants the trimmed setup tighter or closer to the night; he is the judge of his own timing.
- LinkedIn: which bits are safe there (work, AI, Estonia) and whether captions should drop to sentence case.
