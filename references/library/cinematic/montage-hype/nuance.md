# Nuance: cinematic/montage-hype

**Status:** tested on test-6 (ruum demo night), 6 Nov 2026. Riz on the clock device: "The clock is good, but it should
have been in the middle of this video so it draws attention toward the center, as if you're doing a timestamp overview."

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
A montage is felt before it is understood. People stop because the first frame already looks like a film and the
music hits. They stay because there is one simple idea that escalates with every cut (the signal drops from 5G to
"No Service" as the places get wilder; a line repeats until it means something). They share it because it says
something about a life they want, in 13 seconds, with no talking. They scroll away from a montage that is just
nice shots in a row: no idea, no escalation, no payoff shot to land on.

## Director
- **Arc:** the device in the first second (0-1s) → build, one escalation per cut (1-9s) → the drop or the peak shot
  (9-11s) → a held payoff shot, no cuts, 2-3s, that loops back to the start. Ref 01 has no cut after 11s.
- **Hero moments:** two. The drop (the fastest cuts) and the payoff shot (the summit, the watch). Everything else
  is support and should feel slightly smaller.
- **Cold open (Instagram):** none. The device is the hook: "5G" at the airport, "break the pattern" on frame one.
  Leading with the payoff would spend the ending.
- **Length:** the references sit at 12.2-13.7s. Stay at 12-20s. Shorter is fine; longer needs a second idea.
- **The idea comes first.** Before choosing shots, write the device in one line (a status that changes, a phrase
  that repeats, a clock that runs out). No device, no montage; make it a narrative piece instead.

## Critic: what "earned" means here
- **Fits:** one small in-world device that changes per cut (a status bar, a time, a counter that is the joke, not
  decoration); kinetic type set behind the subject (ref 02 puts "the pattern" behind the man and flashes his
  white silhouette on the hit); letterbox bars when the footage is wide and quiet; real footage of Riz's life
  (Tallinn, events, travel, the work), not stock.
- **Never here:** Vox-style motion graphics, dot grids, charts; Gen Z word stickers; emoji; lyric captions;
  captions on every shot; anything that explains the idea in a sentence. A synthetic UI device that looks
  generic (a fake phone frame) instead of the real one (01 uses the actual iOS signal glyph, tiny).
- **Tone limits:** confident, not boastful. A montage of Riz's wins reads as vanity on LinkedIn unless the device
  carries a thought (the 03 shape: one line, "The problem is you think you have time").

## Editor
- **Rhythm:** the references disagree on speed: 3.65, 8.14 and 24.61 cuts per 10s (median shot 2.25s, 1.03s,
  0.33s). Pick by the music: 01's ~8 per 10s at 112 BPM is the default; 25 per 10s only for type-driven pieces.
  Cuts land on the beat (0.70-1.0 of cuts on beat in all three). Fastest just before the drop, slowest at the end.
- **Camera moves:** no punch-ins (0% in all refs). Movement comes from the footage: 25-29% moving shots. A speed
  ramp into the payoff shot is the one built move. No shake.
- **Transitions:** plain cuts on the beat, almost everywhere. A **flash** (white frame or the subject's white
  silhouette, as in 02) on the drop only, once. A **speed ramp** into the payoff. A **match cut** where two shots
  share a shape or motion. A **whip** only if the camera actually whipped. No glow bloom in the build; at most one
  soft bloom into a sunset payoff. No zoom blur.
- **Captions:** few and small. 2 words median, 0.2-0.6s each, middle band, mixed case. In 01 and 03 the text is
  tiny (43-94px line height): the type whispers while the music shouts. The device changes a frame or two before
  the cut, not after.
- **Grade:** one committed look per reel: warm (01, warmth 60) or cold blue (03, warmth -39). See Overrides.

## Sound
- **Music:** the driver, not a bed. 112-144 BPM, mastered around -14 LUFS like the refs. Choose the track first;
  cut the picture to it. The drop is where the hero shot lands.
- **Effects that fit:** a **riser** into the drop; one **impact** or bass hit on the drop or the final hit; the
  real sound of a thing in shot (a shutter, a watch tick) if it sits on the beat. Most "hits on cuts" in the refs
  (0.5-1.0) are the music itself, not added effects.
- **Never here:** pops, boings, bells, rimshots; a whoosh on every cut; anything comic.

## QA: what a human notices first when this is wrong
1. A cut lands a beat late, or between beats. It feels like the edit is stumbling.
2. The device does not escalate (the third step is not bigger than the second), so there is no reason to keep
   watching.
3. The last shot is cut short, so the reel ends instead of looping.
4. Shots from different cameras do not match: one warm, one green, one flat. The look breaks.
5. Text lands on a face or in Instagram's caption area.

## Overrides of upstream defaults
- **Grade (rule 16, "barely there"):** overridden. A montage is a film look by definition; the refs range from
  saturation 55 to 174 and warmth -39 to +60. Allow a visible, committed look (warm or cool), consistent across
  every shot. Still no vignette, and skin must stay skin.
- **Music under the voice (layers: audio principles; rule 8):** usually there is no voice, so music drives at full
  level. If one spoken line exists (ref 03), the music ducks under that line only.
- **Instagram cold open (rule 4):** none; the device is the hook (see Director).
- **Poppy Gen Z titles (rule 9):** toned down. Type here is small and quiet, or kinetic and set into the shot,
  never stickers.

## Evidence
`refs/01-03` (@landon_paschall 147M views, @root.visuals, @songshoots), `measured/fingerprint-instagram.md` (same as
`measured/fingerprint.md`), `measured/recipe-instagram.md`, `measured/recipe-linkedin.md`, `measured/analysis/01-rhythm.png`. Frames reviewed at
eight points per reel and around the first cuts of 01 and 02. No LinkedIn references exist; the LinkedIn recipe
is a platform adaptation only.

## Test next time
- Does Riz's own footage (phone, mixed light) take a strong look without looking like a filter?
- LinkedIn: is a montage worth posting there at all, or only the 03 shape with a line?
- Whether the device can be built from real UI (a real status bar, a real calendar) or needs a hand-made one.
