"""On-screen text via Apple's Vision OCR: when captions appear, where, how big, how many words, what colours."""
import json
import os
import re
from collections import Counter

import cv2
import numpy as np
from ocrmac import ocrmac
from PIL import Image

from . import media

OCR_FPS = 5
MIN_CONF = 0.4
WORD = re.compile(r"[A-Za-z0-9']+")
LETTER = re.compile(r'[A-Za-z]')
MIN_CAPTION_H = 0.015    # line height as a share of frame height: ~29px at 1920
# a time stamp an edit puts on screen ('5:30', '04:10pm', '7:40 a.m.'): number-only, but on-screen text, not a clock
TIME_STAMP = re.compile(r'^\s*\d{1,2}\s?:\s?\d{2}\s*([ap]\.?\s?m\.?)?\s*$|^\s*\d{1,2}[.:]\d{2}\s*[ap]\.?\s?m\.?\s*$', re.I)
STAMP_MODE = 0.6         # time stamps on 60%+ of the captioned samples: the stamps are the reel's captions
STAMP_LINE = 0.05        # a label within this distance (share of frame height) of the stamp belongs to it
CHROME_TOP = 0.06        # text whose box starts in the top 6% is a phone status bar or app chrome (its clock too)
MIN_CAPTION_SHARE = 0.25  # below this, the text is labels and signs in the footage, not a captioned reel
MAX_GAP = 0.4            # a caption may drop out of OCR for one sample and still be one caption


def _norm(t):
    return ' '.join(w.lower() for w in WORD.findall(t))


def _q(c):
    q = (np.round(np.asarray(c, float) / 32) * 32).clip(0, 255).astype(int)
    return '#%02x%02x%02x' % tuple(q)


def _word_colours(rgb, box, text):
    """Fill colours of each word in a text line. Vision boxes whole lines, so the line is split in proportion to
    character counts. Inside a word box, glyph fill and stroke are flat colours while footage behind is varied,
    so the most frequent quantised colours are the text's own."""
    H, W = rgb.shape[:2]
    words = text.split()
    if not words:
        return []
    total = sum(len(w) for w in words) + len(words) - 1
    x, y, w, h = box
    out, pos = [], 0
    for word in words:
        a, b = x + w * pos / total, x + w * (pos + len(word)) / total
        pos += len(word) + 1
        crop = rgb[max(0, int(y * H)):int((y + h) * H), max(0, int(a * W)):int(b * W)]
        if crop.size < 30:
            continue
        q = (np.round(crop.reshape(-1, 3).astype(float) / 32) * 32).clip(0, 255).astype(int)
        keys, counts = np.unique(q, axis=0, return_counts=True)
        share = counts / counts.sum()
        top = [('#%02x%02x%02x' % tuple(keys[i]), float(share[i])) for i in np.argsort(-share)[:2] if share[i] > 0.12]
        out.append(top)
    return out


