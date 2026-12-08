"""Compare a render with a reference reel (best: one of Riz's own posted reels), measure by measure.

Usage:  python -m editor.compare <render.mp4> <reference.mp4> [--plan plan.json] [--out dir]

Both videos are analysed with the analyzer (a cached analysis is reused when one exists for that file: next to it in
analysis/ or <name>-analysis/, in the subcategory's analysis/ for refs, or in engine/analysis-out/; a render under
shoots/<shoot>/out/ is analysed into out/check/). Then, side by side with the difference and a plain verdict:
  pacing         duration, shots, shot median/mean, cuts per 10s, cuts in the first 3s
  cut placement  every cut mapped to the transcript: on a word start, mid-word, or in a pause (and which words)
  framing        punch-in share, each shot's framing scale (face height against the reel's widest shot) and how
                 often a cut changes scale (in / out / same)
  captions       words per caption, duration, band and height, line height (font size proxy), case, colours of
                 coloured words, and the 3 closest fonts (test words rendered with PIL against crops of the captions)
  audio          verdict, music share, loudness
  graphics       on-screen graphics share, full-screen share (analyzer.graphics)
Writes a markdown report (default shoots/<shoot>/compare-<name>.md) plus <report>.json with every raw list.
"""
import argparse
import colorsys
import json
import os
import re
import urllib.request

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from analyzer import captions as capmod
from analyzer import graphics as gfx
from analyzer import media
from analyzer.analyze import ROOT, analyze_one

FONT_CACHE = '/private/tmp/claude-501/-Users-riz-Claude-Code/8dc74afd-f0fc-421e-99c7-b753435fca74/scratchpad/fonts'
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
# (label, local file name, url or local path, weight for variable fonts or None)
FONTS = [
    ('Montserrat 700', 'Montserrat[wght].ttf', GF + 'montserrat/Montserrat%5Bwght%5D.ttf', 700),
    ('Montserrat 800', 'Montserrat[wght].ttf', GF + 'montserrat/Montserrat%5Bwght%5D.ttf', 800),
    ('Montserrat 900', 'Montserrat[wght].ttf', GF + 'montserrat/Montserrat%5Bwght%5D.ttf', 900),
    ('Poppins 600', 'Poppins-SemiBold.ttf', GF + 'poppins/Poppins-SemiBold.ttf', None),
    ('Poppins 700', 'Poppins-Bold.ttf', GF + 'poppins/Poppins-Bold.ttf', None),
    ('Inter 700', 'Inter[opsz,wght].ttf', GF + 'inter/Inter%5Bopsz,wght%5D.ttf', 700),
    ('Inter Tight 800', 'InterTight[wght].ttf', GF + 'intertight/InterTight%5Bwght%5D.ttf', 800),
    ('Roboto 700', 'Roboto[wdth,wght].ttf', GF + 'roboto/Roboto%5Bwdth,wght%5D.ttf', 700),
    ('Open Sans 700', 'OpenSans[wdth,wght].ttf', GF + 'opensans/OpenSans%5Bwdth,wght%5D.ttf', 700),
    ('Nunito 800', 'Nunito[wght].ttf', GF + 'nunito/Nunito%5Bwght%5D.ttf', 800),
    ('DM Sans 700', 'DMSans[opsz,wght].ttf', GF + 'dmsans/DMSans%5Bopsz,wght%5D.ttf', 700),
    ('Lato 900', 'Lato-Black.ttf', GF + 'lato/Lato-Black.ttf', None),
    ('Arial Bold', 'Arial Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', None),
]
TOL = 0.08          # a cut within 80ms of a word's start is "on the word" (Whisper's timings are about that good)
LEVEL_STEP = 1.07   # a framing change under 7% is the same framing
OUT_W, OUT_H = 1080, 1920


# ---------------------------------------------------------------- analysis

def _stem(p):
    return os.path.splitext(os.path.basename(p))[0]


def _matches(js, video):
    try:
        d = json.load(open(js))
    except (OSError, ValueError):
        return False
    f = d.get('file', '')
    f = f if os.path.isabs(f) else os.path.join(ROOT, f)
    return os.path.realpath(f) == os.path.realpath(video) and os.path.getmtime(js) >= os.path.getmtime(video)


