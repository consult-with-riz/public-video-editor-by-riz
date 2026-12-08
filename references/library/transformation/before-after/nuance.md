# Nuance: transformation/before-after

**Status:** tested on `shoots/test-3` (Riz's long hair → short hair), Instagram, 30 Oct 2026. Riz's verdict on v1:
"fucking great"; one note, routed here: plain white text, not brand stickers. No reference reels gathered yet
(no `refs/`, fingerprint or recipe): the planner borrows cinematic/montage-hype's recipe until they are.

## The viewer's promise
"Wait, that's the same person?" People stop because the before looks ordinary and the text promises a turn. They
stay for the 2-4 seconds it takes to hit the drop. They share it because the change is big, the cut is clean, and
the attitude (borderline arrogant) gives them something to react to. They scroll away when the before drags, when
the reveal is telegraphed, or when graphics compete with the face.

## Director
- **The pick is a performed match, not a best-of and not an idea.** Start from the moment log: only performed
  stretches. Then find the bits Riz performed on *both* sides (same gesture, same spot; ideally the same shirt, so
  only the transformation changes). Bits he repeated across takes are the ones he built on purpose.
  Proven on test-3 (Riz's verdict pending on the v2 set): hands pushing the hair back; the hair-tie bit (a hand
  dangles the tie into frame, he walks in and holds it up; the after tosses it away); ducking out of frame and
  springing back up (cut mid-rise).
  Rejected on test-3 (Riz, 30 Oct): a "stare" that was him at the phone before the take; "bye and come back" with
  no come-back in any after take; a "beard stroke" whose after was him walking to the phone to stop recording;
  "head down, head up" where head down was him looking at the phone; static poses with nothing that starts or
  finishes.
- **Where to cut: out of sight first (taste log 24), otherwise on the action's peak.** If the bit takes the subject
  out of view (ducking below frame, walking out, hands over the face), cut there, on the empty or covered frame:
  going out shows the before, coming back shows the after from the first frame (spring-up: long hair goes down,
  empty frame, short hair comes up). If the subject stays in view, cut on the peak of the shared gesture (the tie
  raised, hands on the head), not its start, so the entrance doesn't play twice.
  Riz, 1 Nov: v2 cut the spring-up mid-rise and showed long hair rising before the switch; wrong.
- **Arc:** before (2.5-4.5s, the last 0.5-0.7s at half speed into the drop) → the switch, out of sight where the
  bit allows (taste log 24) → the reveal (half speed for ~0.6s) → **the reaction, played in full** (the smile, the
  laugh, the look; 2-4s, until the performance ends) → a short hold of the last frame with a 1.2s fade. 7-10s total.
  Riz, 1 Nov: the first versions cut "as soon as I got up"; the reaction is the payoff, not the reveal alone.
- **Hero moments:** the cut, and the reaction it earns. Everything else sets them up.
- **Cold open:** none. The before *is* the hook; showing the after first spends the surprise.
- **Variations:** as many as there are performed pairs that pass the critic, no more. Test-3 had three.

## Critic: what "earned" means here
- **Fits:** plain white Instagram-style text (system bold, no box, a tight dark edge so it reads on a bright
  wall, on instantly), one line before
  ("my hair was / my whole personality") and one after ("so i got a new one."), self-aware and a little arrogant;
  a short tag on the freeze ("(it's better)").
- **Never here:** brand stickers, coloured boxes or poppy title treatments (they pull the eye off the face; Riz,
  30 Oct); motion graphics; captions; emoji confetti; a long before; text that explains the transformation.
- **Tone limits:** arrogant is fine when it's self-aware. Never mock the before self.

## Editor
- **Rhythm:** 2-4 shots. The match cut lands exactly on the drop (`music.offset_s` = drop time − cut time).
- **Camera moves:** a slow push through the before (0.05); one impact on the cut (1.12-1.16, shake on the drop);
  none after.
- **Transitions:** a white flash on a visible match cut. On an empty-frame cut, no flash: the cut is invisible
  and the drop lands when the person reappears.
- **Alignment (taste log 23):** `"align": {"After": "person"}` for a visible match (the planner flips the after
  take when that puts the subject in the same place; v1 and v2 on test-3 were flipped, 1-2% off afterwards);
  `{"After": "room"}` for an empty-frame cut (shifts the after so the room doesn't jump; 28px on test-3).
- **Ending:** no freeze in place of footage. Play the reaction to its natural end (the moment log marks where Riz
  turns to the phone), then hold that last frame ~1.2s with a slight drift while it fades with the music
  (taste log 22, 25).

## Sound
- **Music:** drives, at full level; a track with a clean drop (quiet build, near silence 0.5s before, a 10-20 dB
  slam). Measured drops in `references/sound/catalog.json` (`drop_s`) and in the variation cuts.
- **Effects that fit:** a suck-in (zoom-vacuum) peaking on the cut, a deep impact on the drop, a shutter click on
  the freeze, a whoosh when someone walks back in.
- **Never here:** pops or boings on the text; the camera's room sound (muted).

## QA: what a human notices first when this is wrong
1. The drop and the cut are out of sync (even 3 frames reads as sloppy).
2. The freeze catches motion blur or a hand reaching for the phone.
3. The before runs long enough to scroll past.
4. The text covers the face or the hair.

## Overrides of upstream defaults
- **Poppy titles (taste log 9):** plain white text instead. Reason: Riz, 30 Oct: attention stays on the
  transformation.
- **Voice and music (8, 15):** no voice; music at full level, room sound muted.
- **Pattern breaks and cold open (4), sound design (13), motion graphics (11):** one cut, one impact; nothing else.
- **Landing (17):** the freeze is the landing.

## Evidence
`shoots/test-3`: six variations cut from four takes (`cut-v1-hands.json` … `cut-v6-bye.json`), Riz's notes.
Reference reels still to gather (viral hair/glow-up transformations) to give this file a fingerprint.

## Test next time
- Which variation performs best once posted: the pick rule may need weighting (gesture match vs wardrobe change).
- Whether a second after beat (a walk-up close) helps or dilutes the freeze.