def _saturated(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return max(r, g, b) - min(r, g, b) > 90


def ocr(path, info, cache=None, fresh=False):
    """Every text line Vision reads, 5 times a second, with each word's fill colours. Saved to `cache` so the
    caption logic can be re-run without reading the video again. fresh: read the video again even if cached."""
    if not fresh and cache and os.path.exists(cache) and os.path.getmtime(cache) >= os.path.getmtime(path):
        return json.load(open(cache))           # reuse only if the video has not changed since
    W = 720
    H = int(round(W * info['height'] / info['width'] / 2) * 2)
    frames = []
    for n, rgb in enumerate(media.frames(path, W, H, fps=OCR_FPS)):
        boxes = []
        for text, conf, (x, yb, w, h) in ocrmac.text_from_image(Image.fromarray(rgb), recognition_level='accurate'):
            if conf >= MIN_CONF and WORD.search(text):
                box = (x, 1 - yb - h, w, h)                      # Vision's origin is bottom-left; make it top-left
                boxes.append({'text': text.strip(), 'conf': round(float(conf), 2), 'box': [round(v, 4) for v in box],
                              'colours': _word_colours(rgb, box, text.strip())})
        frames.append({'t': round(n / OCR_FPS, 3), 'boxes': boxes})
    if cache:
        with open(cache, 'w') as fh:
            json.dump(frames, fh)
    return frames


def _caption_like(b):
    """Captions are set large and contain words. Small text (screens, documents, logos, price tags) is footage,
    not a caption. Number-only text is too (counters, prices, scores), except a time stamp in time-stamp form,
    which edits use as the caption itself ('5:30', '04:10pm'); one at the very top is a status-bar clock."""
    if b['box'][3] < MIN_CAPTION_H:
        return False
    if LETTER.search(b['text']) and not TIME_STAMP.match(b['text']):
        return True
    return bool(TIME_STAMP.match(b['text'])) and b['box'][1] >= CHROME_TOP


def _yc(b):
    return b['box'][1] + b['box'][3] / 2


def _same_caption(a, b):
    """Consecutive readings belong to one caption when one is the other plus or minus words (word-by-word reveal,
    a word wiped) or they mostly share words (OCR misreads one word, a highlight moves)."""
    wa, wb = a.split(), b.split()
    if not wa or not wb:
        return False
    if wb[:len(wa)] == wa or wa[:len(wb)] == wb:
        return True
    sa, sb = set(wa), set(wb)
    return len(sa & sb) / min(len(sa), len(sb)) >= 0.6


def analyze(path, info, cache=None, fresh=False):
    """The OCR cache only holds what Vision read (all text lines, any size); every caption decision below is made
    fresh from it, so a change to the caption rules needs no re-OCR. fresh=True re-reads the video (OCR changes)."""
    frames = ocr(path, info, cache, fresh)
    total = len(frames) or 1

    # text that sits on screen for most of the video (title, question card, watermark) is not a caption
    seen = Counter(_norm(b['text']) for f in frames for b in f['boxes'])
    persistent = {t for t, c in seen.items() if t and c / total > 0.4}
    overlays = []
    for t in persistent:
        bs = [b for f in frames for b in f['boxes'] if _norm(b['text']) == t]
        y = float(np.median([b['box'][1] + b['box'][3] / 2 for b in bs]))
        hgt = float(np.median([b['box'][3] for b in bs]))
        top = float(np.median([b['box'][1] for b in bs]))
        kind = 'watermark/handle' if t.startswith(('@',)) or ('@' in bs[0]['text']) or hgt < 0.018 or top < CHROME_TOP \
            or not LETTER.search(bs[0]['text']) else 'title/card'
        overlays.append({'text': bs[0]['text'], 'kind': kind, 'on_screen_share': round(seen[t] / total, 2),
                         'y_centre': round(y, 3), 'line_height_px_at_1920': round(hgt * 1920)})
    # held text (a quote or title that stays up) is on-screen text the edit added, so it counts towards how much of
    # the reel carries text; watermarks, handles, chart labels and app chrome do not
    held = {_norm(o['text']) for o in overlays if o['kind'] == 'title/card'}
    is_held = lambda b: _norm(b['text']) in held and _caption_like(b)

    # captions: the changing, caption-sized text, merged into events
    def build(pick, stamps=None):
        """stamps: the reel's text is a time stamp per shot, centred at this height. Then a caption is the stamp plus any label on its line
        (footage text elsewhere, a product label or a sign, is left out) and it lasts as long as the stamp does."""
        events = []
        for f in frames:
            cap = sorted((b for b in f['boxes'] if pick(b)), key=lambda b: (round(b['box'][1], 2), b['box'][0]))
            stamp = None
            if stamps:
                # the stamp sits where the reel's stamps sit; a clock in the footage (a phone, a coffee machine) does not
                st = [b for b in cap if TIME_STAMP.match(b['text']) and abs(_yc(b) - stamps) <= STAMP_LINE * 2]
                if not st:
                    continue
                st = min(st, key=lambda b: abs(_yc(b) - stamps))
                stamp, yc = _norm(st['text']), _yc(st)
                cap = [b for b in cap if abs(_yc(b) - yc) <= STAMP_LINE]
            key = _norm(' '.join(b['text'] for b in cap))
            if not key:
                continue
            reading = {'key': key, 'text': ' / '.join(b['text'] for b in cap), 'lines': len(cap), 'words': len(key.split()),
                       'y_centre': float(np.median([b['box'][1] + b['box'][3] / 2 for b in cap])),
                       'x_centre': float(np.median([b['box'][0] + b['box'][2] / 2 for b in cap])),
                       'line_height': float(np.median([b['box'][3] for b in cap])),
                       'colours': [wc for b in cap for wc in b['colours']], 'raw': ' '.join(b['text'] for b in cap),
                       't': f['t'], 'boxes': cap, 'stamp': stamp}
            last = events[-1] if events else None
            same = last and ((stamps is not None and last['stamp'] == stamp) or _same_caption(last['key'], key))
            if same and f['t'] - last['end'] <= MAX_GAP + 1e-6:
                last['end'] = f['t'] + 1 / OCR_FPS
                if reading['words'] >= last['words']:          # keep the fullest reading of a building caption
                    last.update({k: v for k, v in reading.items() if k != 't'} | {'frame_t': f['t']})
                continue
            events.append(reading | {'start': f['t'], 'end': f['t'] + 1 / OCR_FPS, 'frame_t': f['t']})
        return events

    changing = lambda b: _norm(b['text']) not in persistent and _caption_like(b)
    stamp_frames = sum(1 for f in frames if any(changing(b) and TIME_STAMP.match(b['text']) for b in f['boxes']))
    cap_frames = sum(1 for f in frames if any(changing(b) for b in f['boxes']))
    stamps = None
    if cap_frames and stamp_frames >= STAMP_MODE * cap_frames:
        stamps = float(np.median([_yc(b) for f in frames for b in f['boxes'] if changing(b) and TIME_STAMP.match(b['text'])]))
    events = build(changing, stamps)
    other_text = sum(1 for f in frames if any(_norm(b['text']) not in persistent and not _caption_like(b) for b in f['boxes']))
    with_caps = sum(1 for f in frames if any(changing(b) for b in f['boxes']))
    with_text = sum(1 for f in frames if any(changing(b) or is_held(b) for b in f['boxes']))
    held_share = sum(1 for f in frames if any(is_held(b) for b in f['boxes'])) / total
    text_source = 'time stamps' if stamps is not None else 'captions'
    if with_caps / total < MIN_CAPTION_SHARE and with_text / total >= MIN_CAPTION_SHARE:
        # no running captions, but text held on screen (a quote over b-roll, a title over a skit): describe that text
        events, text_source = build(lambda b: changing(b) or is_held(b)), 'held text'
    result = {'samples_per_second': OCR_FPS, 'overlays': overlays,
              'caption_on_screen_share': round(with_text / total, 2),
              'running_caption_share': round(with_caps / total, 2), 'held_text_share': round(held_share, 2),
              'text_source': text_source,
              'other_text_share': round(other_text / total, 2), 'events': len(events)}
    crops = []
    result['has_captions'] = bool(events) and result['caption_on_screen_share'] >= MIN_CAPTION_SHARE
    if not result['has_captions']:
        result['stray_text_share'], result['caption_on_screen_share'] = result['caption_on_screen_share'], 0.0
    if result['has_captions']:
        letters = ''.join(ch for e in events for ch in e['raw'] if ch.isalpha())
        upper = sum(ch.isupper() for ch in letters) / max(1, len(letters))
        letters_share = len(letters) / max(1, sum(ch.isalnum() for e in events for ch in e['raw']))
        # base text colour = what most words share; highlight = a saturated colour only some words have
        per_word = [set(h for h, _ in wc) for e in events for wc in e['colours']]
        n_words = max(1, len(per_word))
        common = Counter(h for ws in per_word for h in ws)
        base = [h for h, c in common.most_common() if c / n_words >= 0.5]
        highlight = [h for h, c in common.most_common() if h not in base and _saturated(h) and c / n_words >= 0.04]
        y = float(np.median([e['y_centre'] for e in events]))
        result.update({
            'words_per_caption_median': float(np.median([e['words'] for e in events])),
            'caption_duration_median_s': round(float(np.median([e['end'] - e['start'] for e in events])), 2),
            'lines_per_caption_median': float(np.median([e['lines'] for e in events])),
            'y_centre_median': round(y, 3),
            'band': 'top' if y < 0.25 else 'upper' if y < 0.45 else 'middle' if y < 0.6 else 'lower' if y < 0.78 else 'bottom',
            'x_centre_median': round(float(np.median([e['x_centre'] for e in events])), 3),
            'line_height_px_at_1920': round(float(np.median([e['line_height'] for e in events])) * 1920),
            'case': 'numbers (time stamps)' if stamps is not None and letters_share < 0.3 else
                    'ALL CAPS' if upper > 0.85 else 'lowercase' if upper < 0.05 else 'mixed',
            'uppercase_share': round(upper, 2),
            'text_colours_base': base[:3],
            'highlight_colour': highlight[0] if highlight else None,
            'highlight_word_share': round(common[highlight[0]] / n_words, 2) if highlight else 0.0,
            'first_caption_at_s': events[0]['start'],
            'timeline': [{'start': e['start'], 'end': round(e['end'], 3), 'text': e['text']} for e in events],
        })
        # crops of up to 12 evenly spaced captions, for the visual sheet
        W = 720
        H = int(round(W * info['height'] / info['width'] / 2) * 2)
        for e in [events[int(i)] for i in np.linspace(0, len(events) - 1, min(12, len(events)))]:
            rgb = media.frame_at(path, e['frame_t'], W, H)
            if rgb is None:
                continue
            x0 = min(b['box'][0] for b in e['boxes']); y0 = min(b['box'][1] for b in e['boxes'])
            x1 = max(b['box'][0] + b['box'][2] for b in e['boxes']); y1 = max(b['box'][1] + b['box'][3] for b in e['boxes'])
            pad = 0.03
            crop = rgb[int(max(0, y0 - pad) * H):int(min(1, y1 + pad) * H), int(max(0, x0 - pad) * W):int(min(1, x1 + pad) * W)]
            if crop.size:
                crops.append((e['start'], crop))
    return result, crops