def analysis_for(video):
    """The cached analysis json for this video, or a fresh one."""
    video = os.path.abspath(video)
    d, s = os.path.dirname(video), _stem(video)
    cands = [os.path.join(d, 'analysis', s + '.json'), os.path.join(os.path.dirname(d), 'measured', 'analysis', s + '.json'), os.path.join(os.path.dirname(d), 'analysis', s + '.json'),
             os.path.join(d, s + '-analysis', s + '.json'), os.path.join(d, 'check', s + '.json'),
             os.path.join(ROOT, 'engine', 'analysis-out', s, s + '.json')]
    for c in cands:
        if os.path.exists(c) and _matches(c, video):
            return c
    out = os.path.join(d, 'check') if os.path.basename(d) == 'out' else os.path.join(ROOT, 'engine', 'analysis-out', s)
    return analyze_one(video, out)


# ---------------------------------------------------------------- cuts and words

def place_cut(t, words):
    """Where a cut falls in the speech: on a word start, mid-word, or in a pause between words."""
    prev = [w for w in words if w['end'] <= t + TOL]
    nxt = [w for w in words if w['start'] >= t - TOL]
    pw = max(prev, key=lambda w: w['end']) if prev else None
    nw = min(nxt, key=lambda w: w['start']) if nxt else None
    inside = [w for w in words if w['start'] + TOL < t < w['end'] - TOL]
    if nw and abs(nw['start'] - t) <= TOL:
        kind = 'word start'
    elif inside:
        kind, nw = 'mid-word', inside[0]
    elif pw is None or nw is None:
        kind = 'outside speech'
    else:
        kind = 'pause'
    return {'t': round(t, 3), 'kind': kind,
            'prev_word': pw['text'] if pw else None, 'prev_end': round(pw['end'], 2) if pw else None,
            'next_word': nw['text'] if nw else None, 'next_start': round(nw['start'], 2) if nw else None,
            'to_next_word_s': round(nw['start'] - t, 2) if nw else None,
            'after_punctuation': bool(pw and re.search(r'[.,!?;:]$', pw['text']))}


def cut_shares(placed):
    n = max(1, len(placed))
    out = {k: round(sum(p['kind'] == k for p in placed) / n, 2) for k in ('word start', 'mid-word', 'pause', 'outside speech')}
    out['after_punctuation'] = round(sum(p['after_punctuation'] for p in placed) / n, 2)
    return out


# ---------------------------------------------------------------- framing

def _faces(rgb):
    from editor.moments import _faces as f
    return f(rgb)


def framing(video, info, shots, cache):
    """Per shot: the biggest face's height (median of up to 3 samples), then its scale against the widest shot."""
    if os.path.exists(cache) and os.path.getmtime(cache) >= os.path.getmtime(video):
        rows = json.load(open(cache))
    else:
        W = 540
        H = int(round(W * info['height'] / info['width'] / 2) * 2)
        rows = []
        for s in shots:
            ts = [s['start'] + s['length'] * k for k in ((0.25, 0.5, 0.75) if s['length'] > 0.5 else (0.5,))]
            hs, cx, cy = [], [], []
            for t in ts:
                rgb = media.frame_at(video, t, W, H)
                fs = sorted(_faces(rgb), key=lambda f: -f['h']) if rgb is not None else []
                if fs:
                    hs.append(fs[0]['h']); cx.append(fs[0]['cx']); cy.append(fs[0]['cy'])
            rows.append({'start': round(s['start'], 3), 'end': round(s['end'], 3),
                         'face_h': round(float(np.median(hs)), 4) if hs else None,
                         'face_cx': round(float(np.median(cx)), 3) if cx else None,
                         'face_cy': round(float(np.median(cy)), 3) if cy else None})
        json.dump(rows, open(cache, 'w'), indent=1)
    hs = [r['face_h'] for r in rows if r['face_h']]
    if not hs:
        return rows, {}
    med = float(np.median(hs))
    widest = min(h for h in hs if h >= 0.5 * med)        # a face far smaller than usual is a photo or a passer-by
    prev = None
    for r in rows:
        r['level'] = round(r['face_h'] / widest, 2) if r['face_h'] else None
        if prev is not None and r['level'] is not None:
            q = r['level'] / prev
            r['change'] = 'in' if q >= LEVEL_STEP else 'out' if q <= 1 / LEVEL_STEP else 'same'
        else:
            r['change'] = None
        if r['level'] is not None:
            prev = r['level']
    ch = [r['change'] for r in rows if r['change']]
    n = max(1, len(ch))
    levels = sorted(set(round(r['level'] / 0.05) * 0.05 for r in rows if r['level']))
    return rows, {'in': round(ch.count('in') / n, 2), 'out': round(ch.count('out') / n, 2),
                  'same': round(ch.count('same') / n, 2), 'distinct_levels_5pct': len(levels),
                  'level_max': max(r['level'] for r in rows if r['level']),
                  'no_face_shots': sum(1 for r in rows if not r['face_h'])}


