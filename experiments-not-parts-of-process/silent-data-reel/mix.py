"""Audio for test-15 (no voice): the music bed at the chosen offset, each role sound alone, and a QA mix.

    ../../.venv/bin/python mix.py <plan.json> <music.wav> <offset s> <out dir> [--sfx-boost 4]

Music is the only bed, so it sits at -16 LUFS from frame 0 (a 0.08 s fade-in, no fade-out: the reel hard-cuts).
Role sounds (rules/brand/riz.json → sound.roles): turn on line 3, a soft tick on each new year of the clock,
label when the payoff lands, ending hit on the cut. No `arrive` (critic: a riser, and nothing arrives).
Effects get --sfx-boost dB over the brand level so they sit clearly above a music-only bed (taste log 15).
"""
import argparse, json, os, subprocess, numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('music'); ap.add_argument('offset', type=float)
ap.add_argument('out'); ap.add_argument('--sfx-boost', type=float, default=8.0); a = ap.parse_args()
plan = json.load(open(a.plan)); T = plan['T']; END = T['END']; N = int(round(END * SR))
roles = json.load(open(f'{ROOT}/rules/brand/riz.json'))['sound']['roles']
os.makedirs(f'{a.out}/sfx', exist_ok=True)
db = lambda x: 10 ** (x / 20)

def load(path, af=''):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def save(path, y):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=y.astype(np.float32).tobytes(), check=True)

music = load(a.music, 'loudnorm=I=-16:TP=-1.5:LRA=11')[int(a.offset * SR):][:N]
music = np.pad(music, ((0, N - len(music)), (0, 0)))
f = int(.08 * SR); music[:f] *= np.linspace(0, 1, f)[:, None]
cues = [(T['turn'][0], 'turn', 0), (T['payoff'][0], 'label', 0), (END, 'ending', 0)] + [(t, 'jump', -4) for t in plan['yearTicks']]
total = np.zeros_like(music); placed = []
for i, (t, role, g) in enumerate(sorted(cues)):
    r = roles[role]; y = load(f"{ROOT}/references/sound/sfx/{r['sound']}.wav") * db(r['db'] + a.sfx_boost + g)
    start = max(0.0, t - .12) if role == 'ending' else t           # the hit's attack sits on the cut
    k = int(start * SR); y = y[:N - k]
    if len(y) < int(.04 * SR): continue
    total[k:k + len(y)] += y
    name = f"{i + 1:02d}-{role}-{r['sound']}-at-{int(start // 60)}m{start % 60:04.1f}s.wav"
    save(f'{a.out}/sfx/{name}', y)
    placed.append({'file': f'sfx/{name}', 'role': 'sfx', 'start': round(start, 3), 'end': round(start + len(y) / SR, 3), 'volume': 1, 'cue': role})
for p_ in placed:                                              # dip the bed under each effect (QA: effects were 7-10 dB under it)
    d = -3 if p_['cue'] == 'jump' else -7; i0 = int(max(0, p_['start'] - .05) * SR); i1 = min(N, int((p_['start'] + .5) * SR)); r = int(.08 * SR)
    g = np.ones(N); g[i0:i1] = db(d); g[max(0, i0 - r):i0] = np.linspace(1, db(d), i0 - max(0, i0 - r)); g[i1:i1 + r] = np.linspace(db(d), 1, len(g[i1:i1 + r]))
    music *= g[:, None]
music *= min(1, db(-1.5) / np.abs(music).max())                  # cap the bed's peaks (it clipped at +1.2 dB)
mix = music + total; peak = np.abs(mix).max(); mix *= min(1, db(-1) / peak)
save(f'{a.out}/music.wav', music); save(f'{a.out}/mix.wav', mix)
json.dump(placed, open(f'{a.out}/sfx.json', 'w'), indent=1)
print(f'music from {a.offset:.3f}s, {len(placed)} effects, mix peak {20 * np.log10(peak):.1f} dB')
