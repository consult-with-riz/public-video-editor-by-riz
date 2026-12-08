# Ultimate Video Editing

A standalone Claude Code skill that edits reels in the style of reference reels you choose, organised as
categories and subcategories (`references/library/`, overview in `references/library/TAXONOMY.md`).

Built so far: **the analyzer**, which measures how a reference reel is edited and combines a subcategory's
references into a fingerprint, and **platform profiles** (`rules/platforms/`), which turn a fingerprint into a recipe
for Instagram (as the references do it) or LinkedIn (same structure, calm and clean). The editor that follows a
recipe is the next build.

## Add references

1. Put 3 to 5 reels in `references/library/<category>/<subcategory>/refs/` as `01.mp4`, `02.mp4` ...
2. Fill in `notes.md` in that subcategory (why each reel is there, moments to steal, what not to copy).

## Learn a subcategory

```bash
.venv/bin/python -m analyzer.learn references/library/talking-head/hot-take     # one subcategory
.venv/bin/python -m analyzer.learn --all                             # every subcategory with reels
```

About 80 seconds per minute of reel (the first run also downloads the transcription model, ~0.5 GB).
Already-analysed reels are skipped; add `--force` to redo them.

Per subcategory it writes (into the type's `measured/` folder since 7 Dec 2026; `notes.md`, `nuance.md`, `refs/` and
`refs.json` stay at the top of the type folder):

| File | What | Committed |
|---|---|---|
| `fingerprint.md` | the style in numbers: typical value and range per measure, whether the references agree, the odd one out | yes |
| `fingerprint.json` | the same, for the editor | yes |
| `fingerprint-<platform>.md/.json` | the same from only the references tagged for that platform (needs 2+) | yes |
| `recipe-<platform>.md/.json` | the targets an edit for that platform follows, each marked as from the references or the platform | yes |
| `analysis/<reel>.json` | every measurement of one reel | no (local) |
| `analysis/<reel>-shots.jpg` | a frame per shot, labelled with time, length, cut type, camera motion | no |
| `analysis/<reel>-captions.jpg` | the on-screen text up close: font, weight, stroke, highlight | no |
| `analysis/<reel>-rhythm.png` | timeline of cuts, beats, speech and captions | no |
| `analysis/<reel>-words.json` | transcript with word timings | no |

Analysis output and reference reels stay on this machine: they contain other creators' content.

## Platforms

`rules/platforms/instagram.json` follows the references. `rules/platforms/linkedin.json` keeps the subcategory's structure but
holds shots longer, cuts less, uses sentence-case phrase captions, keeps colour natural, drops sound effects and
flashy transitions, and caps the edit's intensity score at "clean". Its numbers are a starting hypothesis to
calibrate against LinkedIn-tagged references. Tag references per platform in each subcategory's `refs.json`.

```bash
.venv/bin/python -m analyzer.recipe references/library/talking-head/explainer --platform linkedin
```

## What it measures

- **Intensity**: one score, 0 (calm) to 100 (frantic), from pacing, punch-ins, caption speed, highlights, sound hits
  and saturation; banded clean (<35), moderate, flashy (60+)
- **Pacing**: shot lengths, cuts per 10s, pacing by quarter of the reel
- **Hook**: first cut, cuts in the first 3s, first spoken word, first caption, the opening words
- **Cuts**: each classified as jump cut (same framing), punch-in/out (zoom, with the factor) or new shot
- **Camera**: per shot static, handheld, pan/tracking, push-in or pull-out
- **Sound**: voice only / voice + music bed / music only, words per minute, pauses, tempo, whether cuts land on
  the beat (and how far above chance), sound hits on cuts, loudness
- **Captions** (Apple Vision OCR): how much of the reel has captions, words per caption, how long each stays,
  position band, size, case, base and highlight colours, whether they transcribe the voice, title cards
- **Colour**: brightness, contrast, saturation, warmth, shadow lift, palette

Known limits: font names are not identified (the caption sheet shows them for a human or Claude to judge);
animation styles are not measured; beat detection is weaker under constant talking; macOS only (Vision OCR).

## Setup

```bash
brew install ffmpeg
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
```

## Tests

```bash
.venv/bin/python engine/tests/make_fixture.py                                  # synthetic reel with a known edit
.venv/bin/python -m analyzer.analyze engine/tests/fixtures/synthetic.mp4 --force
.venv/bin/python engine/tests/test_synthetic.py                                # 13 checks against the truth
.venv/bin/python engine/tests/test_recipe.py                                   # 11 checks on platform recipes
```
