# Where taste lives: the five layers

Every edit is planned and checked against five layers of taste, read top-down. When two layers disagree, the more
specific one wins (a subcategory can override a universal default, and must say why). Each piece of Riz's
feedback is routed to the one layer it belongs to, so it is written once and applies everywhere it should.

| Layer | File | Holds | Example |
|---|---|---|---|
| 1. Universal craft | `rules/brand/taste-log.md` (scope: universal), `rules/docs/ai-tells.md` | How any human perceives any edit | Keep the recorded voice level; effects sit above the music; a subtle grade; every graphic, sound and transition earns its place; numbers are designed |
| 2. Brand | `rules/brand/riz.json`, taste log (scope: brand) | Riz's colours, type, easing, voice | Ink, cream, coral, amber; Montserrat, Fraunces italic; poppy Gen Z titles, never corporate labels |
| 3. Platform | `rules/platforms/<platform>.json`, taste log (scope: platform) | Instagram vs LinkedIn energy and format | Instagram: cold open, pattern breaks. LinkedIn: energetic, a notch below, 4:5 |
| 4. Subcategory | `references/library/<category>/<subcategory>/nuance.md` | What "earned" means for this kind of video | Walk-with-guest: glow on mood lifts, a recurring comic sound for the running gag |
| 5. Series | `rules/series/<series>/style-bible.md` | One show's identity | Walk with the Founder: the best-friend status motif |

## What we do upstream (layers 1-3), for every edit regardless of category
- **Audio principles.** Riz's voice stays at its recorded level (he uses a mic); a peak limiter only, never a
  loudness boost. Music sits well under the voice and ducks under speech. Short sound effects sit clearly above the
  music, still under the voice.
- **The grade.** Every edit gets one, and it is barely there: a touch of warmth and contrast, no vignette, no
  "filter look". It should read as a good camera.
- **"Earns its place".** Every graphic, sound effect, transition, zoom and emoji names its story reason. Nothing
  is added by a density rule.
- **The AI tells.** No literal word cards, no white rounded boxes, no counters for their own sake, no uniform
  spring pops, no sound on every cut (`rules/docs/ai-tells.md`).
- **Numbers are moments.** The hero number is designed (made tangible, or shown at its source).
- **Motion graphics over screen grabs.** Vox-style graphics built from shapes (dots, grids, maps, walls) when a
  number or an idea needs to be seen. A screenshot is real material, not a motion graphic.
- **Transitions are chosen per section change**, never cycled through a list. A plain cut is a choice too.
- **Brand.** Colours, type, easing; poppy, Gen Z titles and stickers in Riz's palette.
- **Platform energy.** Instagram holds attention with a cold open and pattern breaks; LinkedIn is energetic, a notch
  calmer, never "calm".
- **The process.** Director → critic → editor → QA, and feedback goes into the taste log before the edit changes.

## What we do not do upstream
- **No style vocabulary.** Upstream never says *which* transition, sound family, title style or graphic type to
  use. A boing that is funny in a walk-and-talk is tone-deaf in a serious story; a glow suits a warm moment, a hot
  take wants hard cuts. That is a subcategory decision.
- **No numbers for pacing.** Cut rate, shot length, caption length and intensity come from each subcategory's
  reference reels (its fingerprint and recipe), not from a global target.
- **No arc.** Upstream does not prescribe a story shape; each subcategory has its own (a storytime builds to a
  turn, a hot take states the claim in the first second, a montage has no talking at all).
- **No tone limits.** What would be insensitive, corny or too much depends on what the video is about. Upstream only
  says "earn it"; the subcategory says what earning looks like.
- **No series identity.** Motifs, recurring devices and signature sounds belong to a series bible.

## What we do downstream (layers 4-5)
Each `nuance.md` is written through the four roles, so each role knows what to do for that kind of video:
- **The viewer's promise:** why a person stops, stays and shares this kind of video. Everything else serves it.
- **Director:** the arc for this type, what counts as a hero moment, the cold open, the right length.
- **Critic:** what "earned" means here; the graphics, titles and tone that fit and the ones that would read as AI or
  be tone-deaf.
- **Editor:** rhythm (from the reference fingerprint), camera moves, which transitions and where, captions.
- **Sound:** the music's role, which sound-effect families fit, which never do.
- **QA:** the three to five things a human notices first when this type of edit is wrong.
- **Overrides:** any place this subcategory departs from an upstream default, and why.
- **Status:** every nuance file starts as a *hypothesis* (written from the reference reels) and becomes *tested*
  once an edit of that type has been through Riz's review. Riz's feedback on that edit updates the file.

