# Nuance: reaction/green-screen

**Status:** hypothesis, written from the reference reels on 30 Oct 2026; not yet tested on Riz's footage.
(Becomes "tested on <shoot>, <date>" after Riz has reviewed an edit of this type; his notes then update this file.)

This file is layer 4 of `rules/docs/layers.md`. It never repeats the upstream rules (taste log, AI tells, brand,
platform); it says what they mean for this kind of video, and where it departs from them.

## The viewer's promise
Someone shows you the thing (a headline, a post, a chart) and tells you what it means. People stop because the
first sentence is a surprising claim ("the Pentagon quietly gave $41 million for a ketamine wafer"). They stay
because every claim arrives with its source on screen, so they can believe it. They share it as a "did you see
this?" to pass on. They scroll away when the screenshot can't be read, when the source is missing, or when Riz only
reads the article out loud and never says what he thinks.

## Director
- **Arc:** the boldest claim in the first sentence → the source on screen by ~5s → two or three claims, each with its
  proof → Riz's take: what it means, in his words → a closing line or question, not a call to action ("what could
  possibly go wrong?").
- **Hero moments:** two. The first source reveal, and the hero number (5,000 schools, $41 million).
- **Cold open:** the claim itself, said in the first second, with a title line naming the story at the top (01:
  "THE COUNTRY BETTING EVERYTHING ON AI"). No flash-forward: the claim is already the best moment.
- **Length:** the references run 47-85s. Keep it at 40-60s; cut a claim before cutting the take.

## Critic: what "earned" means here
- **Fits:** real material is the whole point: the actual headline, the article paragraph with the outlet's logo
  (02's Military Times), the real post or chart, behind or beside Riz. A mark on the exact phrase he is talking about
  (a highlighter sweep, an underline, a circle). A Vox-style graphic for the hero number, built from shapes (01's app
  icon pointing at a school photo, labelled 5,000, is the right idea; ours would be 5,000 dots). A quick collage of
  real photos of the place for context (01, first 3s).
- **Never here:** a recreated tweet or headline (it must be the real screenshot, source visible); stock-photo
  carousels; an emoji next to a word (01's person emoji on "every single citizen" is a literal echo); a counter
  for the number; meme stickers on serious news.
- **Tone limits:** set by the topic. On tech and AI stories, a light pop on a source landing is fine. On health,
  war, money lost or layoffs, the edit stays dry: no playful sounds, no stickers. Riz's take can be sharp; the edit
  stays factual.

## Editor
- **Rhythm:** the two references disagree. 01 cuts 8.26 times per 10s (median shot 0.88s, intensity 63); 02 cuts
  0.47 times per 10s (median shot 18.4s, intensity 24). They agree on jump-cut share (0.5-0.51), almost no punch-ins
  on the speaker (0-0.03) and short captions. Sit between them: 3-5 cuts per 10s, where each cut brings a new piece of
  material, and jump cuts tighten Riz's talking between sources.
- **Camera moves:** no punch-ins on Riz. The movement lives on the material: a slow push into the screenshot toward
  the phrase, then the highlight. An impact zoom on the hero number only.
- **Transitions:** a plain cut between Riz and the material. A zoom into a source when it first appears (the push is
  the transition). No glow, whip or flash: they add drama the facts haven't earned.
- **Captions:** 3-4 words at ~0.5s, one highlighted word in about one in ten (the claim's key word, in amber). When a
  screenshot is up, captions move clear of it so they never cover the quoted text.

## Sound
- **Music:** a low bed (118-123 bpm in the references), steady. It drops out under the take, so Riz's opinion
  lands on his voice alone.
- **Effects that fit:** a soft pop when a screenshot lands (01 has a hit on 67% of cuts; 02 on none, so keep it to
  the sources); a highlighter swipe when a phrase is marked; a deep impact under the hero number.
- **Effects that never fit here:** boings, bells, buzzers, laugh sounds; risers or trailer hits (they fake urgency
  on news); a whoosh on every cut.

## QA: what a human notices first when this is wrong
1. You can't read the screenshot on a phone, or it leaves before you can.
2. The source (outlet, account, date) isn't visible.
3. A caption covers the quoted text.
4. If Riz is keyed over the material: a green halo or a hard matte edge.
5. He only reads the news; there's no take.

## Overrides of upstream defaults
- **Titles (rule 9):** on serious news the title is plain display caps with no stickers or emoji. Rule 9 allows this
  where the subject is serious.

## Evidence
Two references, and neither is a true green screen. `refs/01` (@byaditimishra) is a talking head with full-frame
inserts and a title over her; `refs/02` (@underthedesknews) is a selfie talking head with an article popping in
beside him. So this file is confident about the material and the marks, and not yet about keying Riz over a
background. Contact sheets and transcripts in `measured/analysis/`; `measured/fingerprint-instagram.md`, `measured/fingerprint.md`,
`measured/recipe-instagram.md`, `measured/recipe-linkedin.md`.

## Test next time
- Add a true green-screen reference (creator keyed over the screenshot), then check the layout and cut rate again.
- Which sits better for Riz: keyed in front of the material, or the material popping in beside him (02)?
- Where does a playful topic stop and a serious one start? Ask Riz on the first edit.
