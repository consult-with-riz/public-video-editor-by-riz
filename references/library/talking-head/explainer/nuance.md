# Nuance: talking-head/explainer

**Status:** tested on `shoots/test-2` (Gemini in Google Drive), Instagram, 30 Oct 2026. Riz's verdict: "absolutely
phenomenal"; one note, the ending was abrupt (now taste-log rule 17). LinkedIn tested on "Six" (Edits app, same footage as test-10), 3 Dec 2026: "absolute phenomenal job", with
the ask for real motion graphics (taste log 38); reference in `rated/six/`.

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
People stop because the first line is a question they have already asked themselves ("Fable, Opus, Sonnet,
Haiku: what's the difference?"). They stay because every answer is shown as it is said: the real model picker,
the real chat box, a tier row that changes per category. They save and share it because it is a reference they
will come back to. They scroll away when it is a lecture with nothing to look at, when the picture arrives after
the sentence, or when the ending turns into "comment TOOLS and I'll DM you".

## Director
- **Arc:** the question (0-3s, first word at 0s in every reference) → one frame that makes it click (a scale, a
  metaphor: "Haiku is a middle schooler, Fable a PhD") → 3-6 beats, one per jump cut, each shown → what Riz
  actually uses and why → end on the real output (01 ends on the terminal running), or on Riz's own jab, then a
  short sign-off if he gives one ("try it for yourself today" stays: it is the landing, not a pitch). No keyword
  CTA ("comment X and I'll DM you").
- **Hero moments:** two, at most three. The framework graphic (the one picture that holds the idea), the hero
  number if there is one, and the real result. The individual steps are support, not heroes.
- **Cold open (Instagram):** the question itself, with the framework already on screen (03 has its tier row up
  from frame one). Do not lead with an answer pulled from later: in an explainer the answer is the payoff.
- **Length:** Instagram refs sit at 30-82s (typical 58s); LinkedIn refs at 75-89s. Aim for 35-60s on Instagram and
  60-90s on LinkedIn. Go shorter when there are fewer than three real things to show.

## Critic: what "earned" means here
- **Proven on Riz's footage (test-2), reuse these:**
  - **Keycaps** (`keycaps`): the action as physical keys, pressed in turn with clicks, on screen from frame 0 for
    the hook ("⌘C ⌘V" for copy-pasting). The same keycaps return struck through when the fix removes the pain:
    the callback is what makes the viewer feel silly and relieved.
  - **The app as a schematic** (`drive-panel`): ink/cream/coral shapes that show *where to click* (a button
    pulsing top right, a side panel, a dropdown naming the files used later). Never faux app chrome.
  - **Split window** (`props.split`): Riz shrinks into a framed window under the graphic, so a 10s graphic beat
    doesn't take his face away. Full screen only for the single biggest moment.
  - **The hero as a Vox scene** (`vox-prompt`, `vox-folder`): the inputs land as chips, the question types, the
    inputs converge into the designed answer ("3 biggest disconnects" as three bars); a folder swallowing its
    files for scale, a few flipping coral as "the answer".
  - **Numeral stickers for limits/caveats**: Fraunces numeral + Montserrat label; this is what people save.
- **Fits (from the references):**
  - The real thing being explained, popping beside or above Riz as he names it: the n8n canvas, the Claude window,
    the actual prompt typed into the actual box (01's model picker and chat boxes are the template).
  - One persistent structure graphic that updates per beat instead of a new card each time: 03's BAD / GOOD /
    GREAT row, rebuilt in Riz's palette as a Vox-style shape graphic (a row, a ladder, a grid of dots).
  - A hand-drawn diagram in brand type for a process (06's screening → interview → trial), drawn on, not popped.
  - Numbered steps as big Fraunces italic numerals with the step in Montserrat (07), sitting on the footage.
  - Riz framed to one side so the graphic has room, rather than the graphic covering his face.
- **Never here:** a big keyword with a matching icon ("Hotel" plus a hotel clip-art, 05: the reference does it,
  it is the literal echo); meme cut-outs (01's graduation caps); stock illustrations and emoji stickers; blurring
  the answer to bait comments (03); a white rounded diagram card; a new graphic every 2-3s by rule.
- **Tone limits:** curious and sure of itself, a little wry. Jokes live in Riz's lines, not in the effects. One
  emoji at most, and only on a genuine reaction.

## Editor
- **Rhythm:** Instagram refs cut 3.31 times per 10s (1.66-4.83), median shot 1.93s, jump-cut share 0.76: one
  framing, cut per point. LinkedIn refs cut 1.86 per 10s (0.56-3.06), median shot 3.4s, static share 0.87.
  Pauses over 0.4s: about 2 per reel. Speech is fast (225 wpm Instagram, 292 LinkedIn), so tighten every gap.
- **Camera moves:** few. Punch-in share is 0.06 (Instagram) and 0.04 (LinkedIn): the graphics move, the camera
  does not. Offset and scale Riz down slightly when a graphic needs space; one slow push into the takeaway line.
  An impact zoom only on a genuinely surprising number.
- **Transitions** (chosen per section, never cycled):
  - **Plain cut** between steps. In this type the jump cut is the step marker.
  - **The structure graphic changing** is the real transition between beats; no extra effect on top.
  - **Zoom blur** into a full-screen real screen or the framework hero, and back out to Riz.
  - **Whip** only on a "but here's the catch" turn. **Glow** at most once, into the takeaway, if the mood lifts.
  - **Flash** never.
- **Captions:** the top of the frame belongs to the graphic, so captions sit in the lower third, 4-6 words
  (refs range 3-14; the 10-word sentences in 01 are hard to read). Graphic labels are separate from captions.
  The term being defined gets the Fraunces italic emphasis, once per beat at most.

## Sound
- **Music:** a light bed, there to keep momentum. Never a driver. Riz's ear beats the refs here (taste log 36): his
  picks run ~98 bpm, warm and dark (lo-fi, hip-hop, chill electronica), not the refs' ~129 bpm house. `smile` was
  "really bad" on test-5 and is retired.
- **Effects:** Riz's role sounds (`rules/brand/riz.json` → `sound.roles`, taste log 35). On test-5 he put a sound on every
  kind of moment: a soft swish under framing steps, a near-silent air tick on plain jump cuts, a short riser as
  a graphic arrives, a wood knock as each label lands (louder than a tick), a soft sub drop on the turn, a dark
  reverse swell into the last line, an air hit on the hard-cut ending. This replaces the old "nothing on a plain
  jump cut" rule: the refs measure 0.38 sound-hit-on-cut, and Riz confirmed it by ear.
- **Never here:** boings, bells, deep trailer impacts.
- **Rhythm:** a read delivery (eyes on a screen, ~160 wpm) needs the edit to carry the pattern breaks: something
  changes every 2-4s (taste log 34).
- **Ending:** an explainer ends on its line: hard cut to black with the `ending` hit, no fade (taste log 22).

## QA: what a human notices first when this is wrong
1. The picture lands after the sentence it explains, so the viewer hears it before they see it.
2. A graphic sits over Riz's face or mouth.
3. The structure graphic changes faster than it can be read (under ~1.5s for a row of three).
4. It feels like a slideshow: every beat gets a new card and nothing stays put.
5. The end trails off into a pitch instead of landing on the real output or Riz's own choice.
6. Text too small for a phone. A 16:9 frame shows at about 0.56x in the feed, so a label under ~28 px on a 1920-wide
   frame can't be read, and a payoff image (the live site) needs real size, not a ~115 px thumbnail (test-11).
7. A highlighted keyword that isn't at its moment: lit everywhere the word appears, half a word ("push|es"), or
   forced to lowercase next to the graphic's own "Google Drive". Highlight whole words, in their case, only where
   the treatment puts them (cut `emphasis` entries take `[phrase, from, to]` in output seconds) (test-11).

## Overrides of upstream defaults
None.

## Evidence
`refs/01, 03, 05, 06, 07` (askcatgpt, Sabrina Ramonov, techwitharia, Ali Abdaal x2); `refs/02` and `04` are flagged
in `notes.md` as belonging elsewhere and were watched but not used for the calls above. `measured/fingerprint-instagram.md`
(01-05), `measured/fingerprint-linkedin.md` (01, 06, 07), `measured/recipe-instagram.md`, `measured/recipe-linkedin.md`, transcripts in
`measured/analysis/*-words.json`. Contact sheets: 8 frames per reel.

## What the critic caught on test-2 (keep catching it)
- The same "this is the part most people …" line twice: keep only the stronger turn.
- A step label rail subtitles the speech; a schematic of where to click doesn't.
- Two transitions on one beat (whip + zoom blur), and two whips making a cycle.
- An impact zoom on a symbol (@) that isn't a surprising number.

## Test next time
- Does the schematic approach work for a Soch topic (an n8n workflow), or does it need the real canvas?
- The music: "okay" (152 bpm) ran hotter than the refs (~129); Riz didn't flag it, but check by ear.
- How much space Riz needs to give up in frame before he looks pushed aside.
- Whether Riz wants the UI click sounds at all on LinkedIn, where the platform profile allows none.
