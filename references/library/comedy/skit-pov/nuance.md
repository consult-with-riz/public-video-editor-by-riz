# Nuance: comedy/skit-pov

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
"That's literally me." People stop because the title at the top names a situation they live in ("When you're
OOO", "what it feels like to use Claude"). They stay because each beat makes it worse. They share it to tag the
colleague it is about. They scroll away when the joke is explained, when the setup drags, or when the edit is
louder than the joke. For Riz the material is founder life, clients, AI tools, Estonian bureaucracy: the specific
detail is the joke.

## Director
- **Arc:** premise title on frame one (0s) → the situation, played straight (to ~30% in) → escalation, each beat a
  step bigger (the number climbs 15% → 99.9% → "+ the docs"; "OOO" passes from person to person, louder) →
  the punchline → a tag (a quieter second laugh: "(and you can't explain any of it)", "Where is everybody?").
- **Hero moments:** the punchline and the tag. Two at most. The escalation beats are support.
- **Cold open (Instagram):** none. Leading with the punchline kills it. The premise title is the hook.
- **Length:** refs run 10.9-52.5s, typical 23s. Aim for 12-30s. Cut any beat that does not escalate.

## Critic: what "earned" means here
- **Fits:** the premise title at the top for the whole reel (all four refs); small dialogue captions; real screen
  recordings intercut with Riz's face (ref 03: the Claude app's "Recombobulating..." is the joke); real props and
  places; a change of angle, costume or seat for each character; one reaction shot held a beat long.
- **Never here:** Vox motion graphics, maps, dot grids; glow or cinematic grade; emoji confetti; a sticker or
  sound that announces the punchline; any text that explains the joke; a caption that shows the punchline before
  it is said; fake app UI when the real app can be screen-recorded.
- **Tone limits:** the joke is on the situation or on Riz, never on a named client, colleague or company who
  did not agree. Brand accounts (ref 01 is ClickUp) can show a logo; Riz should not show a client's.

## Editor
- **Rhythm:** 5.71-7.66 cuts per 10s in the cut-based refs (median shot 1.17-1.73s), but ref 02 is one take with
  no cuts: the shot itself is the punchline. Cut on character switches and on lines. Jump cuts are rare (0.04).
  Keep a held beat (0.4s or more; refs have up to 9 such pauses) before the punchline, then cut out right after
  the laugh line. Never trim the pause before a punchline; trim everywhere else.
- **Camera moves:** no punch-ins in the refs. At most one on the final reaction, and only if the shot is wide.
- **Transitions:** plain cuts only. A **smash cut** to the reaction is the strongest move. No glow, whip, zoom
  blur, flash or speed ramp; they slow a joke down. A whip only if it is itself the joke (a time skip).
- **Captions:** premise title in the upper band, held for the whole reel. Dialogue captions small, lower band,
  about 3 words, 0.6-0.9s, mixed case. A dialogue caption appears with its line, never before it. Ref 01 colours
  key words yellow (#e0ff00): use brand amber, on the punch word only.
- **Grade:** natural, bright office light (brightness 119-139, saturation ~50). It must look filmed on a phone.

## Sound
- **Music:** a quiet trending-style bed, or none. Drop it out for the beat before the punchline.
- **Effects that fit:** real sounds in the scene (a notification ping, typing, a Slack knock, a door) when they
  are part of the joke; one **record scratch** at most, at the turn; one **boing** or meme sting at most, on the
  final reaction, only if the reel is broad.
- **Never here:** rimshots (they tell the viewer it was a joke); laugh tracks; whooshes on cuts; risers, impacts,
  bells, pops on every caption.

## QA: what a human notices first when this is wrong
1. The pause before the punchline is gone, so the line lands flat.
2. The caption gives the punchline away a moment early.
3. The setup takes too long; the viewer is gone before it escalates.
4. A sound effect or graphic is bigger than the joke.
5. The title is hard to read or covered by Instagram's top UI.

## Overrides of upstream defaults
- **White boxes (rule 1):** proposed override, needs Riz's yes. All four refs set the premise title as native
  app text with a plain white or black fill; that look is how viewers recognise a skit. Allowed only for the
  premise title, square-cornered and platform-native, never our rounded card, never for dialogue. Fallback: bold
  white text with a thin dark stroke and no box.
- **Instagram cold open (rule 4):** none; the premise title is the hook.
- **Grade (rule 10):** the lightest possible; a cinematic look would break the joke's realism.
- **Poppy Gen Z titles (rule 9):** the premise title is plain native type, not stickers.
- **Lead by 2-4 frames (AI tell 9, planner rule):** dialogue captions do not lead their line.

## Evidence
`refs/01-04` (@clickupcomedy, @corporatenatalie, @goodworkmb, @tech.unicorn), `measured/fingerprint-instagram.md` (same
as `measured/fingerprint.md`), `measured/recipe-instagram.md`, `measured/recipe-linkedin.md`, transcripts in `measured/analysis/*-words.json`.
Ref 04 is the odd one out (26%; a meme template, one reaction shot repeated). No separate LinkedIn fingerprint.

## Test next time
- Whether Riz accepts the native title box, or the fallback reads as well.
- Whether Riz plays several characters (needs clean angle and costume changes) or casts the Soch team.
- LinkedIn: is a skit about clients or AI tools safe there, and how much quieter does it need to be?
