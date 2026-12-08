"""Reduce background noise in the editing proxy's audio, at one of five levels Riz picks in the Edit requests sheet.

    .venv/bin/python -m editor.denoise shoots/<shoot> <level>        level: super-light | light | medium | strong | super-strong
    .venv/bin/python -m editor.denoise shoots/<shoot> <level> --preview 20   writes a before/after 20 s clip pair, changes nothing

Runs on work/source.mp4 before the cut is built. The first run keeps the untouched audio in work/source-original.mp4,
and every later run starts from that copy, so levels never stack and "none" puts the original back. The video
stream is copied, never re-encoded. Word timings don't move: the transcript can come from either file.
The voice stays at its recorded level (taste: no loudness boost); only the noise floor comes down.
"""
import os
import shutil
import subprocess
import sys

# afftdn: nr = how many dB the noise comes down; nf = the noise floor it assumes. A high-pass under the voice
# removes rumble (air con, traffic, mic handling) at every level above super-light. Stronger levels risk a
# "underwater" voice: listen to the preview before choosing strong or super-strong.
LEVELS = {
    'super-light':  'afftdn=nr=4:nf=-50',
    'light':        'highpass=f=70,afftdn=nr=8:nf=-45',
    'medium':       'highpass=f=80,afftdn=nr=12:nf=-42',
    'strong':       'highpass=f=90,afftdn=nr=18:nf=-38:tn=1',
    'super-strong': 'highpass=f=100,afftdn=nr=25:nf=-35:tn=1,anlmdn=s=4',
}


def key(level):
    return level.strip().lower().replace(' ', '-')


def denoise(shoot, level, preview=None):
    level = key(level)
    work = os.path.join(shoot, 'work')
    src, orig = os.path.join(work, 'source.mp4'), os.path.join(work, 'source-original.mp4')
    if not os.path.exists(orig):
        if not os.path.exists(src):
            raise SystemExit(f'no {src}: build the editing proxy first')
        shutil.copy2(src, orig)
    if level in ('none', ''):
        shutil.copy2(orig, src)
        print('noise reduction: none (original audio restored)')
        return src
    if level not in LEVELS:
        raise SystemExit(f'unknown level {level!r}: one of {", ".join(LEVELS)} or none')
    if preview:
        outdir = os.path.join(shoot, 'denoise-preview')
        os.makedirs(outdir, exist_ok=True)
        before, after = os.path.join(outdir, 'before.wav'), os.path.join(outdir, f'after-{level}.wav')
        cut = ['-t', str(preview)]
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', orig, *cut, '-vn', before], check=True)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', orig, *cut, '-vn', '-af', LEVELS[level], after], check=True)
        print('->', before, '\n->', after)
        return after
    tmp = os.path.join(work, 'source-denoise.tmp.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', orig, '-map', '0:v:0', '-map', '0:a:0', '-c:v', 'copy',
                    '-af', LEVELS[level], '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, src)
    print(f'noise reduction: {level} -> {src}')
    return src


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    p = sys.argv.index('--preview') if '--preview' in sys.argv else None
    sec = float(sys.argv[p + 1]) if p else None
    if p:
        args = [a for a in args if a != sys.argv[p + 1]]
    if len(args) != 2:
        raise SystemExit(__doc__)
    denoise(os.path.abspath(args[0]), args[1], sec)
