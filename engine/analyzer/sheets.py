"""Pictures for Claude and for you: a frame per shot, the captions up close, and a rhythm strip of the whole reel."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import media

FONT_PATH = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def _font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default()


def shot_sheet(path, info, shots, out, cols=8, tile_w=180, max_tiles=64):
    tile_h = int(tile_w * info['height'] / info['width'])
    picks = shots if len(shots) <= max_tiles else [shots[int(i)] for i in np.linspace(0, len(shots) - 1, max_tiles)]
    rows = (len(picks) + cols - 1) // cols
    label_h = 34
    sheet = Image.new('RGB', (cols * tile_w, rows * (tile_h + label_h)), (18, 18, 18))
    d, f = ImageDraw.Draw(sheet), _font(13)
    for k, s in enumerate(picks):
        fr = media.frame_at(path, (s['start'] + s['end']) / 2, tile_w, tile_h)
        x, y = (k % cols) * tile_w, (k // cols) * (tile_h + label_h)
        if fr is not None:
            sheet.paste(Image.fromarray(fr), (x, y))
        cut = s['cut_in']['type'] if s['index'] else 'start'
        d.text((x + 4, y + tile_h + 2), f"#{s['index']} {s['start']:.1f}s  {s['length']:.1f}s", fill=(240, 240, 240), font=f)
        d.text((x + 4, y + tile_h + 17), f"{cut} · {s['motion']['kind']}", fill=(250, 210, 90), font=f)
    sheet.save(out, quality=88)
    return out


def caption_sheet(crops, out, width=720):
    if not crops:
        return None
    rows = []
    for t, c in crops:
        im = Image.fromarray(c)
        scale = min(1.0, width / im.width)
        rows.append((t, im.resize((int(im.width * scale), int(im.height * scale)))))
    h = sum(im.height + 22 for _, im in rows)
    sheet = Image.new('RGB', (width, h), (40, 40, 40))
    d, f, y = ImageDraw.Draw(sheet), _font(14), 0
    for t, im in rows:
        d.text((6, y + 3), f'{t:.1f}s', fill=(250, 210, 90), font=f)
        sheet.paste(im, (0, y + 22))
        y += im.height + 22
    sheet.save(out, quality=90)
    return out


def rhythm_strip(duration, cuts, words, beats, captions, out, px_per_s=60):
    """One horizontal timeline: cuts, beats, speech and caption changes, so pacing is visible at a glance."""
    W = max(400, int(duration * px_per_s) + 80)
    lanes = [('cuts', (250, 90, 90)), ('beats', (120, 170, 255)), ('speech', (120, 220, 140)), ('captions', (250, 210, 90))]
    lh = 26
    im = Image.new('RGB', (W, lh * len(lanes) + 24), (20, 20, 20))
    d, f = ImageDraw.Draw(im), _font(12)
    X = lambda t: 70 + int(t * px_per_s)
    for s in range(int(duration) + 1):
        d.line([(X(s), 0), (X(s), im.height)], fill=(45, 45, 45))
        d.text((X(s) + 2, im.height - 16), f'{s}s', fill=(130, 130, 130), font=f)
    for li, (name, col) in enumerate(lanes):
        y0 = li * lh + 4
        d.text((4, y0 + 4), name, fill=col, font=f)
        if name == 'cuts':
            for c in cuts:
                d.rectangle([X(c) - 1, y0, X(c) + 1, y0 + lh - 6], fill=col)
        elif name == 'beats':
            for b in beats:
                d.line([(X(b), y0 + 6), (X(b), y0 + lh - 10)], fill=col)
        elif name == 'speech':
            for w in words:
                d.rectangle([X(w['start']), y0 + 4, max(X(w['start']) + 1, X(w['end'])), y0 + lh - 8], fill=col)
        else:
            for k, e in enumerate(captions):
                d.rectangle([X(e['start']), y0 + 4, max(X(e['start']) + 2, X(e['end']) - 1), y0 + lh - 8],
                            fill=col if k % 2 == 0 else (190, 150, 50))
    im.save(out)
    return out
