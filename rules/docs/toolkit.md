# Choosing the tools up front

Added 7 Dec 2026, after test-14. Riz: "Is there a way for us to identify what repos or tools we would be using for each
edit?… I really want this to be solved upfront instead of us redoing it downstream."

The tools are picked **before anything is built**, by the director in the treatment's **Tools for this edit**
section. The picks come from facts, not habit: the assistant editor's **Footage traits** (what the camera, the room
and the audio are like) and the transcript (what is being said). The critic checks every pick. Riz doesn't have to
name tools. The sheet's **Tools** column is "Auto" by default, and he writes in it only to force or forbid one ("no
cut-out", "drawings please"). His word there wins.

How to run each tool: `engine/toolkit/README.md` (the toolkit) and `SKILL.md` (the main engine).

## 1. Footage traits (assistant editor, in the footage report)
Measured or seen, never guessed:
- **Shape:** source size and aspect against the target (landscape footage for a vertical reel needs a reframe).
- **People:** how many faces, and how far the main face drifts across the frame (run `facetrack.py` over the take
  when the source is landscape and the target is vertical; it prints the drift).
- **Camera:** locked off, handheld, or walking.
- **Background:** plain or busy. List anything dark or high-contrast next to the subject (chairs, paintings, screens),
  because these leak into a cut-out.
- **Hands:** how often and how fast they cross the body (a cut-out struggles with fast hands).
- **Audio:** voice clarity, room noise, music already in the clip.
- **What's said:** abstract ideas or analogies, numbers or years, steps or a process, a story, named products or sites.
- **Material supplied:** b-roll, screenshots, data.

## 2. What to pick, and what earns it
| Need | Pick | Earned when | Don't, or think twice |
|---|---|---|---|
| Landscape footage into a vertical reel | **Face-following reframe** (MediaPipe, `reframe.py`) | One main speaker who drifts in the frame. Punch-ins need to stay on the face | Two people sharing the frame (use the band layout or a split). A subject that barely moves (the plain crop in `editor.plan` is enough). Walking footage: lengthen the smoothing and check every turn |
| A word or number that **is** the hook | **Text behind him** (rembg, `cutout_scene.py behind`) on a p5.brush background | One hero word or year, Riz fairly still, a background the cut-out can separate (plain is best) | A busy room with dark objects beside him, fast hands through the whole line, or walking. Then budget a frame-by-frame check, or pick a split. Once per video, max. The text is dark (taste log 40) |
| An analogy, process or idea with no real material | **p5.brush drawing**, as a split (`cutout_scene.py split`) or see-through overlays | The words describe something you can draw (folders, a jar, a path, a before/after). Warm, personal or finance topics | Real material exists (a site, a product, a chart): use it with the Remotion templates instead (taste log 7). Never fake UI in drawings |
| Precise data, screens, brand UI | **Remotion templates** (`engine/renderer`) and real screenshots | Numbers that must be exact, product walkthroughs, Vox-style cards | Hand-drawn wobble on precise numbers |
| Music in the edit | **Beat finder** (`beats.py`) | Always, whenever there is music. It sets the offset so a downbeat lands on the hero moment, and puts punch-ins and cuts on beats | No music (a story the delivery carries, taste log 29) |
| A guest or object as a sticker | **Still cut-out** (`editor.cutout`, Apple Vision) | Real material for a collage or a sticker | Moving cut-outs (use rembg) |
| Room noise | **Denoise** (`editor.denoise`, level from the sheet) | Hiss, hum, street | Already clean |
| Captions | **Edits captions** (always) | Every edit. Ink-coloured over cream paper | |
| A voice that isn't Riz's recording | Voice cloning (Chatterbox) is **parked** | Not used ("lacks soul") | |

## 3. By kind of video (starting points, the table above decides)
- **Talking head / explainer, landscape source** (test-14): reframe + beats always. One "text behind" hero where a
  word is the hook. A drawn split or Remotion graphics for the idea, depending on whether real material exists.
- **Talking head, vertical source:** no reframe. Beats if music. Graphics as the idea needs.
- **Vlog / day in my life:** music-led, so beats drive the cuts. Reframe only for the talking bits. Cut-outs rarely
  (handheld and busy backgrounds). Drawings sparingly (a route, a list, a number).
- **Walk and talk / street interview:** two faces and walking: band layout or splits, no face-follow on one person,
  no rembg. Beats only if there is music.
- **Story:** the delivery carries it (taste log 29). Reframe if needed. No music, so no beats. One drawing at most.

## 4. In the treatment
```
## Tools for this edit
| Tool | Use? | The trait that earns it (or why not) | Where |
| Face-following reframe | yes | landscape 4K, one speaker drifting ~370 px | whole edit |
| Text behind (rembg) | yes, once | "2027" is the hook; room busy on the right → chair fix + frame check | 5.1-8.6 s |
| p5.brush drawing | yes | the Drive → repository analogy, no real material | split 14.6-32.8 s |
| Beat finder | yes | music bed (Coffee or Tea) | offset, punch-ins |
| Remotion templates | no | nothing precise to show | |
```
The critic rules on each row like any element: is it earned by a trait, and is its risk named (a busy room for rembg,
fast hands, walking)? A tool picked later, during the build, means this step was missed: note it in the treatment and why.
