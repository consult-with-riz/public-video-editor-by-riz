"""Run from the shoot's working-files folder with the editor's venv (../../../.venv/bin/python ../../../engine/toolkit/audio.py).
Build the audio pieces from out/edit-plan.json: voice stem, music bed (ducked, out before the last line),
each sound effect alone at the brand level, and a full mix for QA. Run with the editor's venv."""
import json, os, subprocess, numpy as np
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))   # video-editor-by-riz
SR = 48000
import os as _os
O = _os.environ.get('OUTDIR', 'out'); V = _os.environ.get('VOICEDIR', 'voice')
plan = json.load(open(f'{O}/edit-plan.json')); END = plan['end']
roles = json.load(open(f'{R}/rules/brand/riz.json'))['sound']['roles']
times = json.load(open(f'{V}/timings.json'))
os.makedirs(f'{O}/audio/sfx', exist_ok=True)

def load(path, af=''):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()
def save(path, y):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', path], input=y.astype(np.float32).tobytes(), check=True)
def db(x): return 10 ** (x / 20)
N = int(END * SR)
fit = lambda y: np.pad(y, (0, max(0, N - len(y))))[:N]

VCHAIN = _os.environ.get('VOICE_CHAIN', '')                # e.g. compression for a voice whose key words dip
voice = fit(load(f'{V}/voice.wav', (VCHAIN + ',' if VCHAIN else '') + 'loudnorm=I=-16:TP=-1.5:LRA=11'))
if _os.environ.get('ROOM_TONE'):                               # faint room tone so pauses are not digital silence
    rng = np.random.default_rng(1); tone = np.cumsum(rng.standard_normal(N)) ; tone -= np.convolve(tone, np.ones(4800) / 4800, 'same')
    voice = voice + tone / (np.abs(tone).max() + 1e-9) * db(float(_os.environ['ROOM_TONE']))
# music: Lo-Fi 01, 24 dB under, ducked 6 dB while the voice speaks, out (0.35 s fade) before the last line
MT = _os.environ.get('MUSIC', 'lo-fi-01'); MOFF = float(_os.environ.get('MUSIC_OFFSET', 0))
music = load(f'{R}/references/sound/music/{MT}.mp3', 'loudnorm=I=-16:TP=-1.5')[int(MOFF * SR):]
music = fit(np.tile(music, int(np.ceil(N / len(music))))) * db(-24)
env = np.convolve(np.abs(voice), np.ones(2400) / 2400, 'same') > 0.01
duck = np.convolve(env.astype(float), np.ones(9600) / 9600, 'same')         # ~0.2 s attack/release
music *= 1 - (1 - db(-6)) * np.clip(duck * 2, 0, 1)
out_line = _os.environ.get('MUSIC_OUT', 'year' if 'year' in times else '')   # test-12: out before the last line
if _os.environ.get('MUSIC_OUT_AT'):                             # out at an absolute time (test-14: after "waiting for?")
    k = int(float(_os.environ['MUSIC_OUT_AT']) * SR); f = int(.3 * SR); music[k:k + f] *= np.linspace(1, 0, f); music[k + f:] = 0
elif out_line:
    t_out = times[out_line]['end']; k = int(t_out * SR); f = int(.35 * SR)
    music[k:k + f] *= np.linspace(1, 0, f); music[k + f:] = 0
else:                                                                     # ease out with the picture over the last 1.5 s
    f = int(1.5 * SR); music[-f:] *= np.linspace(1, 0, f)
if _os.environ.get('MUSIC_DIP'):                               # "from,to,dB": dip the bed (test-13: under the payoff swell)
    a0, a1, ddb = map(float, _os.environ['MUSIC_DIP'].split(',')); g = np.ones(N); i0, i1, r = int(a0 * SR), int(a1 * SR), int(.25 * SR)
    g[i0:i1] = db(ddb); g[i0 - r:i0] = np.linspace(1, db(ddb), r); g[i1:i1 + r] = np.linspace(db(ddb), 1, r); music *= g
music[:int(.6 * SR)] *= np.linspace(0, 1, int(.6 * SR))
# effects: each alone, at the brand level; risers and swells end on their moment
sfx_total = np.zeros(N); placed = []
for i, (t, role, *g) in enumerate(sorted(plan['sfx'])):
    r = roles[role]; y = load(f"{R}/references/sound/sfx/{r['sound']}.wav") * db(r['db'] + (g[0] if g else 0))
    start = t - len(y) / SR if role in ('arrive', 'payoff') else t
    start = max(0, start); a = int(start * SR); y = y[:N - a]
    sfx_total[a:a + len(y)] += y
    name = f"{i + 1:02d}-{role}-{r['sound']}-at-{int(start // 60)}m{start % 60:04.1f}s.wav"
    save(f'{O}/audio/sfx/{name}', y); placed.append({'file': f'sfx/{name}', 'role': 'sfx', 'start': round(start, 3), 'end': round(start + len(y) / SR, 3), 'volume': 1, 'cue': role})
mix = voice + music + sfx_total
peak = np.abs(mix).max(); mix *= min(1, db(-1) / peak)
save(f'{O}/audio/voice.wav', voice); save(f'{O}/audio/music.wav', music); save(f'{O}/audio/mix.wav', mix)
json.dump(placed, open(f'{O}/audio/sfx.json', 'w'), indent=1)
lv = lambda y: 20 * np.log10(np.sqrt(np.mean(y[np.abs(y) > 1e-4] ** 2)) + 1e-9)
print(f'voice {lv(voice):.1f} dBFS rms, music {lv(music):.1f}, effects placed {len(placed)}, mix peak {20*np.log10(peak):.1f} dB')
