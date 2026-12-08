"""Build a synthetic reel whose edit is known exactly, so the analyzer can be checked against the truth.

Usage:  .venv/bin/python engine/tests/make_fixture.py      -> tests/fixtures/synthetic.mp4 + synthetic.truth.json
12s, 1080x1920, 30fps: 6 shots (a punch-in, a jump cut, a pan), 2-word captions in the lower band with a yellow
highlight word, a title card at the top for the whole reel, a spoken voice (macOS `say`) over a 120 BPM click,
with every cut on a beat.
"""
import json
import os
import subprocess
import tempfile

import librosa
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fixtures')
W, H, FPS, DUR = 1080, 1920, 30, 12.0
CW, CH = 1620, 2880                       # scene canvas, 1.5x the frame so we can punch in and pan
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
LINE = 'editing reels by hand takes forever so I taught Claude to cut them for me in two minutes flat'

# (start, end, scene, zoom, x_offset_start, x_offset_end, expected cut type into this shot)
SHOTS = [(0.0, 2.0, 0, 1.0, 0, 0, 'start'),
         (2.0, 3.5, 0, 1.4, 0, 0, 'punch-in'),
         (3.5, 5.0, 1, 1.0, 0, 0, 'new-shot'),
         (5.0, 6.0, 1, 1.0, 14, 14, 'jump-cut'),
         (6.0, 8.0, 2, 1.5, -180, 180, 'new-shot'),
         (8.0, 12.0, 3, 1.0, 0, 0, 'new-shot')]


def scene(seed):
    rng = np.random.default_rng(seed)
    im = Image.new('RGB', (CW, CH), tuple(int(v) for v in rng.integers(30, 90, 3)))
    d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, r = int(rng.integers(0, CW)), int(rng.integers(0, CH)), int(rng.integers(12, 110))
        c = tuple(int(v) for v in rng.integers(0, 255, 3))
        if rng.random() < 0.5:
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        else:
            d.rectangle([x - r, y - r // 2, x + r, y + r // 2], fill=c)
    return im


def view(canvas, zoom, xoff):
    """zoom 1.0 shows the full canvas; >1 crops the centre (punch-in); xoff pans the crop window."""
    cw, ch = CW / zoom, CH / zoom
    cx = CW / 2 + xoff
    box = (int(cx - cw / 2), int(CH / 2 - ch / 2), int(cx + cw / 2), int(CH / 2 + ch / 2))
    return canvas.crop(box).resize((W, H), Image.BILINEAR)


def main():
    os.makedirs(OUT, exist_ok=True)
    scenes = [scene(s) for s in range(4)]
    words = LINE.split()
    caps = [(i * 0.5 + 0.3, i * 0.5 + 0.8, words[2 * i:2 * i + 2]) for i in range(len(words) // 2) if i * 0.5 + 0.8 <= DUR]
    big, title = ImageFont.truetype(FONT, 92), ImageFont.truetype(FONT, 64)
    with tempfile.TemporaryDirectory() as tmp:
        video = os.path.join(tmp, 'v.mp4')
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', video],
                               stdin=subprocess.PIPE)
        for n in range(int(DUR * FPS)):
            t = n / FPS
            s = next(x for x in SHOTS if x[0] <= t < x[1])
            p = (t - s[0]) / (s[1] - s[0])
            im = view(scenes[s[2]], s[3], s[4] + (s[5] - s[4]) * p)
            d = ImageDraw.Draw(im)
            d.text((W / 2, 300), 'POV: YOU HATE EDITING', font=title, fill='white', anchor='mm', stroke_width=5, stroke_fill='black')
            for i, (a, b, ws) in enumerate(caps):
                if a <= t < b:
                    text = ' '.join(ws).upper()
                    if i % 3 == 2 and len(ws) == 2:          # highlight the second word in yellow
                        full = d.textlength(text, font=big)
                        x0 = W / 2 - full / 2
                        first = ws[0].upper() + ' '
                        d.text((x0, 1300), first, font=big, fill='white', anchor='lm', stroke_width=6, stroke_fill='black')
                        d.text((x0 + d.textlength(first, font=big), 1300), ws[1].upper(), font=big, fill='#FFD400',
                               anchor='lm', stroke_width=6, stroke_fill='black')
                    else:
                        d.text((W / 2, 1300), text, font=big, fill='white', anchor='mm', stroke_width=6, stroke_fill='black')
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        enc.wait()

        sr = 48000
        voice_aiff = os.path.join(tmp, 'voice.aiff')
        subprocess.run(['say', '-r', '190', '-o', voice_aiff, LINE], check=True)
        voice, _ = librosa.load(voice_aiff, sr=sr, mono=True)
        mix = np.zeros(int(DUR * sr), np.float32)
        start = int(0.3 * sr)
        voice = voice[:len(mix) - start]
        mix[start:start + len(voice)] += 0.5 * voice / (np.abs(voice).max() + 1e-9)
        click = (np.sin(2 * np.pi * 1000 * np.arange(int(0.03 * sr)) / sr) * np.hanning(int(0.03 * sr))).astype(np.float32)
        for b in np.arange(0, DUR, 0.5):
            i = int(b * sr)
            mix[i:i + len(click)] += 0.7 * click[:len(mix) - i]
        mix += 0.02 * np.sin(2 * np.pi * 110 * np.arange(len(mix)) / sr).astype(np.float32)   # quiet bed under it all
        wav = os.path.join(tmp, 'a.wav')
        sf.write(wav, np.clip(mix, -1, 1), sr)
        out = os.path.join(OUT, 'synthetic.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                        '-shortest', out], check=True)

    truth = {'cuts': [s[0] for s in SHOTS[1:]], 'cut_types': [s[6] for s in SHOTS[1:]],
             'pan_shot_index': 4, 'caption_band': 'lower', 'caption_case': 'ALL CAPS', 'caption_words': 2,
             'highlight_colour_near': '#FFD400', 'title_card': 'POV: YOU HATE EDITING', 'tempo_bpm': 120,
             'cuts_on_beat': True, 'spoken_words': LINE}
    with open(os.path.join(OUT, 'synthetic.truth.json'), 'w') as fh:
        json.dump(truth, fh, indent=1)
    print('wrote', out)


if __name__ == '__main__':
    main()
