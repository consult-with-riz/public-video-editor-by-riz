"""RETIRED 3 Dec 2026 (Riz moved from CapCut to the Edits app; see editor.export). Kept for reference.
Package a raw timeline for CapCut: one "CapCut Import" folder holding only what goes into CapCut, a Reference
folder for the lists, and a HOW TO USE.txt beside them.

Usage:  .venv/bin/python -m editor.capcutpack <plan.json>        (after editor.rawtimeline)
Writes  <shoot>/export/<name>/CapCut Import/    every piece (.mp4), every graphic (.mov), labels.srt, captions SRTs
        <shoot>/export/<name>/Reference/        timeline.csv, moves.csv
        <shoot>/export/<name>/HOW TO USE.txt
Captions are rebuilt from the words he said (with the shoot's transcript fixes), in two timings:
  captions-after-cuts.srt   the timeline once every CUT piece is deleted (recording order)
  captions-full-take.srt    the whole take, every piece in place
"""
import csv
import glob
import json
import os
import re
import shutil
import sys

from analyzer.analyze import ROOT
from editor.plan import apply_fixes, chunk_captions


def srt_time(t):
    ms = int(round(max(0.0, t) * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def tidy(text, fixes):
    text = apply_fixes(text, fixes)
    text = re.sub(r"\bi\b(?=('m|'ve|'d|'ll)?\b)", 'I', text)
    text = re.sub(r'\b([A-Z]{1,3}) ?& ?([A-Z]{1,3})\b', r'\1&\2', text)
    return text.replace(' -', '-')


def write_srt(words, path, fixes, max_words=7):
    caps = chunk_captions(words, max_words, 0.8)
    with open(path, 'w', encoding='utf-8') as fh:
        for i, c in enumerate(caps, 1):
            fh.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{tidy(c['text'], fixes)}\n\n")
    return len(caps)


def pack(plan_path):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    base = os.path.join(shoot, 'export', name)
    raw = os.path.join(base, 'raw-timeline')
    rows = list(csv.DictReader(open(os.path.join(raw, 'timeline.csv'))))
    imp, ref = os.path.join(base, 'CapCut Import'), os.path.join(base, 'Reference')
    os.makedirs(imp, exist_ok=True)
    os.makedirs(ref, exist_ok=True)
    for f in glob.glob(os.path.join(raw, '*.mp4')) + glob.glob(os.path.join(raw, '*.mov')) + [os.path.join(raw, 'labels.srt')]:
        shutil.move(f, os.path.join(imp, os.path.basename(f)))
    for f in ('timeline.csv', 'moves.csv'):
        if os.path.exists(os.path.join(raw, f)):
            shutil.move(os.path.join(raw, f), os.path.join(ref, f))

    # the words, with the shoot's fixes, on both timelines
    spk = json.load(open(os.path.join(shoot, 'speakers.json')))
    W = json.load(open(os.path.join(shoot, 'analysis', os.path.splitext(os.path.basename(spk['source']))[0] + '-words.json')))
    W = W['words'] if isinstance(W, dict) else W
    wf = {round(float(k), 2): v for k, v in (spk.get('word_fixes') or {}).items()}
    words = []
    for w in W:
        txt = wf.get(round(w['start'], 2), w['text'])
        if txt.strip():
            words.append({'text': txt, 'start': w['start'], 'end': min(w['end'], w['start'] + 0.8), 'speaker': 'R'})
    full = write_srt([dict(w) for w in words], os.path.join(imp, 'captions-full-take.srt'), spk.get('fixes', {}))
    after, t, last = [], 0.0, None
    for r in rows:
        a, b = float(r['source_from']), float(r['source_to'])
        if r['status'] != 'KEPT':
            continue
        for w in words:
            if a <= w['start'] < b:
                after.append({**w, 'start': t + w['start'] - a, 'end': t + min(w['end'], b) - a, 'cut': last is not None and last != r['n']})
                last = r['n']
        t += b - a
    n_after = write_srt(after, os.path.join(imp, 'captions-after-cuts.srt'), spk.get('fixes', {}))

    shutil.move(os.path.join(raw, 'README.txt'), os.path.join(ref, 'README-raw-timeline.txt')) if os.path.exists(os.path.join(raw, 'README.txt')) else None
    if not os.listdir(raw):
        os.rmdir(raw)
    pieces = sorted(f for f in os.listdir(imp) if f.endswith('.mp4'))
    graphics = sorted(f for f in os.listdir(imp) if f.endswith('.mov'))
    with open(os.path.join(base, 'HOW TO USE.txt'), 'w') as fh:
        fh.write(f"""CapCut: the "{name}" edit, rebuilt from your full raw take

Everything you import is in the "CapCut Import" folder. "Reference" is only for reading (lists, not for CapCut).

1. VIDEO: Import > select ALL {len(pieces)} .mp4 files in "CapCut Import" > drag them onto the main track together.
   They land in name order (001, 002, ...) and play back as your full take, split at every cut.

2. LABELS (optional, recommended first): Text > Local captions > labels.srt. A track appears right above the clips,
   one label per clip, exactly as long as it: "KEPT · …" is in the edit, "CUT · …" was taken out (a pause, or a
   section like "how fortune 500 companies operate…"). Delete the CUT clips you agree with; keep any you want back.
   Then delete the labels track.

3. CAPTIONS (to edit in CapCut): Text > Local captions >
   - captions-after-cuts.srt   if you deleted every CUT clip ({n_after} captions; this is the edit's timeline)
   - captions-full-take.srt    if you kept everything ({full} captions)
   If you keep only SOME cut pieces back, neither will line up exactly: use CapCut's auto captions instead.

4. GRAPHICS: import the .mov files and put each on a track above the video, at the clip and second in its name:
""" + ''.join(f"   - {g}\n" for g in graphics) + """   The layoff list is see-through and has its knock sounds inside; the "huge delta" one covers the picture by design.

5. FRAMING: Reference/moves.csv lists the punch-ins (scale 112%) against the clip numbers. Optional.

The finished edit also opens on a cold open: the line "these are actually the ones who are basically killing their own
jobs" (inside the clip marked "also the cold open") played first, then "Hi this is Riz". To match it, copy that bit
to the start.
""")
    print(f"CapCut Import: {len(pieces)} pieces, {len(graphics)} graphics, labels.srt, captions-after-cuts.srt ({n_after}), "
          f"captions-full-take.srt ({full}) -> {os.path.relpath(imp, ROOT)}")


if __name__ == '__main__':
    pack(os.path.abspath(sys.argv[1]))
