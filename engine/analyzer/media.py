"""Reading video and audio with ffmpeg: probe, frame streams, single frames, wav extraction."""
import json
import subprocess

import numpy as np

FF, FP = 'ffmpeg', 'ffprobe'


def probe(path):
    out = subprocess.run([FP, '-v', 'error', '-show_entries',
                          'stream=codec_type,width,height,r_frame_rate,nb_frames:stream_side_data=rotation:format=duration',
                          '-of', 'json', path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    num, den = v['r_frame_rate'].split('/')
    w, h = int(v['width']), int(v['height'])
    rot = next((abs(int(sd.get('rotation', 0))) for sd in v.get('side_data_list', []) if 'rotation' in sd), 0)
    if rot in (90, 270):   # phone footage stored sideways; ffmpeg auto-rotates when decoding
        w, h = h, w
    return {'width': w, 'height': h, 'fps': float(num) / float(den),
            'duration': float(j['format']['duration']),
            'has_audio': any(s['codec_type'] == 'audio' for s in j['streams'])}


def frames(path, w, h, fps=None, gray=False):
    """Yield every decoded frame (or `fps` frames per second) as uint8 arrays of h x w (x 3 for RGB)."""
    vf = (f'fps={fps},' if fps else '') + f'scale={w}:{h}:flags=area'
    pix, ch = ('gray', 1) if gray else ('rgb24', 3)
    proc = subprocess.Popen([FF, '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', pix, '-'],
                            stdout=subprocess.PIPE)
    size = w * h * ch
    try:
        while True:
            buf = proc.stdout.read(size)
            if len(buf) < size:
                break
            a = np.frombuffer(buf, np.uint8)
            yield a.reshape(h, w) if gray else a.reshape(h, w, 3)
    finally:
        proc.stdout.close()
        proc.wait()


def frame_at(path, t, w, h, gray=False):
    """One frame at time t (seconds), as an array, or None past the end."""
    pix, ch = ('gray', 1) if gray else ('rgb24', 3)
    buf = subprocess.run([FF, '-v', 'error', '-ss', f'{max(t, 0):.4f}', '-i', path, '-frames:v', '1',
                          '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', pix, '-'],
                         capture_output=True).stdout
    if len(buf) < w * h * ch:
        return None
    a = np.frombuffer(buf[:w * h * ch], np.uint8)
    return a.reshape(h, w) if gray else a.reshape(h, w, 3)


def extract_wav(path, out, rate=16000):
    subprocess.run([FF, '-v', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', str(rate), out], check=True)
    return out


def loudness(path):
    """Integrated loudness (LUFS), loudness range (LU) and true peak (dBFS) via ffmpeg's EBU R128 scanner."""
    err = subprocess.run([FF, '-hide_banner', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    summary = err[err.rfind('Summary:'):]
    def grab(label):
        for line in summary.splitlines():
            if line.strip().startswith(label):
                try:
                    return float(line.split(':')[1].split()[0])
                except ValueError:
                    return None
        return None
    return {'integrated_lufs': grab('I:'), 'range_lu': grab('LRA:'), 'true_peak_dbfs': grab('Peak:')}
