# Nuance: tutorial/build-in-public

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
A person stops because a real human is making a real thing, right now, and it might not work. They stay to see if
it works. They share it because the thing is useful or the person is likeable, and both refs lean on the person
more than the code: 01 never shows a screen up close (laptop, bed, dog, a walk through the flat), 02 films the
laptop on a gym box with a phone before the tool fills the frame. For Riz the build is the proof and the person is
the hook: a founder with no coding background shipping an n8n + Claude workflow or a game. They scroll away when it
turns into a lecture, when the screen is unreadable, or when the result is promised and never shown working.

## Director
- **Arc:** the result or the stakes first (≤2s: the thing working, or one line of what's at stake) → why Riz is
  building it, one sentence → the process, compressed (3-6 short beats: a prompt, an error, a fix) → the moment it
  works, held → one honest line after (what broke, what's next). No "follow along" pitch as the ending.
- **Hero moments:** two. The moment it works (the reveal) and one moment it didn't (the error, the "why is this
  broken"). The failure is what makes the success believable; cutting it makes the reel read as an ad.
- **Cold open (Instagram):** the finished thing running, filmed as it is (02: the laptop in the room, then the tool
  fills the frame). If Riz is talking, his first line over it. Never a title card.
- **Length:** refs sit at 13-28s (median 20s). A pure reveal (no talking) stays under 15s; a talking build can go to
  35-45s on Instagram only if the error beat earns it. LinkedIn: up to 60s, the extra time goes to the "why".

## Critic: what "earned" means here
- **Fits:** the real screen, filmed or recorded, cropped to the part that changed (a node turning green, the output
  appearing); a cursor or a highlight mark drawn on the real UI (a coral hand-drawn circle via `Mark`, an underline)
  where the eye needs help; progress labels as Gen Z stickers ("v1", "it broke", "it works") anchored to the frame,
  not floating in a box; a before/after split when the build has a visible before (a messy folder, a manual task); a
  `VoxDots` grid or `Wall` only if the build has a scale number (hours saved, rows processed), shown once.
- **Never here:** a full desktop shrunk to 9:16 (nobody can read it on a phone); a fake terminal or a typed-out code
  card; generic "AI" visuals (glowing brains, circuit lines, sparkle icons); a stock coding timelapse; a counter of
  "lines of code"; a hype title ("I built a SaaS in 24 hours"). A website grab as decoration is not proof.
- **Tone limits:** self-deprecating is fine and fits Riz (01's "fast, messy and mostly regrettable" is the register).
  Hype is not. Never claim it is easy if the footage shows it wasn't.

## Editor
- **Rhythm:** the refs disagree, because they are two edits. 01 (the talking build) cuts 6.76 per 10s, 1.23s
  median shot, 11% jump cuts, 89% new shots, intensity 52. 02 (the reveal) has 2 shots, 0.79 cuts per 10s, 6.33s
  median, intensity 25. Pick one per edit: talking build follows 01, silent reveal follows 02. First cut at 1.3-1.9s
  in both. Cuts land on the beat (58-100%, tempo 108).
- **Camera moves:** no punch-ins in either ref (punch_in_share 0). Movement comes from the shots: a slow push toward
  the laptop (02), handheld walk-ins. On screen material, a crop that zooms to the changing area, eased, then holds;
  it never follows every cursor twitch. Build it as a cropped segment (`zoom`, `push` on the shot) rather than a new
  cursor-tracking template; a true cursor-follow zoom is a new template and needs Riz's approval.
- **Transitions:** plain cuts through the process, on the beat. A speed ramp or a short zoom-blur only into the reveal,
  once. A glow fits the moment it works if the mood genuinely lifts. No whips between process steps.
- **Captions:** speech captions 2-4 words, lower band, lowercase in the talking version (01: 4 words, 1.0s, 99% on
  screen). Highlight words rare (4-7%), in amber. The silent reveal carries one line of text for the whole reel (02:
  one caption, top third), sized for a phone.

## Sound
- **Music:** a driver here, not just a bed. Tempo 108 in both refs, the cuts sit on it. In the silent reveal the
  music is the whole soundtrack; one drop or lift lands exactly on the first frame the tool works.
- **Effects that fit:** real keyboard and trackpad clicks under the process beats (recorded or close to it, quiet);
  a single soft click when a highlight mark lands on the UI; a short ding or "success" chime only on the moment it
  works; a low, dry thud on the error beat. 01 has sound on 42% of cuts; that is its ceiling, not a target.
- **Never here:** whooshes on process cuts; risers into the reveal (too trailer); cash-register or "level up" game
  sounds; a boing (wrong register for a build, unless Riz is making a joke about the failure).

## QA: what a human notices first when this is wrong
1. The screen is too small to read on a phone, or the crop lands on the wrong part.
2. The reveal is cut too fast: the thing works for less than a second and the reel moves on.
3. There is no failure beat, so it reads as a product ad.
4. Keyboard sounds are obviously fake or loop.
5. The talking parts drag; Riz explains instead of showing.

## Overrides of upstream defaults
- None to the rules. One clarification: upstream prefers Vox-style shape graphics for an idea; here the real screen
  is the material, and a shape graphic only appears for a scale number. The default is the screen, not a graphic.

## Evidence
`refs/01` (@khris.sheer, talking founder vlog, 28s), `refs/02` (@viiolini, silent Claude photo-sorter reveal, 13s);
`measured/fingerprint.md` (no LinkedIn-tagged fingerprint; LinkedIn uses `measured/recipe-linkedin.md`), `measured/recipe-instagram.md`,
`measured/recipe-linkedin.md`; transcripts in `measured/analysis/`. Two refs that disagree on most measures: low confidence on rhythm.

## Test next time
- Does Riz want the face in the build at all, or the screen and hands only?
- How long the reveal holds before it feels slow (start at 2.5-3s).
- Whether keyboard sound reads as craft or as filler.
- We need refs that show screen work up close; neither ref does.
