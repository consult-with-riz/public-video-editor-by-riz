"""RETIRED 3 Dec 2026 (Riz moved from CapCut to the Edits app; editor.export now builds for Edits). Kept for reference.
Export a finished edit as separate pieces for CapCut (or any editor), so each layer can be kept, swapped or reused.

Usage:  .venv/bin/python -m editor.export <shoot dir>/plan-<platform>.json [--seconds=N] [--skip-overlays]
Writes  <shoot dir>/export/<name>/
  final.mp4          the finished reel, everything baked in (a copy of out/<name>.mp4)
  video-clean.mp4    the cut and the framing (zooms, pushes, fade) with the voice: no captions, graphics, music, effects
  graphics.mov       every graphic, popup and title on a transparent background (ProRes 4444)
  captions.mov       the styled captions on a transparent background (ProRes 4444)
  captions.srt       the caption text and timings, editable
  voice.wav          the voice, as it plays in the final
  music.wav          the music bed, with its levels, ducking, dropouts and fades
  sfx.wav            every effect, at its level and time
  sfx/ + cues.csv    each effect file on its own, and where and why it lands
  music-source.*     the original music track, to re-cut
All tracks start at 0:00 and run the full length, so they line up when dropped in at the start.
The audio stems are unlimited: together they make the final mix before its peak limiter.
"""
import csv
import json
import os
import shutil
import sys
import time

from analyzer.analyze import ROOT
from editor.render import run_watched


def srt_time(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def write_srt(plan, path):
    caps = [c for c in plan['captions'] if c['end'] > c['start']]
    with open(path, 'w', encoding='utf-8') as fh:
        for i, c in enumerate(caps, 1):
            text = c['text'].replace('⁠', '')            # the word joiner that stops a hyphen wrapping
            fh.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{text}\n\n")
    return len(caps)


def write_cues(plan, folder):
    os.makedirs(os.path.join(folder, 'sfx'), exist_ok=True)
    rows = []
    for s in plan['audio']['sfx']:
        name = os.path.basename(s['file'])
        shutil.copy2(os.path.join(ROOT, s['file']), os.path.join(folder, 'sfx', name))
        rows.append({'time_s': round(s.get('start', s['at']), 3), 'sound': s.get('sound', name), 'file': f'sfx/{name}',
                     'level_db': s.get('db'), 'why': s.get('why', '')})
    with open(os.path.join(folder, 'cues.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['time_s', 'sound', 'file', 'level_db', 'why'])
        w.writeheader()
        w.writerows(rows)
    return len(rows)


README = """How to use these in CapCut (desktop)

1. New project, 9:16. Drop video-clean.mp4 on the main track at 0:00.
2. Drop graphics.mov and captions.mov on overlay tracks at 0:00. They have transparent backgrounds.
   (If CapCut shows them with a black background, it isn't reading the alpha channel: tell Claude, and it will
   export PNG sequences instead.)
3. Mute the clip's own audio if you're using voice.wav. Otherwise keep it, since it is the same voice.
4. Drop music.wav and sfx.wav on audio tracks at 0:00. Each effect is also in sfx/ with its time in cues.csv,
   to move or replace one at a time.
5. Captions you want to retype or restyle in CapCut: import captions.srt (Text > Local captions), and leave
   captions.mov off.

Everything starts at 0:00 and runs the full length, so nothing needs lining up.
"""


def export(plan_path, seconds=None, overlays=True):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    work = os.path.join(shoot, 'work')
    folder = os.path.join(shoot, 'export', name)
    os.makedirs(folder, exist_ok=True)
    files = [x['file'] for x in plan['audio']['sfx']] + ([plan['audio']['music']['file']] if plan['audio']['music'] else [])
    for f in set(files):                                   # the renderer reads audio from the shoot's work folder
        shutil.copy2(os.path.join(ROOT, f), os.path.join(work, os.path.basename(f)))

    final = os.path.join(shoot, 'out', f'{name}.mp4')
    if os.path.exists(final) and not seconds:
        shutil.copy2(final, os.path.join(folder, 'final.mp4'))
    if plan['audio']['music']:
        m = plan['audio']['music']['file']
        shutil.copy2(os.path.join(ROOT, m), os.path.join(folder, 'music-source' + os.path.splitext(m)[1]))
    n_caps = write_srt(plan, os.path.join(folder, 'captions.srt'))
    n_sfx = write_cues(plan, folder)
    with open(os.path.join(folder, 'README.txt'), 'w') as fh:
        fh.write(README)

    jobs = [('voice.wav', 'video,voice', 'wav'), ('music.wav', 'music', 'wav'), ('sfx.wav', 'sfx', 'wav'),
            ('video-clean.mp4', 'video,voice', 'h264')]
    if overlays:
        jobs += [('graphics.mov', 'graphics', 'prores'), ('captions.mov', 'captions', 'prores')]
    if not plan['audio']['music']:
        jobs = [j for j in jobs if j[0] != 'music.wav']
    if not plan['audio']['sfx']:
        jobs = [j for j in jobs if j[0] != 'sfx.wav']
    if not (plan.get('graphics') or plan.get('popups') or plan.get('title')):
        jobs = [j for j in jobs if j[0] != 'graphics.mov']
    for out, layers, codec in jobs:
        t = time.time()
        flags = [f'--layers={layers}', f'--codec={codec}'] + ([f'--seconds={seconds}'] if seconds else [])
        run_watched(['node', 'render.mjs', os.path.abspath(plan_path), os.path.join(folder, out), *flags],
                    os.path.join(ROOT, 'engine', 'renderer'))
        size = os.path.getsize(os.path.join(folder, out)) / 1e6
        print(f'-> {out} ({size:.0f} MB, {time.time() - t:.0f}s)', flush=True)
    print(f'export: {os.path.relpath(folder, ROOT)} ({n_caps} captions, {n_sfx} effects)')
    return folder


if __name__ == '__main__':
    s = next((a.split('=')[1] for a in sys.argv if a.startswith('--seconds=')), None)
    export(os.path.abspath(sys.argv[1]), float(s) if s else None, overlays='--skip-overlays' not in sys.argv)
