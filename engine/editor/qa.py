"""QA for a rendered reel: automatic checks plus the sheets a human (or the QA role) must look at.

Checks (fail = must fix before showing Riz):
  - setup footage: every kept source range is compared with the shoot's moment log (editor/moments.py); any part
    that is not a performed 'mark' stretch is flagged with its label (close, down, covered, empty, edge), unless the
    cut declares it in `performed_offmark` ([clip, from, to, why]): part of a bit that leaves the mark on purpose
  - blank frames: near-black or near-white frames anywhere in the render
  - stray on-screen elements: a title card, or any graphic the cut did not ask for
  - drop sync: when the music has a measured drop, it lands within 2 frames of the cut it was aimed at
  - audio (editor/audioqa.py): music under the voice, effects above the music, no clipping, clicks or dead air,
    and the words still heard in the mix and on a phone speaker
Sheets (written next to the report, looked at in full, not as thumbnails):
  - every 0.25s of the reel at 270px, timestamped
  - each text/graphic at full resolution (crop of its band) at its midpoint
  - the frames either side of every cut, and the first frame of the freeze

Usage: python -m editor.qa <plan.json> [--moments <shoot>/moments.json]
"""
import argparse
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo root (code lives in engine/)
FONT = '/System/Library/Fonts/Helvetica.ttc'


def frames(path, times, width):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
                              '-vf', f'scale={width}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        out.append(Image.open(__import__('io').BytesIO(raw)).convert('RGB') if raw else None)
    return out