# ---------------------------------------------------------------- captions: colours and font

def _caption_events(ocr, cap):
    """Caption words as on-screen events (same text in the caption band on consecutive samples), from the OCR cache."""
    y0 = cap.get('y_centre_median')
    if y0 is None:
        return []
    ev = []
    for f in ocr:
        bs = [b for b in f['boxes'] if capmod._caption_like(b) and abs(capmod._yc(b) - y0) <= 0.12]
        if not bs:
            continue
        b = max(bs, key=lambda b: b['box'][3])
        key = capmod._norm(b['text'])
        if ev and ev[-1]['key'] == key and f['t'] - ev[-1]['end'] <= 0.25:
            ev[-1]['end'] = f['t']
            ev[-1]['samples'].append((f['t'], b))
        else:
            ev.append({'key': key, 'text': b['text'], 'start': f['t'], 'end': f['t'], 'samples': [(f['t'], b)]})
    return ev


def _crop(rgb, box, pad=0.25):
    """The caption box with room around it: Vision's line boxes clip the first and last letters, so pad sideways more."""
    H, W = rgb.shape[:2]
    x, y, w, h = box
    p, px = h * pad, h * 0.6 * H / W
    return rgb[max(0, int((y - p) * H)):int((y + h + p) * H), max(0, int((x - px) * W)):int((x + w + px) * W)]


def _fill(crop):
    """The caption's fill: saturated (a coloured word) or near-white. Returns (hex, kind, mask) or None."""
    if crop.size == 0:
        return None
    f = crop.reshape(-1, 3).astype(float) / 255
    mx, mn = f.max(1), f.min(1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    coloured = (sat > 0.6) & (mx > 0.35)       # vivid only: skin and warm footage sit near 0.5
    white = (sat < 0.18) & (mx > 0.86)
    if coloured.mean() > 0.07 and coloured.sum() > white.sum() * 0.5:
        sel, kind = coloured, 'colour'
    elif white.mean() > 0.05:
        sel, kind = white, 'white'
    else:
        return None
    c = np.median(f[sel], 0)
    mask = (np.abs(f - c).sum(1) < 0.35).reshape(crop.shape[:2])
    return '#%02x%02x%02x' % tuple(int(v * 255) for v in c), kind, mask


def _tight(mask):
    """Crop a glyph mask to its ink: rows and columns carrying a real share of it (strays from the footage drop out)."""
    if mask.sum() < 20:
        return None
    r, c = mask.sum(1), mask.sum(0)
    rows = np.where(r > 0.04 * r.max())[0]
    cols = np.where(c > 0.04 * c.max())[0]
    if not len(rows) or not len(cols):
        return None
    return mask[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


def _font(label, fname, src, weight, size=200):
    path = src if src.startswith('/') else os.path.join(FONT_CACHE, fname)
    if not os.path.exists(path):
        os.makedirs(FONT_CACHE, exist_ok=True)
        urllib.request.urlretrieve(src, path)
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            axes = f.get_variation_axes()
            f.set_variation_by_axes([weight if a.get('name', b'') in (b'Weight', 'Weight') else a['default'] for a in axes])
        except OSError:
            pass
    return f


def _render(font, text):
    l, t, r, b = font.getbbox(text)
    img = Image.new('L', (r - l + 20, b - t + 20), 0)
    ImageDraw.Draw(img).text((10 - l, 10 - t), text, font=font, fill=255)
    return np.array(img) > 128


def _score(ref, rend):
    """Shape distance between two ink masks: both at 48px high and the reference's width, lightly blurred (so a pixel of
    misalignment doesn't count), 1 - correlation; plus a small penalty for a different width (tracking can differ)."""
    h = 48
    w = max(8, int(ref.shape[1] * h / ref.shape[0]))
    prep = lambda m: cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), (0, 0), 1.2)
    a, b = prep(ref), prep(rend)
    a, b = (a - a.mean()) / (a.std() + 1e-6), (b - b.mean()) / (b.std() + 1e-6)
    return 1 - float((a * b).mean()) + 0.5 * abs(np.log((rend.shape[1] / rend.shape[0]) / (ref.shape[1] / ref.shape[0])))


