"""Beats and downbeats of a music track (beat_this, CPU, checkpoint final0), and the offset that lands a downbeat on a
moment of the edit. Riz, 7 Dec 2026: "this Beat Finder was also phenomenal".

    ../../../engine/toolkit/.venv/bin/python ../../../engine/toolkit/beats.py <track.mp3> [<track> ...] [--land 5.1]

Writes work/beats-<track>.json ({bpm, beats, downbeats}) in the current folder and prints the tempo. With --land T,
it also prints MUSIC_OFFSET: where to start the track so a downbeat falls at T seconds of the edit (the start of a hero
scene, a hard cut). Music tracks live in references/sound/music/.
"""
import argparse, json, os
import numpy as np
from beat_this.inference import File2Beats

ap = argparse.ArgumentParser(); ap.add_argument('tracks', nargs='+'); ap.add_argument('--land', type=float)
a = ap.parse_args()
f2b = File2Beats(checkpoint_path='final0', device='cpu', dbn=False)
os.makedirs('work', exist_ok=True)
for trk in a.tracks:
    beats, downbeats = f2b(trk)
    bpm = 60 / float(np.median(np.diff(beats)))
    name = os.path.splitext(os.path.basename(trk))[0]
    json.dump({'bpm': round(bpm, 1), 'beats': [round(float(b), 3) for b in beats], 'downbeats': [round(float(b), 3) for b in downbeats]},
              open(f'work/beats-{name}.json', 'w'))
    line = f'{name}: {bpm:.0f} bpm, {len(downbeats)} downbeats -> work/beats-{name}.json'
    if a.land is not None:
        ok = [d for d in downbeats if d >= a.land]      # the track starts `offset` seconds in, so downbeat d plays at d - offset
        if ok:
            line += f'; MUSIC_OFFSET={ok[0] - a.land:.3f} lands downbeat {ok[0]:.2f}s at {a.land}s'
    print(line)
