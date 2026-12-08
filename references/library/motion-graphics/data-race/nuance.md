# Nuance: motion-graphics/data-race

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
A person stops because the title sets up a contest they have an opinion on ("The AI Race": ChatGPT, Gemini,
Claude). They stay because they want to see who wins, and the date ticking forward is a clock they can't look away
from. They share it because of the moment the order changes (Gemini closing on ChatGPT, pickleball catching up,
China overtaking) and because it settles an argument. They scroll away if there is no contest (one line far ahead
the whole time), if they can't read the labels, or if the payoff never comes. There is no face, no voice and no
cut: the data is the whole show, so the data has to be true and the race has to be real.

## Director
- **Arc:** title and the starting gap at frame 0 → steady growth, the clock running → the tension (lines converge,
  bars jostle) → the payoff (an overtake, a crossover, a gap that closes) at roughly 70-90% of the runtime → hold on
  the final state for 1.5-2s so the numbers can be read and the reel loops.
- **Hero moments:** one. The overtake. Everything before it is set-up; pace the time axis so it arrives late but
  not in the last second (02's crossover lands right at the end and nearly gets missed).
- **Cold open (Instagram):** none in the usual sense. The hook is the title plus a visible, surprising starting gap,
  readable in the first second. Do not tease the ending.
- **Length:** refs run 15-42s (median 28s). 2-3 lines: 15-30s. A top-10 bar race: 30-45s. Longer only if there is
  a second overtake.

## Critic: what "earned" means here
- **Fits:** a line race or bar race built from shapes, in Riz's palette: ink background (01 and 02 run near-black,
  brightness 4-6), one colour per series (coral, amber, cream), a leading dot or logo badge at each line's head
  with its live value (01 uses the real product logos; that's real material, keep it), a large running date as the
  clock, an axis that rescales as values grow (01's y-axis goes 150M → 1.4B, which is what keeps the motion alive).
  A small source line at the bottom. One Fraunces italic aside is allowed at the payoff if it adds something the
  chart can't (e.g. "Claude, quietly"), not a restatement.
- **Never here:** a screen recording of someone else's chart with its player controls (03 is exactly that; it's a
  landscape web chart, play/pause bar and all, letterboxed into 9:16 and unreadable); a chart sitting small in the middle with empty black
  above and below (01 and 02 use about half the frame; fill it to the safe margins); confetti, emoji, flashes or
  stickers at the overtake; made-up or "estimated" numbers without a source; a counter running beside the chart.
- **Tone limits:** neutral. The contest can be provocative in its pairing (02) only if the data is real and the
  point is fair; never a pairing chosen to mock a group. For Soch content (AI tools, automation adoption), no
  cheerleading for one vendor; let the lines speak.

## Editor
- **Rhythm:** one shot. Every ref: shot_count 1, 0 cuts per 10s, 0 jump cuts, 100% static, intensity 19-22
  ("clean" in all three). The rhythm is the data's speed: ease the time axis so quiet years pass faster and the
  overtake years slow slightly. No cuts.
- **Camera moves:** none on the chart frame. The only movement is the axis rescaling and the lines or bars growing.
  If the overtake needs emphasis, a slow push toward the leaders over 1-2s is the most it gets.
- **Transitions:** none inside the race. If the race sits inside a talking reel (as a Vox beat), it enters and exits
  with the paper-sheet wipe that `VoxView` uses.
- **Captions:** no speech, so no speech captions. Text is the title (top, mixed case, 6-10 words), the subtitle
  with the unit, value labels at each head (refs: ~31px line height at 1080 wide, too small; go to 40px+), and the
  date (largest text on screen). Refs have no highlight words.
- **Build:** no race template exists yet in `engine/renderer/src/` (`VoxDots`, `VoxMap` and `Wall` are the nearest); a
  `LineRace`/`BarRace` template is new and needs Riz's approval before it ships.

## Sound
- **Music:** the driver and the only voice. Refs run 118-144 bpm, music only or a song with lyrics. Pick one with a
  steady pulse and a lift that can be placed on the overtake; trim the track so its change lands there.
- **Effects that fit:** at most one: a soft tick on each year change if it stays under the music, or a single
  low swell or ding at the overtake. The refs use none, so "none" is a safe default.
- **Never here:** whooshes, pops, impacts, risers, boings, cash sounds, a click per data point.

## QA: what a human notices first when this is wrong
1. They can't read the labels or the date on a phone.
2. The overtake happens too fast, or too close to the end, and they miss it.
3. The chart sits small in the middle of the frame with dead space around it.
4. The numbers are wrong, unsourced or rounded inconsistently ("1,094.93 M" next to "1K M").
5. The final frame doesn't hold, so the result is gone before it registers.

## Overrides of upstream defaults
- **Voice level and ducking (taste log 8, 15):** don't apply; there is no voice. The music is mastered as the lead
  (refs at -14.1 LUFS, one at -19.9). Still a peak limiter only.
- **The grade (10, 16):** doesn't apply to a rendered chart; the colours are set in the template.
- **Instagram cold open and pattern breaks (4):** don't apply. The race is one unbroken shot; a cut or a pattern
  break destroys the clock. Attention is held by the contest.
- **Sound design keeps attention (13):** the refs carry no effects; here one effect at most, often none.
- **Title style (9):** the chart title is plain and readable (Montserrat), not a poppy sticker; one Fraunces aside
  at most. A data race is trusted because it looks sober.

## Evidence
`refs/01` (@leadgenman, "The AI Race", line race, 28s), `refs/02` (@yunggeeski_, two-line crossover, 15s),
`refs/03` (@piechartpirate, top-10 GDP bar race, 42s); `measured/fingerprint-instagram.md`, `measured/fingerprint-linkedin.md`
(identical: all refs tagged both), `measured/recipe-instagram.md`, `measured/recipe-linkedin.md`; OCR in `measured/analysis/`. The three refs
agree closely (no odd one out), so confidence on structure is good; confidence on Riz's palette is untested.

## Test next time
- Ink background vs Vox paper (cream): which reads as Riz and stays readable on a phone.
- Whether the 9:16 frame should be fully used by the chart, or 4:5 is the natural home and 9:16 a crop.
- A year tick sound: does it help or annoy?
- How the race works inside a talking reel as a 6-10s Vox beat vs as a standalone reel.
