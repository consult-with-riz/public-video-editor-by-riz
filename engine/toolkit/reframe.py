"""Vertical main track from landscape footage: keep ranges, a crop that follows Riz's face (MediaPipe, smoothed), and a
punch-in staircase centred on his face. Also the voice, cut with tiny fades. Run facetrack.py over the same ranges first.

    ../../../engine/toolkit/.venv/bin/python ../../../engine/toolkit/reframe.py work/cut.json work/main   (from working-files)
cut.json: {"source": path, "ranges": [[a, b], ...], "zoom": [[t_out, z], ...], "grade": "<ffmpeg -vf>",
           "out": [1080, 1920] (default; [1080, 1350] for 4:5)}
Writes <out>/clean.mp4 (picture, 1080x1920, 30 fps), <out>/voice.wav, <out>/frames.json (per output frame: source
time and the crop box) so the graphic segments (paper background, split) reuse the exact same framing.
"""
import json, subprocess, sys, os
import numpy as np, cv2

FPS, OW, OH = 30, 1080, 1920
SW, SH = 3840, 2160                          # replaced by the source size from face.json
BASE_W = SH * OW / OH                        # 1215 for 4K → 9:16: the widest crop at full height


def setup(cut):
    global OW, OH, SW, SH, BASE_W
    OW, OH = cut.get('out', [1080, 1920])
    SW, SH = json.load(open('work/face.json')).get('size', [3840, 2160]); SW, SH = int(SW), int(SH)
    BASE_W = min(SW, SH * OW / OH)


def load_face(path='work/face.json'):
    d = json.load(open(path)); fps = d['fps']; f = {int(k): v for k, v in d['frames'].items()}
    xs = np.median([v[0] for v in f.values()]); hs = np.median([v[3] for v in f.values()])
    f = {k: v for k, v in f.items() if abs(v[0] - xs) < 400 and abs(v[3] - hs) < 200}      # drop false hits (hands, painting)
    return fps, f


def track(fps, face, a, b):
    """Smoothed face centre (x, y) for every output frame of the source range a..b."""
    n = int(round((b - a) * FPS)); ts = a + np.arange(n) / FPS
    idx = np.array(sorted(face)); fx = np.array([face[i][0] for i in idx]); fy = np.array([face[i][1] for i in idx])
    src = ts * fps
    x = np.interp(src, idx, fx); y = np.interp(src, idx, fy)
    k = int(FPS * 1.6) | 1; ker = np.hanning(k); ker /= ker.sum()                 # ~1.6 s low-pass: follows, never jitters
    pad = lambda v: np.pad(v, k // 2, mode='edge')
    return ts, np.convolve(pad(x), ker, 'valid'), np.convolve(pad(y), ker, 'valid')


def plan(cut):
    fps, face = load_face()
    frames, t_out = [], 0.0
    zoom = sorted(cut.get('zoom', [[0, 1.0]]))
    for a, b in cut['ranges']:
        ts, xs, ys = track(fps, face, a, b)
        for t, x, y in zip(ts, xs, ys):
            tz = len(frames) / FPS
            z = [zz for tt, zz in zoom if tt <= tz + 1e-6][-1]
            w, h = BASE_W / z, SH / z
            left = float(np.clip(x - w / 2, 0, SW - w)); top = float(np.clip(y - .40 * h, 0, SH - h))
            frames.append({'src': round(float(t), 4), 'box': [round(left, 1), round(top, 1), round(w, 1), round(h, 1)]})
    return frames


def frame_reader(source, frames):
    """Yield 1080x1920 frames for the plan, decoding each keep range once."""
    i = 0
    while i < len(frames):
        j = i
        while j + 1 < len(frames) and abs(frames[j + 1]['src'] - frames[j]['src'] - 1 / FPS) < .02: j += 1
        a = frames[i]['src']; n = j - i + 1
        p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a:.4f}', '-i', source, '-frames:v', str(n),
                              '-vf', f'fps={FPS}', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
        for k in range(n):
            buf = p.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3: break
            img = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
            l, t, w, h = frames[i + k]['box']
            crop = img[int(t):int(t + h), int(l):int(l + w)]
            yield cv2.resize(crop, (OW, OH), interpolation=cv2.INTER_AREA)
        p.stdout.close(); p.wait()
        i = j + 1


def main():
    cut = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); setup(cut)
    frames = plan(cut); json.dump({'fps': FPS, 'frames': frames}, open(f'{out}/frames.json', 'w'))
    enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}',
                            '-r', str(FPS), '-i', '-', '-vf', cut.get('grade', 'null'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                            f'{out}/clean.mp4'], stdin=subprocess.PIPE)
    n = 0
    for img in frame_reader(cut['source'], frames):
        enc.stdin.write(img.tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    # voice: each range with 8 ms fades, joined
    parts = []
    for k, (a, b) in enumerate(cut['ranges']):
        pth = f'{out}/v{k}.wav'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(a), '-t', str(round(round((b - a) * FPS) / FPS, 4)), '-i', cut['source'],
                        '-vn', '-ac', '1', '-ar', '48000', '-af', f"afade=t=in:d=0.008,afade=t=out:st={round(round((b - a) * FPS) / FPS, 4) - .008}:d=0.008", pth], check=True)
        parts.append(pth)
    with open(f'{out}/vlist.txt', 'w') as f: f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{out}/vlist.txt', f'{out}/voice.wav'], check=True)
    print(f'{n}/{len(frames)} frames, {len(frames) / FPS:.2f} s -> {out}/clean.mp4, voice.wav')


if __name__ == '__main__':
    main()
