"""Moment log: which stretches of a take are performance and which are setup.

Raw takes are full of setup: walking to and from the phone, checking the frame up close, a finger over the lens, an
empty room. A pick taken from setup reads as a mistake to the person who filmed it. This samples each clip and
labels every half second from the face (Apple Vision: position, size, head pitch and yaw) and the frame itself:

  covered  the lens is covered (dark, low detail)
  empty    nobody in frame
  close    the face is far bigger than at the mark: someone at the phone, checking or setting up
  edge     a face at the frame's edge: walking in or out
  down     at the mark, head pitched down (looking at the phone or the floor)
  mark     at the mark, facing the camera: performance

Usage: python -m editor.moments <clip> [<clip> ...] --out <shoot>/moments.md
"""
import argparse
import json
import os
import subprocess

import numpy as np

from analyzer import media


def _faces(rgb):
    import io
    import Vision
    from Foundation import NSData
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, format='PNG')
    data = NSData.dataWithBytes_length_(buf.getvalue(), len(buf.getvalue()))
    req = Vision.VNDetectFaceRectanglesRequest.alloc().init()
    req.setRevision_(3)
    Vision.VNImageRequestHandler.alloc().initWithData_options_(data, None).performRequests_error_([req], None)
    out = []
    for r in req.results() or []:
        b = r.boundingBox()
        pitch = r.pitch() if hasattr(r, 'pitch') and r.pitch() is not None else None
        yaw = r.yaw() if r.yaw() is not None else None
        out.append({'cx': b.origin.x + b.size.width / 2, 'cy': 1 - (b.origin.y + b.size.height / 2), 'h': b.size.height,
                    'pitch': float(pitch) if pitch is not None else None, 'yaw': float(yaw) if yaw is not None else None})
    return out


def sample(path, every=0.5, width=360):
    info = media.probe(path)
    w = width
    h = int(round(info['height'] * w / info['width'] / 2) * 2)
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:v:0', '-vf', f'fps={1 / every},scale={w}:{h}',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    rows = []
    for i in range(n):
        f = np.frombuffer(raw, np.uint8, w * h * 3, i * w * h * 3).reshape(h, w, 3)
        faces = sorted(_faces(f), key=lambda x: -x['h'])
        rows.append({'t': round(i * every, 2), 'bright': float(f.mean()), 'detail': float(f.std()), 'face': faces[0] if faces else None})
    return rows


def label(rows):
    hs = sorted(r['face']['h'] for r in rows if r['face'])
    mark_h = hs[len(hs) // 3] if hs else 0.1          # the usual face size at the mark (lower third: standing back)
    for r in rows:
        f = r['face']
        if r['detail'] < 18:
            r['state'] = 'covered'
        elif not f:
            r['state'] = 'empty'
        elif f['h'] > mark_h * 1.8:
            r['state'] = 'close'
        elif f['cx'] < 0.2 or f['cx'] > 0.8:
            r['state'] = 'edge'
        elif f['pitch'] is not None and f['pitch'] > 0.35:
            r['state'] = 'down'
        else:
            r['state'] = 'mark'
    return rows, mark_h


def runs(rows):
    out = []
    for r in rows:
        if out and out[-1]['state'] == r['state']:
            out[-1]['end'] = r['t'] + 0.5
        else:
            out.append({'state': r['state'], 'start': r['t'], 'end': r['t'] + 0.5})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('clips', nargs='+')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    md = ['# Moment log', '', 'Labels per half second (see `editor/moments.py`). Only **mark** stretches are '
          'performance; picks come from them, then get checked by eye at 8 fps.', '']
    data = {}
    for c in a.clips:
        rows, mark_h = label(sample(c))
        rs = runs(rows)
        data[os.path.basename(c)] = {'mark_face_h': mark_h, 'runs': rs}
        md += [f'## {os.path.basename(c)}', '', f'Face height at the mark: {mark_h:.3f} of the frame.', '',
               '| from | to | state |', '|---|---|---|']
        md += [f"| {r['start']:.1f} | {r['end']:.1f} | {'**mark**' if r['state'] == 'mark' else r['state']} |" for r in rs if r['end'] - r['start'] >= 0.5]
        md.append('')
    open(a.out, 'w').write('\n'.join(md))
    json.dump(data, open(os.path.splitext(a.out)[0] + '.json', 'w'), indent=1)
    print('moments ->', a.out)


if __name__ == '__main__':
    main()