A series bible sits under a subcategory: it adds a show's identity (a motif, a signature sound, an opener) on top of
the subcategory's nuance and never contradicts the upstream layers.

## Devices
`rules/docs/devices.md` is the library of moves (loop, match cut, Vox scene, proof strip, music drop…) with when each is
earned and when forced, from Riz's verdicts. Layers say what fits a kind of video; the device library says what a
specific video's material must have to earn each move.

## Riz's own reels
`references/library/<category>/<subcategory>/riz/` holds Riz's posted edits, analysed. They outrank other creators' refs
(the recipe takes Riz's measure where one exists).

## Routing feedback
When Riz gives a note, the editor asks: would this be true of every video? Then it goes in the taste log as
universal. Is it about Riz's look or voice? Brand. About Instagram vs LinkedIn? Platform. Only true of this kind of
video? The subcategory's `nuance.md`. Only this show? The series bible. Write it once, in the right place.

## Where each subcategory departs from upstream (at a glance)
From each `nuance.md`, "Overrides of upstream defaults". All are hypotheses until tested on Riz's footage.

| Subcategory | Departs from | Why |
|---|---|---|
| walk-and-talk/walk-with-guest *(tested)* | none | |
| walk-and-talk/street-monologue | pattern breaks (4), sound (13), transitions (14), poppy titles (9), LinkedIn energy (3) | refs are near-unedited single takes; the place and the voice carry it. Riskiest file: test first |
| talking-head/explainer *(tested)* | none | |
| talking-head/hot-take | pattern breaks (4), sound (13), motion graphic per proof beat (11) | the claim is the hook; punchlines land on silence |
| talking-head/podcast-clip | pattern breaks (4), sound (13) | cuts on speaker change only; the guest is the hero |
| talking-head/split-frame | covering the footage (AI tell 4) | half the frame is the material by design |
| talking-head/storytime | pattern breaks (4), sound (13), poppy titles (9), motion graphics (11), LinkedIn energy (3) | a true story feels produced when edited for energy; serious mode has no effects, no swell, no bow |
| street-interview/quick-question | sound (13), designed numbers (6, 11); the question is the cold open (4) | the stranger's answer is the show; never mock them |
| street-interview/quiz-game | none | the scoreboard is the one counter that earns its place |
| street-interview/vox-pop-montage | cold open (4), sound (13), transitions (14) | plain cuts between faces; a sound per face is noise |
| reaction/green-screen | poppy titles on serious news (9) | tone follows the story being reacted to |
| cinematic/montage-hype | grade (16), voice/music balance (8, 15), cold open (4), poppy titles (9) | no voice; the music drives and a committed look is the style |
| cinematic/narrative-voiceover | literal echo (AI tell 1) for 3-5 phrases set inside the shot; grade (16) slightly | the phrase placed in the scene is the signature move |
| cinematic/quote-over-broll | sound (13), cold open (4), poppy titles (9), grade (16) gently | one line, held; anything added competes with it |
| comedy/skit-pov | boxed premise title (rule 1) for the title only, **needs Riz's yes** | all four refs use it; fallback is stroked text, no box |
| comedy/standup-clip | music (8), sound (13), transitions (14), pattern breaks (4), motion graphics (11), graphics lead (AI tell 9) | the room and the timing are the show; never step on a laugh |
| day-in-my-life/aesthetic-slow | sound (13), motion graphics (6, 11), poppy titles (9), cold open (4) | music and natural sound lead; the time stamp is the only graphic |
| day-in-my-life/fast-productive | sound on most cuts, LinkedIn cut caps | the action's own sounds on every cut is the style |
| day-in-my-life/voiceover-vlog | caption boxes in the refs are not copied | captions sit on the footage |
| listicle/numbered-tips | pattern breaks (4), designed numbers (6) | the refs are almost uncut; item numbers are labels, not heroes |
| tutorial/build-in-public | none | the real screen is the material |
| tutorial/screen-demo | real screen over motion graphics (11) | the screen recording is the proof; zoom to the action |
| transformation/before-after *(tested; no refs yet)* | poppy titles (9), voice/music (8, 15), pattern breaks (4), sound (13), motion graphics (11) | plain white text keeps the eye on the change (Riz); one cut on the drop is the whole edit |
| motion-graphics/data-race | voice and music rules (8, 15), grade (10, 16), cold open (4), sound (13), poppy titles (9) | no voice, no camera, no cuts: one rendered chart |
