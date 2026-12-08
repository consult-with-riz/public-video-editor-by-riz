"""Graphics: what a reel puts on screen beyond the footage and the captions, and how it uses it.

A reel's graphics are measured as events (a stretch of time with designed material on screen) from two signals:
- graphic text: text the OCR reads that is not a caption and not a fixed watermark or title (labels, numbers, headlines)
- graphic imagery: a sudden rise in flat, synthetic-looking area (cards, cut-outs, charts, full-screen takeovers)

Per reel it reports how often graphics appear, how long they stay, how much of the screen they take, and the
"echo" rate: how often a graphic just repeats the words being spoken at that moment. Echoing the speech is the
signature of an automated edit; designed graphics add something the voice does not say.

Usage:  .venv/bin/python -m analyzer.graphics <analysis json> [...]
"""
import json
import os
import re
import sys

import numpy as np

from . import media
from .captions import WORD, _norm

FPS = 4
STOP = set('a an the and or but to of for in on at with my your our their is are was were be been it this that i you we they he '
           'she so if as from by not no yes do did have has had just like um uh oh okay yeah'.split())


def _flat_fraction(rgb):
    """Share of the frame made of flat, synthetic-looking blocks (near-zero texture), which is how cards, charts,
    solid backgrounds and graphic shapes differ from camera footage (noise, texture, blur gradients)."""
    g = rgb.astype(np.float32).mean(axis=2)
    h, w = g.shape
    b = 9
    g = g[:h - h % b, :w - w % b].reshape(h // b, b, w // b, b)
    std = g.std(axis=(1, 3))
    return float((std < 1.6).mean())


def _content_words(text):
    return [w for w in (x.lower() for x in WORD.findall(text)) if w not in STOP and len(w) > 1]


def measure(analysis_json):
    d = json.load(open(analysis_json))
    base = os.path.splitext(analysis_json)[0]
    path = d['file'] if os.path.isabs(d['file']) else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), d['file'])
    info, dur = d['video'], d['video']['duration']
    words = json.load(open(base + '-words.json')) if os.path.exists(base + '-words.json') else []
    ocr = json.load(open(base + '-ocr.json')) if os.path.exists(base + '-ocr.json') else []
    cap_tl = d['captions'].get('timeline', [])
    persistent = {_norm(o['text']) for o in d['captions'].get('overlays', [])}

    # graphic text: OCR lines that are not captions on screen at that moment and not fixed overlays
    def is_caption(t, text):
        n = _norm(text)
        return any(c['start'] - 0.25 <= t <= c['end'] + 0.25 and n and n in _norm(c['text']) for c in cap_tl)
    text_frames = []
    for f in ocr:
        lines = [b for b in f['boxes'] if _norm(b['text']) not in persistent and b['box'][3] >= 0.012
                 and not is_caption(f['t'], b['text']) and re.search(r'[A-Za-z0-9]', b['text'])]
        area = sum(b['box'][2] * b['box'][3] for b in lines)
        text_frames.append((f['t'], lines, area))

    # graphic imagery: flat-area fraction, compared with its own running median (a jump = something placed on screen)
    W = 240
    H = int(round(W * info['height'] / info['width']))
    flat = [(n / FPS, _flat_fraction(rgb)) for n, rgb in enumerate(media.frames(path, W, H, fps=FPS))]
    fv = np.array([v for _, v in flat]) if flat else np.zeros(1)
    k = int(FPS * 3)
    med = np.array([np.median(fv[max(0, i - k):i + k + 1]) for i in range(len(fv))])
    ft = np.array([t for t, _ in flat])

    def flat_at(t):
        i = int(np.clip(round(t * FPS), 0, len(fv) - 1))
        return fv[i], med[i]

    # events: graphic text present, or flat area jumps well above the shot's usual level
    active = []
    for t in np.arange(0, dur, 1 / FPS):
        tf = min(text_frames, key=lambda x: abs(x[0] - t)) if text_frames else (t, [], 0.0)
        v, m = flat_at(t)
        has_text = abs(tf[0] - t) < 0.21 and tf[2] > 0.004
        jump = v - m > 0.12 or v > 0.55
        active.append((round(float(t), 2), has_text, jump, v, tf[1] if has_text else []))
    events, cur = [], None
    for t, has_text, jump, v, lines in active:
        if has_text or jump:
            if cur and t - cur['end'] <= 0.5:
                cur['end'] = t + 1 / FPS
                cur['peak_flat'] = max(cur['peak_flat'], v)
                cur['text'] |= {b['text'] for b in lines}
            else:
                cur = {'start': t, 'end': t + 1 / FPS, 'peak_flat': v, 'text': {b['text'] for b in lines}}
                events.append(cur)
        elif cur and t - cur['end'] > 0.5:
            cur = None
    events = [e for e in events if e['end'] - e['start'] >= 0.4]

    # echo: share of a graphic's words that are being spoken around it
    for e in events:
        gw = set(_content_words(' '.join(e['text'])))
        said = set(_content_words(' '.join(w['text'] for w in words if e['start'] - 1.5 <= w['start'] <= e['end'] + 1.5)))
        e['words'] = len(gw)
        e['echo'] = round(len(gw & said) / len(gw), 2) if gw else None
        e['full_screen'] = bool(e['peak_flat'] > 0.45)
        e['text'] = sorted(e['text'])[:6]
    with_text = [e for e in events if e['echo'] is not None]
    mins = dur / 60
    return {
        'file': d['file'], 'duration_s': round(dur, 1),
        'graphics_per_min': round(len(events) / mins, 1) if mins else 0,
        'graphic_screen_time_share': round(sum(e['end'] - e['start'] for e in events) / dur, 2) if dur else 0,
        'graphic_duration_median_s': round(float(np.median([e['end'] - e['start'] for e in events])), 2) if events else None,
        'full_screen_share': round(sum(e['full_screen'] for e in events) / len(events), 2) if events else None,
        'echo_share': round(float(np.mean([e['echo'] for e in with_text])), 2) if with_text else None,
        'events': [{**e, 'start': round(e['start'], 2), 'end': round(e['end'], 2), 'peak_flat': round(float(e['peak_flat']), 2)} for e in events],
    }


def main():
    for p in sys.argv[1:]:
        r = measure(p)
        out = os.path.splitext(p)[0] + '-graphics.json'
        json.dump(r, open(out, 'w'), indent=1)
        print(f"{os.path.basename(p)}: {r['graphics_per_min']}/min, on screen {r['graphic_screen_time_share']:.0%}, "
              f"median {r['graphic_duration_median_s']}s, full-screen {r['full_screen_share']}, echo {r['echo_share']}")


if __name__ == '__main__':
    main()