def sheet(images, labels, cols, path):
    imgs = [i for i in images if i is not None]
    if not imgs:
        return
    w, h = imgs[0].size
    rows = (len(images) + cols - 1) // cols
    s = Image.new('RGB', (cols * w, rows * h), 'black')
    f = ImageFont.truetype(FONT, 20)
    for k, (im, lab) in enumerate(zip(images, labels)):
        if im is None:
            continue
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 8 + 11 * len(lab), 24], fill='black')
        d.text((4, 2), lab, fill='yellow', font=f)
        s.paste(im, ((k % cols) * w, (k // cols) * h))
    s.save(path)


def source_clip_ranges(plan, cut):
    """Map proxy times back to original clips when the cut names them (cut['clips']: [[name, start_in_proxy], …])."""
    clips = cut.get('clips') or []
    def where(t):
        best = None
        for name, start in clips:
            if t >= start - 1e-6:
                best = (name, t - start)
        return best
    return where


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan')
    ap.add_argument('--moments')
    ap.add_argument('--no-audio', action='store_true', help='skip the audio checks (they transcribe the render: ~30s)')
    a = ap.parse_args()
    plan = json.load(open(a.plan))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    video = os.path.join(shoot, 'out', f'{name}.mp4')
    cut_path = os.path.join(shoot, f'cut-{name}.json')
    cut = json.load(open(cut_path)) if os.path.exists(cut_path) else {}
    qa_dir = os.path.join(shoot, 'qa', name)
    os.makedirs(qa_dir, exist_ok=True)
    fails, notes = [], []

    # 1. setup footage
    moments = json.load(open(a.moments)) if a.moments and os.path.exists(a.moments) else None
    where = source_clip_ranges(plan, cut)
    if moments and cut.get('clips'):
        for sg in plan['segments']:
            for t in np.arange(sg['src_in'], max(sg['src_in'] + 0.01, sg['src_out']), 0.25):
                w = where(t)
                if not w:
                    continue
                clip, ct = w
                runs = moments.get(clip, {}).get('runs', [])
                state = next((r['state'] for r in runs if r['start'] <= ct < r['end']), None)
                ok = [x for x in cut.get('performed_offmark', []) if x[0] == clip and x[1] <= ct <= x[2]]
                if state and state != 'mark' and ok:      # declared in the cut: part of a performed bit (the critic checked it)
                    notes.append(f'off-mark but declared: {clip} {ok[0][1]}-{ok[0][2]}s, {ok[0][3]}')
                    continue
                if state and state != 'mark':
                    fails.append(f'setup footage? {clip} at {ct:.2f}s is "{state}" (segment "{sg.get("note", "")}", output {sg["out_start"]:.2f}s)')
                    break
    elif moments is None:
        notes.append('No moment log given: setup-footage check skipped.')

    # 2. stray elements
    if plan.get('title') and not cut.get('title_reason'):     # a title must be asked for, with its reason, in the cut
        fails.append(f'a title card is on screen: {plan["title"]["lines"]}')
    elif plan.get('title'):
        notes.append(f'title on screen, as the cut asks: {plan["title"]["lines"]} ({cut["title_reason"]})')
    asked = len(cut.get('graphics', []))
    if len(plan.get('graphics', [])) != asked:
        fails.append(f'{len(plan.get("graphics", []))} graphics in the plan, {asked} in the cut')

    # 3. blank frames + the every-0.25s sheet
    dur = plan['duration']
    ts = [round(t, 2) for t in np.arange(0.05, dur - 0.05, 0.25)]
    ims = frames(video, ts, 270)
    for t, im in zip(ts, ims):
        if im is None:
            fails.append(f'no frame at {t:.2f}s')
            continue
        m = np.asarray(im).mean()
        if t > dur - (plan.get('fade_out_s') or 0):     # the closing fade is meant to go dark
            continue
        if plan.get('ending') == 'hard' and t >= plan['segments'][-1]['out_end']:   # the black after a hard cut
            continue
        if any(g['at'] <= t <= g['at'] + g['dur'] for g in plan.get('graphics', []) if g.get('props', {}).get('intended_black')):
            continue                                    # a designed black beat (e.g. the call ending)
        if m < 12 or m > 250:
            fails.append(f'blank frame at {t:.2f}s (mean {m:.0f})')
    sheet(ims, [f'{t:.2f}' for t in ts], 8, os.path.join(qa_dir, 'every-quarter-second.png'))

    # 4. cuts and freeze
    fps = plan['format'].get('fps', 30)
    cut_ts, labels = [], []
    for sg in plan['segments'][1:]:
        if sg.get('transition') or sg['kind'] == 'freeze' or sg['note'].lstrip('… ') != '':
            for d, lab in [(-2 / fps, 'before'), (2 / fps, 'after')]:
                cut_ts.append(max(0, sg['out_start'] + d)); labels.append(f"{sg['out_start']:.2f} {lab}")
    sheet(frames(video, cut_ts, 360), labels, 6, os.path.join(qa_dir, 'cuts.png'))

    # 5. every graphic at full resolution (its band) at its midpoint
    gims, glabs = [], []
    for g in plan.get('graphics', []):
        fw, fh = plan['format']['width'], plan['format']['height']
        im = frames(video, [g['at'] + g['dur'] / 2], fw)[0]
        if im is None:
            continue
        if fw > fh:                                      # landscape: the whole frame is the graphic's context
            gims.append(im.resize((1080, int(1080 * fh / fw))))
        else:
            top = int(max(0, (g.get('props', {}).get('y') or 330) - 140))
            gims.append(im.crop((0, top, 1080, min(1920, top + 520))))
        glabs.append(f"{g['kind']} {g['at']:.2f}")
    if gims:
        sheet(gims, glabs, 1, os.path.join(qa_dir, 'graphics-full-res.png'))

    # 6. drop sync
    m = plan['audio'].get('music') or {}
    if m.get('drop_s') is not None and m.get('offset_s') is not None:
        drop_out = m['drop_s'] - m['offset_s']
        cuts = [sg['out_start'] for sg in plan['segments'][1:]]
        aim = cut.get('drop_at_out')
        nearest = aim if aim is not None else min(cuts, key=lambda c: abs(c - drop_out))
        if abs(nearest - drop_out) > 2 / fps:
            fails.append(f'music drop at {drop_out:.2f}s, aimed moment at {nearest:.2f}s ({(drop_out - nearest) * fps:+.1f} frames)')
        else:
            notes.append(f'music drop at {drop_out:.2f}s, on the aimed moment ({nearest:.2f}s)')

    # 6a. script: every word the plan keeps is heard in the render, nothing clipped or dropped mid-sentence
    if not a.no_audio:
        from editor import scriptcheck
        sf_, sn_ = scriptcheck.check(a.plan)
        fails += [f'script: {x}' for x in sf_]
        notes += sn_

    # 6b. audio: the mix measured as a listener would hear it (editor/audioqa.py)
    if not a.no_audio:
        from editor import audioqa
        af, an = audioqa.check(a.plan)
        fails += [f'audio: {x}' for x in af]
        notes += [f'audio: {x}' for x in an if 'repeated texture' not in x]

    # 7. match-cut alignment (planner): the subject or the room must not jump across a match cut
    for al in plan.get('alignments', []):
        notes.append(f"match cut at {al['at']:.2f}s ({al['mode']}): {'flipped, ' if al['mirror'] else ''}{al['note']}")
    if plan.get('ending') == 'hard':
        notes.append('ending: hard cut to black, as the treatment chose (taste log 22)')
    elif plan.get('fade_out_s'):
        notes.append(f"ending eases out: {plan['fade_out_s']}s fade")
    elif plan['segments'][-1]['kind'] == 'freeze':
        fails.append('ends on a hard freeze with no fade (taste log 17)')
    notes = list(dict.fromkeys(notes))
    report = [f'# QA: {name}', '', f'Render: `{os.path.relpath(video, ROOT)}` ({dur:.1f}s)', '',
              '## Automatic checks', '']
    report += [f'- FAIL: {f}' for f in fails] or ['- all passed']
    report += [f'- {n}' for n in notes]
    report += ['', '## Look at these (in full, not as thumbnails)', '',
               f'- `qa/{name}/every-quarter-second.png`: does every frame read as performed, intended footage?',
               f'- `qa/{name}/cuts.png`: does each cut match (same move, same place)?',
               f'- `qa/{name}/graphics-full-res.png`: is the text clean, with nothing else drawn?',
               '', '## Human checks (QA role writes the verdict here)', '']
    open(os.path.join(qa_dir, 'qa.md'), 'w').write('\n'.join(report))
    print(f'qa {name}: {"FAIL" if fails else "pass"} ({len(fails)} issues) -> {os.path.relpath(qa_dir, ROOT)}/qa.md')
    for f in fails:
        print('  FAIL', f)


if __name__ == '__main__':
    main()