def caption_look(video, info, analysis, ocr, words):
    """Colours of the caption words and the closest fonts, from frames at full resolution."""
    ev = _caption_events(ocr, analysis['captions'])
    spoken = {capmod._norm(w['text']) for w in words}
    out = {'coloured_words': [], 'white_words': 0, 'font_top': [], 'font_crops': 0}
    picks, pick_ids = [], set()
    alpha = [i for i, e in enumerate(ev) if re.fullmatch(r'[A-Za-z]{3,}', e['text']) and e['key'] in spoken
             and (e['text'].islower() or e['text'].istitle() or e['text'].isupper())]
    for i in np.linspace(0, len(alpha) - 1, min(36, len(alpha))).astype(int) if alpha else []:
        pick_ids.add(alpha[i])
    for i, e in enumerate(ev):
        t, b = e['samples'][len(e['samples']) // 2]
        rgb = media.frame_at(video, t, OUT_W, OUT_H)
        if rgb is None:
            continue
        fill = _fill(_crop(rgb, b['box']))
        if not fill:
            continue
        hexc, kind, mask = fill
        if kind == 'colour':
            out['coloured_words'].append({'t': e['start'], 'text': e['text'], 'colour': hexc})
        else:
            out['white_words'] += 1
        if i in pick_ids:
            m = _tight(mask)
            if m is not None and m.shape[0] >= 12:
                picks.append((e['text'], m))
    out['caption_words_seen'] = len(ev)
    if not picks:
        return out
    scores, sizes = {}, {}
    for label, fname, src, weight in FONTS:
        try:
            font = _font(label, fname, src, weight)
        except Exception as ex:                           # a font that won't download is skipped, not fatal
            print(f'  font {label}: {ex}')
            continue
        sc, sz = [], []
        for text, m in picks:
            rend = _tight(_render(font, text))
            if rend is None:
                continue
            sc.append(_score(m, rend))
            sz.append(200 * m.shape[0] / rend.shape[0])   # font size (px, at 1080x1920) that gives this ink height
        scores[label], sizes[label] = float(np.mean(sc)), float(np.median(sz))
    rank = sorted(scores, key=scores.get)
    out['font_top'] = [{'font': k, 'distance': round(scores[k], 3), 'size_px_at_1080w': round(sizes[k])} for k in rank[:3]]
    out['font_all'] = {k: round(scores[k], 3) for k in rank}
    out['font_crops'] = len(picks)
    out['ink_height_px_median'] = round(float(np.median([m.shape[0] for _, m in picks])))
    return out


def _hue_name(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    names = [(15, 'red'), (40, 'orange'), (65, 'yellow'), (165, 'green'), (200, 'cyan'), (255, 'blue'), (290, 'purple'), (340, 'pink'), (361, 'red')]
    return next(n for lim, n in names if h * 360 < lim)


# ---------------------------------------------------------------- one reel

def measure(video, plan=None):
    js = analysis_for(video)
    d = json.load(open(js))
    base = os.path.splitext(js)[0]
    words = json.load(open(base + '-words.json')) if os.path.exists(base + '-words.json') else []
    ocr = json.load(open(base + '-ocr.json')) if os.path.exists(base + '-ocr.json') else []
    s, info = d['summary'], d['video']
    cuts = list(d['cuts'])
    m = {'video': os.path.relpath(video, ROOT), 'analysis': os.path.relpath(js, ROOT), 'summary': s, 'cuts': cuts}
    if plan:
        segs = [g for g in plan['segments'] if g.get('kind', 'main') == 'main']
        m['plan_cuts'] = [round(g['out_start'], 3) for g in segs[1:]]
        m['plan_zoom'] = [{'start': g['out_start'], 'end': g['out_end'], 'zoom': g.get('zoom', 1.0), 'note': g.get('note')} for g in segs]
    m['placed'] = [place_cut(t, words) for t in cuts]
    m['cut_shares'] = cut_shares(m['placed'])
    rows, summ = framing(video, info, d['shots'], base + '-framing.json')
    for r, sh in zip(rows, d['shots']):
        r['cut_type'] = sh['cut_in']['type']
        r['words'] = ' '.join(w['text'] for w in words if r['start'] - 0.05 <= w['start'] < r['end'])
    m['framing'], m['framing_summary'] = rows, summ
    m['look'] = caption_look(video, info, d, ocr, words)
    gj = base + '-graphics.json'
    if not (os.path.exists(gj) and os.path.getmtime(gj) >= os.path.getmtime(js)):
        json.dump(gfx.measure(js), open(gj, 'w'), indent=1)
    m['graphics'] = {k: v for k, v in json.load(open(gj)).items() if k != 'events'}
    m['audio'] = d['audio']
    m['captions'] = {k: v for k, v in d['captions'].items() if k != 'timeline'}
    m['similarity_first_last'] = d['structure']['ending'].get('first_last_frame_similarity')
    return m


# ---------------------------------------------------------------- report

def _f(v):
    if v is None:
        return '–'
    if isinstance(v, float):
        return f'{v:.2f}'.rstrip('0').rstrip('.')
    return str(v)


def _num_line(name, a, b, verdict_fn=None, unit=''):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        diff = a - b
        rel = diff / b if b else None
        if verdict_fn:
            v = verdict_fn(a, b)
        elif rel is None:
            v = 'match' if abs(diff) < 1e-9 else 'different'
        elif abs(rel) <= 0.1:
            v = 'match'
        else:
            v = f"{'higher' if diff > 0 else 'lower'} than the reference by {abs(rel):.0%}"
        return f'| {name} | {_f(a)}{unit} | {_f(b)}{unit} | {diff:+.2f} | {v} |'
    v = 'match' if a == b else 'different'
    return f'| {name} | {_f(a)} | {_f(b)} | | {v} |'


def report(R, F, render, ref):
    rs, fs = R['summary'], F['summary']
    L = [f'# Compare: {os.path.relpath(render, ROOT)} vs {os.path.relpath(ref, ROOT)}', '',
         f"Ours: `{R['analysis']}`. Reference: `{F['analysis']}`. Verdicts read the reference as the target.", '']
    head = ['| Measure | Ours | Reference | Diff | Verdict |', '|---|---|---|---|---|']

    pace = lambda a, b: ('match' if abs(a - b) <= 0.1 * abs(b) else ('cut more often' if a > b else 'cut less often'))
    longer = lambda a, b: ('match' if abs(a - b) <= 0.1 * abs(b) else ('shots held longer' if a > b else 'shots shorter'))
    L += ['## Pacing', ''] + head + [
        _num_line('duration (s)', rs['duration_s'], fs['duration_s']),
        _num_line('shot count', rs['shot_count'], fs['shot_count']),
        _num_line('shot median (s)', rs['shot_median_s'], fs['shot_median_s'], longer),
        _num_line('shot mean (s)', rs['shot_mean_s'], fs['shot_mean_s'], longer),
        _num_line('cuts per 10s', rs['cuts_per_10s'], fs['cuts_per_10s'], pace),
        _num_line('cuts in first 3s', rs['cuts_in_first_3s'], fs['cuts_in_first_3s']),
        _num_line('first cut at (s)', rs['first_cut_at_s'], fs['first_cut_at_s']),
        _num_line('first/last frame similarity (loop)', R['similarity_first_last'], F['similarity_first_last']), '']
    if 'plan_cuts' in R:
        L += [f"Plan cuts (ours, exact): {', '.join(_f(c) for c in R['plan_cuts'])}", '']

    rc, fc = R['cut_shares'], F['cut_shares']
    L += ['## Cut placement', '', 'Each cut mapped to the transcript (Whisper word timings, ±80ms).', ''] + head + [
        _num_line(f'share of cuts: {k}', rc[k], fc[k], lambda a, b: 'match' if abs(a - b) <= 0.1 else ('more' if a > b else 'fewer'))
        for k in ('word start', 'mid-word', 'pause', 'outside speech', 'after_punctuation')] + ['']
    for title, M in (('Reference', F), ('Ours', R)):
        L += [f'### {title} cut list', '', '| # | cut (s) | where | last word before | ends (s) | next word | starts (s) | to next word (s) | cut type | scale change |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for i, p in enumerate(M['placed']):
            fr = M['framing'][i + 1] if i + 1 < len(M['framing']) else {}
            L.append(f"| {i + 1} | {_f(p['t'])} | {p['kind']} | {p['prev_word'] or '–'} | {_f(p['prev_end'])} | {p['next_word'] or '–'} | "
                     f"{_f(p['next_start'])} | {_f(p['to_next_word_s'])} | {fr.get('cut_type', '–')} | {fr.get('change') or '–'} |")
        L.append('')

    rf, ff = R['framing_summary'], F['framing_summary']
    share = lambda a, b: 'match' if abs(a - b) <= 0.1 else ('more' if a > b else 'fewer')
    L += ['## Framing', '', 'Scale = the biggest face\'s height in the shot against the reel\'s widest shot (1.0 = widest). '
          f'"in"/"out" = a cut that changes scale by {LEVEL_STEP - 1:.0%} or more.', ''] + head + [
        _num_line('punch-in share (analyzer)', rs['punch_in_share'], fs['punch_in_share'], share),
        _num_line('cuts that punch in', rf.get('in'), ff.get('in'), share),
        _num_line('cuts that punch out', rf.get('out'), ff.get('out'), share),
        _num_line('cuts that keep the scale', rf.get('same'), ff.get('same'), share),
        _num_line('distinct scale levels (5% steps)', rf.get('distinct_levels_5pct'), ff.get('distinct_levels_5pct')),
        _num_line('tightest shot (x widest)', rf.get('level_max'), ff.get('level_max')),
        _num_line('shots without a face', rf.get('no_face_shots'), ff.get('no_face_shots')), '']
    for title, M in (('Reference', F), ('Ours', R)):
        L += [f"**{title} scale sequence:** " + ' → '.join(_f(r['level']) for r in M['framing']), '']
        L += [f'### {title} per-shot framing', '', '| # | start | end | face h | scale | change | face x,y | cut type | words |' +
              (' plan zoom |' if title == 'Ours' and 'plan_zoom' in M else ''), '|---|---|---|---|---|---|---|---|---|' +
              ('---|' if title == 'Ours' and 'plan_zoom' in M else '')]
        for i, r in enumerate(M['framing']):
            pz = ''
            if title == 'Ours' and 'plan_zoom' in M:
                z = [g['zoom'] for g in M['plan_zoom'] if g['start'] - 0.05 <= r['start'] < g['end'] - 0.05]
                pz = f" {_f(z[0]) if z else '–'} |"
            words = (r['words'][:70] + '…') if len(r['words']) > 70 else r['words']
            L.append(f"| {i + 1} | {_f(r['start'])} | {_f(r['end'])} | {_f(r['face_h'])} | {_f(r['level'])} | {r['change'] or '–'} | "
                     f"{_f(r['face_cx'])},{_f(r['face_cy'])} | {r['cut_type']} | {words} |{pz}")
        L.append('')

    rcap, fcap, rl, fl = R['captions'], F['captions'], R['look'], F['look']
    pct = lambda v: round(v * 100, 1) if isinstance(v, (int, float)) else v
    L += ['## Captions', ''] + head + [
        _num_line('words per caption (median)', rcap.get('words_per_caption_median'), fcap.get('words_per_caption_median')),
        _num_line('caption duration (median s)', rcap.get('caption_duration_median_s'), fcap.get('caption_duration_median_s')),
        _num_line('band', rcap.get('band'), fcap.get('band')),
        _num_line('vertical centre (% of height)', pct(rcap.get('y_centre_median')), pct(fcap.get('y_centre_median')),
                  lambda a, b: 'match' if abs(a - b) <= 2 else ('lower on screen' if a > b else 'higher on screen')),
        _num_line('line height (px at 1920)', rcap.get('line_height_px_at_1920'), fcap.get('line_height_px_at_1920'),
                  lambda a, b: 'match' if abs(a - b) <= 0.1 * b else ('bigger' if a > b else 'smaller')),
        _num_line('ink height of test words (px)', rl.get('ink_height_px_median'), fl.get('ink_height_px_median'),
                  lambda a, b: 'match' if abs(a - b) <= 0.1 * b else ('bigger' if a > b else 'smaller')),
        _num_line('case', rcap.get('case'), fcap.get('case')),
        _num_line('on screen share', rcap.get('caption_on_screen_share'), fcap.get('caption_on_screen_share')),
        _num_line('coloured words (share of caption events)', round(len(rl['coloured_words']) / max(1, rl.get('caption_words_seen', 0)), 2),
                  round(len(fl['coloured_words']) / max(1, fl.get('caption_words_seen', 0)), 2), share), '']
    for title, lk in (('Reference', fl), ('Ours', rl)):
        cw = ', '.join(f"{c['text']} {c['colour']} ({_hue_name(c['colour'])}, {_f(c['t'])}s)" for c in lk['coloured_words']) or 'none'
        L += [f'**{title} coloured words:** {cw}', '']
        if lk.get('font_top'):
            L += [f"**{title} closest fonts** (from {lk['font_crops']} caption words; lower distance = closer): " +
                  '; '.join(f"{x['font']} (distance {x['distance']}, ≈{x['size_px_at_1080w']}px font size at 1080 wide)" for x in lk['font_top']), '',
                  f"All: " + ', '.join(f'{k} {v}' for k, v in lk['font_all'].items()), '']

    ra, fa = R['audio'], F['audio']
    L += ['## Audio', ''] + head + [
        _num_line('verdict', ra['music'].get('verdict'), fa['music'].get('verdict')),
        _num_line('music share', ra['music'].get('music_share'), fa['music'].get('music_share'), share),
        _num_line('loudness (LUFS)', ra.get('loudness', {}).get('integrated_lufs'), fa.get('loudness', {}).get('integrated_lufs'),
                  lambda a, b: 'match' if abs(a - b) <= 1 else ('louder' if a > b else 'quieter')),
        _num_line('words per minute', ra['speech'].get('words_per_minute'), fa['speech'].get('words_per_minute')),
        _num_line('pauses over 0.4s', ra['speech'].get('pauses_over_0_4s'), fa['speech'].get('pauses_over_0_4s')),
        _num_line('sound hit on cut share', rs.get('sound_hit_on_cut_share'), fs.get('sound_hit_on_cut_share'), share), '']
    rg, fg = R['graphics'], F['graphics']
    L += ['## Graphics', ''] + head + [
        _num_line('graphics per minute', rg.get('graphics_per_min'), fg.get('graphics_per_min')),
        _num_line('graphic screen-time share', rg.get('graphic_screen_time_share'), fg.get('graphic_screen_time_share'), share),
        _num_line('graphic median duration (s)', rg.get('graphic_duration_median_s'), fg.get('graphic_duration_median_s')),
        _num_line('full-screen share of graphics', rg.get('full_screen_share'), fg.get('full_screen_share'), share), '']
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('render')
    ap.add_argument('reference')
    ap.add_argument('--plan')
    ap.add_argument('--out')
    a = ap.parse_args()
    render, ref = os.path.abspath(a.render), os.path.abspath(a.reference)
    plan = json.load(open(a.plan)) if a.plan else None
    print('measuring the render…')
    R = measure(render, plan)
    print('measuring the reference…')
    F = measure(ref)
    d = os.path.dirname(render)
    shoot = os.path.dirname(d) if os.path.basename(d) == 'out' else d
    out_dir = os.path.abspath(a.out) if a.out else shoot
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f'compare-{_stem(render)}.md')
    open(path, 'w').write(report(R, F, render, ref))
    json.dump({'ours': R, 'reference': F}, open(path[:-3] + '.json', 'w'), indent=1, default=str)
    rs, fs = R['summary'], F['summary']
    print(f"\nreport -> {os.path.relpath(path, ROOT)}")
    print(f"pacing: shot median {rs['shot_median_s']}s vs {fs['shot_median_s']}s, cuts/10s {rs['cuts_per_10s']} vs {fs['cuts_per_10s']}")
    print(f"cuts on word start / mid-word / pause: ours {R['cut_shares']['word start']}/{R['cut_shares']['mid-word']}/{R['cut_shares']['pause']}, "
          f"reference {F['cut_shares']['word start']}/{F['cut_shares']['mid-word']}/{F['cut_shares']['pause']}")
    print(f"scale changes in/out/same: ours {R['framing_summary'].get('in')}/{R['framing_summary'].get('out')}/{R['framing_summary'].get('same')}, "
          f"reference {F['framing_summary'].get('in')}/{F['framing_summary'].get('out')}/{F['framing_summary'].get('same')}")
    print(f"captions: {R['captions'].get('words_per_caption_median')} vs {F['captions'].get('words_per_caption_median')} words, "
          f"y {R['captions'].get('y_centre_median')} vs {F['captions'].get('y_centre_median')}, "
          f"line {R['captions'].get('line_height_px_at_1920')} vs {F['captions'].get('line_height_px_at_1920')}px")
    print('reference fonts:', ', '.join(x['font'] for x in F['look'].get('font_top', [])))


if __name__ == '__main__':
    main()
