"""Audio QA: what a listener would notice, measured, since nobody on this side can listen.

The mix is rebuilt from the plan as three stems (voice from the source, music with its level, ducking and fades,
every sound effect at its start and gain), the same way the renderer builds it, and the stems are measured against
each other in 0.4s windows. The finished render is checked for clipping, clicks at cuts and dead air, and is
transcribed twice (as it is, and through a phone-speaker filter) and compared with the voice-only render: if the
transcriber loses words in the mix that it heard in the voice-only version, a viewer on a phone loses them too.

Thresholds (from the taste log): music sits at least 10 dB under the voice while he speaks (rules 8, 15); each
effect peaks at least 4 dB above the music around it (rule 15) and no more than 3 dB above the voice when they
overlap; nothing clips; no silent gaps over 1.0s except the closing fade (Riz's own edits keep ~0.9s beats).

Usage: python -m editor.audioqa <plan.json>   (also run from editor.qa)
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

from editor.scriptcheck import run_timed

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo root (code lives in engine/)
SR = 22050
WIN = 0.4


def load(path, start=0.0, dur=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{max(0, start):.3f}', '-i', path]
    if dur:
        cmd += ['-t', f'{dur:.3f}']
    # average the channels (ffmpeg's default -ac 1 downmix adds ~3 dB to sound that's the same in both channels)
    cmd += ['-map', '0:a:0', '-af', 'aformat=channel_layouts=stereo,pan=mono|c0=0.5*c0+0.5*c1', '-ar', str(SR), '-f', 'f32le', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def db(x):
    return 20 * np.log10(max(float(x), 1e-9))


def rms_windows(y):
    n = int(WIN * SR)
    k = len(y) // n
    if k == 0:
        return np.array([])
    return np.sqrt((y[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)


def stems(plan, shoot):
    dur = plan['duration']
    n = int(dur * SR) + 1
    voice, music, sfx = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32)
    src = os.path.join(shoot, 'work', 'source.mp4')
    vol = plan.get('source_volume', 1.0)
    for sg in plan['segments']:
        if sg['kind'] == 'freeze' or not vol:
            continue
        sp = sg.get('speed') or 1.0
        y = load(src, sg['src_in'], sg['src_out'] - sg['src_in'])
        if sp != 1.0 and len(y):
            y = np.interp(np.linspace(0, len(y) - 1, int(len(y) / sp)), np.arange(len(y)), y).astype(np.float32)
        a = int(sg['out_start'] * SR)
        m = min(len(y), n - a)
        voice[a:a + m] += y[:m] * sg.get('volume', vol)
    m = plan['audio'].get('music')
    if m:
        y = load(os.path.join(ROOT, m['file']), m.get('offset_s', 0) or 0, dur + 0.5)[:n]
        t = np.arange(len(y)) / SR
        g = np.full(len(y), 10 ** (-m['db_under_voice'] / 20))
        for a, b in plan['audio']['speech']:
            g[(t >= a - 0.15) & (t <= b + 0.25)] *= 10 ** (-m.get('duck_db', 0) / 20)
        g *= np.clip(t / 0.8, 0, 1)
        fade = 0.06 if plan.get('ending') == 'hard' else max(1.0, plan.get('fade_out_s') or 0)
        g *= np.clip((dur - t) / fade, 0, 1)
        if m.get('plays'):               # the music stops and restarts with the story: rebuild each play as the renderer does
            y = np.zeros(n, np.float32)
            for pl in m['plays']:
                seg = load(os.path.join(ROOT, m['file']), pl['offset'], pl['end'] - pl['start'])
                a0 = int(pl['start'] * SR)
                k = min(len(seg), n - a0)
                if k <= 0:
                    continue
                ramp = np.minimum(1, np.minimum(np.arange(k) / (0.1 * SR), (k - np.arange(k)) / (0.2 * SR)))
                y[a0:a0 + k] += seg[:k] * ramp
            y = y[:len(g)] if len(y) >= len(g) else np.pad(y, (0, len(g) - len(y)))
        music[:len(y)] = y * g
    for x in plan['audio']['sfx']:
        y = load(os.path.join(ROOT, x['file']), 0, 3.6) * 10 ** (x['db'] / 20)
        a = int((x.get('start', x['at'])) * SR)
        if a >= n:
            continue
        k = min(len(y), n - a)
        sfx[a:a + k] += y[:k]
    return voice, music, sfx


def transcribe(path, phone=False):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, 'a.wav')
        af = ['-af', 'highpass=f=350,lowpass=f=7000,acompressor=threshold=-18dB:ratio=3'] if phone else []
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', '16000', *af, wav], check=True)
        out = run_timed([sys.executable, '-m', 'analyzer.transcribe', wav], cwd=ROOT).stdout
    try:
        return [w['text'] for w in json.loads(out)]
    except json.JSONDecodeError:
        return []


def norm(words):
    return [re.sub(r"[^a-z0-9@']", '', w.lower()) for w in words if re.sub(r"[^a-z0-9@']", '', w.lower())]


def recall(expected, heard):
    if not expected:
        return None
    sm = difflib.SequenceMatcher(a=expected, b=heard, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(expected)


def check(plan_path, transcribe_words=True, render_checks=True):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    final = os.path.join(shoot, 'out', f'{name}.mp4')
    voice_only = os.path.join(shoot, 'out', f'{name}-voice-only.mp4')
    fails, notes = [], []
    dur = plan['duration']
    v, m, s = stems(plan, shoot)
    rv, rm, rs = rms_windows(v), rms_windows(m), rms_windows(s)
    t = np.arange(len(rv)) * WIN

    # music under the voice while he speaks
    talking = np.array([any(a <= ti <= b for a, b in plan['audio']['speech']) for ti in t]) & (rv > 10 ** (-45 / 20))
    if talking.any() and rm.any():
        gap = np.array([db(a) - db(b) for a, b in zip(rv[talking], rm[talking])])
        low = (gap < 10).mean()
        notes.append(f'voice over music while speaking: median {np.median(gap):.1f} dB (target ≥10)')
        if low > 0.15:
            bad = t[talking][gap < 10][:5]
            fails.append(f'music within 10 dB of the voice in {low:.0%} of speech ({", ".join(f"{x:.1f}s" for x in bad)}…)')

    # each effect above the music and not over the voice. Rapid repeats (ticks under typing, a filling grid) are a
    # deliberately soft texture: reported, not failed.
    times = sorted(x['at'] for x in plan['audio']['sfx'])
    mm = plan['audio'].get('music') or {}
    music_drives = plan.get('music_drives') or (not plan['audio']['speech'] and mm.get('db_under_voice', 99) <= 6)   # the track is the show (no voice, or a montage)
    if music_drives:
        notes.append('music drives (no voice): effects are judged as part of the track, not above it')
    for x in plan['audio']['sfx']:
        texture = sum(1 for u in times if abs(u - x['at']) < 0.5) > 2
        a = int(x['at'] / WIN)
        if a >= len(rs):
            continue
        w = slice(max(0, a - 1), min(len(rs), a + 2))
        peak = db(rs[w].max())
        mus = db(rm[w].mean()) if rm.any() else -120
        voi = db(rv[w].max())
        if peak - mus < 4 and mus > -50 and texture:
            notes.append(f'"{x["sound"]}" at {x["at"]:.2f}s (a repeated texture) sits {peak - mus:+.1f} dB over the music')
        elif peak - mus < 4 and mus > -50 and music_drives:
            notes.append(f'"{x["sound"]}" at {x["at"]:.2f}s sits {peak - mus:+.1f} dB against the track (music drives)')
        elif peak - mus < 4 and mus > -50:
            fails.append(f'"{x["sound"]}" at {x["at"]:.2f}s is only {peak - mus:+.1f} dB over the music (want ≥4)')
        speaking = any(sa - 0.1 <= x['at'] <= sb + 0.1 for sa, sb in plan['audio']['speech'])   # 'over the voice' only means something while he talks
        if voi > -40 and peak - voi > 3 and speaking:
            fails.append(f'"{x["sound"]}" at {x["at"]:.2f}s is {peak - voi:+.1f} dB over the voice')

    # the finished render: clipping, clicks at cuts, dead air
    y = load(final) if render_checks else np.zeros(0, np.float32)   # preflight judges the plan, never a stale render
    if len(y):
        pk = float(np.abs(y).max())
        clipped = int((np.abs(y) > 0.999).sum())
        notes.append(f'render peak {db(pk):.1f} dBFS')
        if clipped > 10:
            fails.append(f'{clipped} clipped samples')
        d = np.abs(np.diff(y))
        base = np.percentile(d, 99.5) + 1e-6
        for sg in plan['segments'][1:]:
            # a cut that carries its own transient (a jump tick, a knock) can't be judged here: the sound IS a click by
            # design (5 Nov: the role tick tripped this on whichever cuts it landed). Those cuts are checked on the
            # source instead, before rendering (editor.preflight: sound on both sides of the cut).
            if any(abs(x['at'] - sg['out_start']) < 0.05 for x in plan['audio']['sfx']):
                continue
            c = int(sg['out_start'] * SR)
            w = d[max(0, c - 220):c + 220]
            if len(w) and w.max() > 6 * base and np.abs(y[max(0, c - 220):c + 220]).max() > 0.05:
                fails.append(f'possible click at the cut {sg["out_start"]:.2f}s')
        r = rms_windows(y)
        quiet = r < 10 ** (-50 / 20)
        run = 0
        for i, q in enumerate(quiet):
            run = run + 1 if q else 0
            beat = any(g['at'] - 0.5 <= i * WIN <= g['at'] + g['dur'] + 0.5 for g in plan.get('graphics', []) if g.get('props', {}).get('intended_black'))
            end_ok = dur - (plan.get('fade_out_s') or 0) - 0.2 if plan.get('ending') != 'hard' else plan['segments'][-1]['out_end']
            if plan['audio'].get('speech'):            # the landing after the last word is a hold, not dead air
                end_ok = min(end_ok, plan['audio']['speech'][-1][1] + 0.3)
            if run * WIN > 1.0 and i * WIN < end_ok and not beat and not plan.get('raw'):   # a raw cut keeps his pauses
                fails.append(f'dead air around {i * WIN:.1f}s')
                break

    # can a viewer still make out the words? (only when there is speech to hear)
    if transcribe_words and plan['audio']['speech'] and plan.get('captions') and os.path.exists(final):
        expected = norm(' '.join(c['text'] for c in plan['captions'] if not c.get('kind')).split())
        # transcribe only where someone speaks (each speech run, padded): a long music-only stretch before the first word
        # derails the transcriber and it then hears nothing at all (test-6, 5 Nov: 10% heard on the whole file, 100% on
        # the line). Every file gets the same windows, so the comparison stays fair.
        def speech_only(path):
            if not plan.get('music_drives'):
                return path
            d = tempfile.mkdtemp()
            out = os.path.join(d, 'speech.wav')
            parts = ''.join(f"between(t,{max(0, a - 0.4):.2f},{b + 0.4:.2f})+" for a, b in plan['audio']['speech']).rstrip('+')
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', path, '-map', '0:a:0', '-af',
                            f"aselect='{parts}',asetpts=N/SR/TB", out], check=True)
            return out
        base_words = norm(transcribe(speech_only(voice_only))) if os.path.exists(voice_only) else None
        mix_words, phone_words = norm(transcribe(speech_only(final))), norm(transcribe(speech_only(final), phone=True))
        rb = recall(expected, base_words) if base_words is not None else None
        rx, rp = recall(expected, mix_words), recall(expected, phone_words)
        notes.append('words heard: ' + ', '.join(f'{k} {v:.0%}' for k, v in [('voice only', rb), ('mix', rx), ('phone', rp)] if v is not None))
        ref = rb if rb is not None else 1.0
        # at least two words lost: with few words, one transcriber flip ("work"/"good" on identical audio, test-6:
        # mix and voice-only differed by -53 dB in that window) moves the score 10% on its own
        few = max(2, round(0.05 * len(expected))) / max(1, len(expected))
        if rx is not None and ref - rx > max(0.05, few - 1e-6):
            fails.append(f'the mix hides words: {rx:.0%} heard vs {ref:.0%} voice-only (music or effects masking speech)')
        # phone vs phone: the phone filter costs words on the bare voice too (test-6: "getting" -> "get it" in both), so
        # only what the music and effects take away on a phone counts
        base_phone = recall(expected, norm(transcribe(speech_only(voice_only), phone=True))) if os.path.exists(voice_only) else ref
        if rp is not None and base_phone - rp > max(0.08, few - 1e-6):
            fails.append(f'on a phone speaker {rp:.0%} of words survive vs {base_phone:.0%} for the voice alone on the same speaker')
    return fails, notes


def main():
    fails, notes = check(sys.argv[1])
    for f in fails:
        print('FAIL', f)
    for n in notes:
        print('-', n)


if __name__ == '__main__':
    main()
