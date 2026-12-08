"""Music shortlist: rank the tracks Riz said yes to for this video, and render each one under the edit's voice so he
picks by ear (taste log 36).

Usage:  .venv/bin/python -m editor.music <plan.json> [--n=3] [--bpm=98] [--tags=Relaxed,Reflective] [--seconds=20]
Writes  <shoot dir>/music-shortlist/<n>-<track>.mp4: the edit's opening (picture and voice) with the track under it
at the plan's level, ducked while he talks. The director lists the shortlist in the treatment; Riz chooses.
"""
import json
import os
import subprocess
import sys

from analyzer.analyze import ROOT

RIZ_BPM, RIZ_BRIGHT = 98, 1280      # the medians of the tracks Riz said yes to (5 Nov)


def rank(catalog, bpm=RIZ_BPM, tags=(), exclude=()):
    scored = []
    for name, t in catalog['music'].items():
        if t.get('riz_verdict') not in ('yes', 'maybe') or name in exclude or 'bpm' not in t:
            continue
        b = t['bpm']
        tempo = min(abs(b - bpm), abs(b / 2 - bpm), abs(b * 2 - bpm)) / bpm          # half/double time count as a fit
        bright = abs(t.get('brightness_hz', RIZ_BRIGHT) - RIZ_BRIGHT) / RIZ_BRIGHT
        tag = len(set(tags) & set(t.get('tags', []))) * 0.15
        score = tempo + 0.5 * bright - tag + (0.25 if t['riz_verdict'] == 'maybe' else 0)
        scored.append((round(score, 3), name))
    return [n for _, n in sorted(scored)]


def shortlist(plan_path, n=3, bpm=RIZ_BPM, tags=(), seconds=20):
    plan = json.load(open(plan_path))
    catalog = json.load(open(os.path.join(ROOT, 'references', 'sound', 'catalog.json')))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    voice = os.path.join(shoot, 'out', f'{name}-voice-only.mp4')
    if not os.path.exists(voice):
        raise SystemExit(f'render the edit first: {os.path.relpath(voice, ROOT)} is missing')
    cur = (plan['audio'].get('music') or {})
    under = cur.get('db_under_voice', 16)
    picks = rank(catalog, bpm, tags)[:n]
    out_dir = os.path.join(shoot, 'music-shortlist')
    os.makedirs(out_dir, exist_ok=True)
    for i, track in enumerate(picks, 1):
        t = catalog['music'][track]
        out = os.path.join(out_dir, f'{i}-{track}.mp4')
        # the track sits `under` dB below the voice and ducks a further 4 dB while he talks (sidechain on the voice)
        fc = (f'[1:a]volume=-{under}dB,afade=t=in:d=0.6,afade=t=out:st={seconds - 1.2}:d=1.2[m];'
              f'[0:a]asplit[v][key];[m][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[md];'
              f'[v][md]amix=inputs=2:normalize=0[a]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(seconds), '-i', voice, '-ss', '8', '-t', str(seconds),
                        '-i', os.path.join(ROOT, t['file']), '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                        '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '24', '-preset', 'veryfast', '-c:a', 'aac',
                        '-b:a', '160k', '-t', str(seconds), out], check=True)
        print(f"{i}. {track}: {t.get('title', track)}, {t['bpm']:.0f} bpm, {', '.join(t.get('genres', []))} "
              f"({t['riz_verdict']}) -> {os.path.relpath(out, ROOT)}")
    return picks


if __name__ == '__main__':
    arg = lambda k, d: next((a.split('=', 1)[1] for a in sys.argv if a.startswith(f'--{k}=')), d)
    shortlist(os.path.abspath(sys.argv[1]), int(arg('n', 3)), float(arg('bpm', RIZ_BPM)),
              [x for x in arg('tags', '').split(',') if x], float(arg('seconds', 20)))
