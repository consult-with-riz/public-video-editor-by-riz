"""Turn a cut (Claude's editorial decisions) into a complete edit plan the renderer follows.

A cut says which source ranges to keep, who speaks when and what to fix in the transcript. The recipe for the
subcategory and platform decides the mechanics: output format, how captions are chunked and how long they stay,
punch-ins, loudness. The brand decides how things look. The plan is one JSON file: the storyboard shows it, the
renderer renders it, and a UI could write the same file.

Usage:  .venv/bin/python -m editor.plan <shoot dir> <cut.json>
Writes  <shoot dir>/plan-<platform>.json
"""
import json
import os
import re
import sys

import numpy as np

from analyzer import media, recipe
from analyzer.analyze import ROOT

PAD_IN, PAD_OUT = 0.0, 0.0      # cut points in a cut file are already chosen around the words
PUNCT_END = re.compile(r'[.?!,]$')


def load(path):
    with open(path) as fh:
        return json.load(fh)


def words_for(shoot, source):
    name = os.path.splitext(os.path.basename(source))[0]      # analysis files are named by the clip's basename
    return load(os.path.join(shoot, 'analysis', f'{name}-words.json'))


def apply_fixes(text, fixes):
    for a, b in fixes.items():
        text = text.replace(a, b)
    return text


def speaker_at(turns, t):
    for who, a, b in turns:
        if a - 0.15 <= t <= b + 0.15:
            return who
    return None


def _faces(rgb):
    """Face boxes from Apple Vision, as (centre x, centre y) shares of the frame with a top-left origin."""
    import io
    import Vision
    from Foundation import NSData
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, format='PNG')
    data = NSData.dataWithBytes_length_(buf.getvalue(), len(buf.getvalue()))
    req = Vision.VNDetectFaceRectanglesRequest.alloc().init()
    Vision.VNImageRequestHandler.alloc().initWithData_options_(data, None).performRequests_error_([req], None)
    out = []
    for r in req.results() or []:
        b = r.boundingBox()
        out.append((b.origin.x + b.size.width / 2, 1 - (b.origin.y + b.size.height / 2), b.size.width, b.size.height))
    return out


def _frame(path, t, w=540):
    import subprocess as sp
    import numpy as np
    raw = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-2',
                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    h = len(raw) // (w * 3)
    return np.frombuffer(raw, np.uint8)[:w * h * 3].reshape(h, w, 3).copy()


def match_alignment(path, t_out, t_in, mode, out_w, out_h):
    """Line two takes up across a match cut. 'person': put the subject where the outgoing shot left them, flipping the
    incoming take when that fits better (the room then reads mirrored, which a cut on a flash hides). 'room': for a cut
    on an empty frame, shift the incoming take so the background doesn't jump. Returns {mirror, offset: [dx, dy] in
    output pixels, overscale} and the measurements, for the plan and for QA."""
    import numpy as np
    a, b = _frame(path, t_out - 0.04), _frame(path, t_in + 0.04)
    if mode == 'person':
        fa, fb = _faces(a), _faces(b)
        if not fa or not fb:
            return {'mirror': False, 'offset': [0, 0], 'overscale': 1.0, 'note': 'no face on one side: not aligned'}
        xa, xb = max(fa, key=lambda f: f[3])[0], max(fb, key=lambda f: f[3])[0]
        as_is, flipped = abs(xa - xb), abs(xa - (1 - xb))
        mirror = flipped + 0.04 < as_is
        return {'mirror': mirror, 'offset': [0, 0], 'overscale': 1.0,
                'note': f'face x {xa:.3f} → {xb:.3f} (off {as_is:.3f}); flipped {1 - xb:.3f} (off {flipped:.3f})'}
    g = lambda x: x.mean(2) - x.mean()
    F, G = np.fft.fft2(g(a)), np.fft.fft2(g(b))
    r = np.fft.ifft2(F * np.conj(G) / (np.abs(F * np.conj(G)) + 1e-9)).real
    dy, dx = np.unravel_index(r.argmax(), r.shape)
    h, w = r.shape
    dy, dx = (dy - h if dy > h // 2 else dy), (dx - w if dx > w // 2 else dx)
    k = out_w / w
    dx, dy = round(dx * k), round(dy * k)
    over = 1 + 2 * max(abs(dx) / out_w, abs(dy) / out_h)
    return {'mirror': False, 'offset': [dx, dy], 'overscale': round(over, 4), 'note': f'room shift {dx},{dy}px'}


def audio_envelope(path):
    """Loudness of the source in 10 ms frames (dB), for placing cuts where the voice really stops."""
    import subprocess as sp
    import numpy as np
    raw = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                 capture_output=True).stdout
    y = np.frombuffer(raw, np.float32)
    n = len(y) // 160
    if n == 0:
        return np.zeros(1)
    return 20 * np.log10(np.sqrt((y[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-6)


def face_centre_y(path, info, samples=24):
    """Median height of detected faces, as a share of frame height: where the people are, for vertical crops."""
    w, h = 360, int(round(360 * info['height'] / info['width']))
    ys = []
    for i in range(samples):
        f = media.frame_at(path, info['duration'] * (i + 0.5) / samples, w, h)
        if f is not None:
            ys += [y for _, y, _, _ in _faces(f)]
    return float(np.median(ys)) if ys else 0.4


def emoji_spot(path, info, t, crop, out_w, out_h):
    """Where an emoji can sit at time t without covering a face: the candidate spot (output px) farthest from
    every face in that frame. Spots sit beside the heads, clear of the title band and the captions."""
    w, h = 360, int(round(360 * info['height'] / info['width']))
    f = media.frame_at(path, t, w, h)
    faces = _faces(f) if f is not None else []
    cands = [(0.18, 0.33), (0.82, 0.33), (0.16, 0.48), (0.84, 0.48), (0.5, 0.26)]
    def score(c):
        sx = (crop['x'] + c[0] * crop['w']) / info['width']
        sy = (crop['y'] + c[1] * crop['h']) / info['height']
        if not faces:
            return 1.0
        return min(((sx - fx) / max(fw, 0.08)) ** 2 + ((sy - fy) / max(fh, 0.05)) ** 2 for fx, fy, fw, fh in faces)
    best = max(cands, key=score)
    return {'x': round(best[0] * out_w), 'y': round(best[1] * out_h)}


def crop_for(info, out_w, out_h, face_y):
    """Largest crop of the source with the output's aspect ratio, placed so faces sit about a third from the top."""
    sw, sh = info['width'], info['height']
    if sw / sh > out_w / out_h:
        ch, cw = sh, round(sh * out_w / out_h)
        return {'x': (sw - cw) // 2, 'y': 0, 'w': cw, 'h': ch}
    cw, ch = sw, round(sw * out_h / out_w)
    y = int(round(face_y * sh - 0.36 * ch))
    return {'x': 0, 'y': max(0, min(sh - ch, y)), 'w': cw, 'h': ch}


WEAK = {'a', 'an', 'the', 'and', 'or', 'but', 'to', 'of', 'for', 'in', 'on', 'at', 'with', 'my', 'your', 'our', 'their',
        'is', 'are', 'was', 'that', 'which', 'if', 'so', 'as', 'we', 'i', "i'm", 'you', 'they', 'it', 'be', 'have', 'from'}


def chunk_captions(words, max_words, min_dur, max_gap=0.6):
    """Group timed words into captions the way an editor would: a new caption on each speaker change, sentence end,
    pause or comma, never more than max_words, and never ending on a weak word ('and', 'the') that belongs to the
    next phrase. Captions that would flash by too fast merge into the next one from the same speaker."""
    def to_sentence_end(i):          # words left until this sentence ends (same speaker, no pause)
        n = 0
        for j in range(i, len(words)):
            if words[j]['speaker'] != words[i]['speaker'] or (j > i and words[j]['start'] - words[j - 1]['end'] > max_gap):
                return 99
            n += 1
            if re.search(r'[.?!]$', words[j]['text']):
                return n
        return 99

    chunks, cur = [], []
    for i, w in enumerate(words):
        if cur:
            last = cur[-1]['text']
            brk = (w['speaker'] != cur[-1]['speaker'] or w['start'] - cur[-1]['end'] > max_gap or w.get('cut')
                   or re.search(r'[.?!]$', last) or (last.endswith(',') and len(cur) >= 2))
            if not brk and len(cur) >= max_words and to_sentence_end(i) > 2:
                carry = []
                while len(cur) > 1 and cur[-1]['text'].lower().strip(',') in WEAK:
                    carry.insert(0, cur.pop())
                chunks.append(cur)
                cur = carry
            elif brk:
                chunks.append(cur)
                cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    merged = []
    for c in chunks:
        if merged and not c[0].get('cut') and merged[-1][-1]['end'] - merged[-1][0]['start'] < min_dur and merged[-1][-1]['speaker'] == c[0]['speaker'] \
                and not re.search(r'[.?!]$', merged[-1][-1]['text']) \
                and len(merged[-1]) + len(c) <= max_words + 2 and c[0]['start'] - merged[-1][-1]['end'] <= max_gap:
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
    out = []
    for i, c in enumerate(merged):
        start = c[0]['start']
        nxt = merged[i + 1][0]['start'] if i + 1 < len(merged) else None
        end = c[-1]['end'] + 0.25
        if nxt is not None:
            end = min(max(end, start + min_dur), nxt)
        out.append({'start': round(start, 3), 'end': round(end, 3), 'speaker': c[0]['speaker'],
                    'text': ' '.join(w['text'] for w in c)})
    for i, c in enumerate(out):     # a dash marks each new speaker, like the references
        c['new_turn'] = i == 0 or c['speaker'] != out[i - 1]['speaker']
    return out


def build(shoot, cut_path):
    cut = load(cut_path)
    spk = load(os.path.join(shoot, 'speakers.json'))
    brand = load(os.path.join(ROOT, 'rules', 'brand', cut.get('brand', 'default') + '.json'))
    sub = os.path.join(ROOT, 'references', 'library', cut.get('recipe_from') or cut['subcategory'])   # a new subcategory without refs borrows a recipe
    rec = recipe.build(sub, cut['platform'], only=cut.get('style_refs'))
    t = rec['targets']
    src = os.path.join(shoot, spk['source'])
    info = media.probe(src)
    fmt = rec['format']['default']
    ASPECTS = {'16:9': (1920, 1080), '4:5': (1080, 1350), '1:1': (1080, 1080), '9:16': (1080, 1920)}
    if cut.get('aspect') in ASPECTS:          # one platform, another of its formats (LinkedIn 4:5 vs 16:9)
        fmt = {'width': ASPECTS[cut['aspect']][0], 'height': ASPECTS[cut['aspect']][1], 'aspect': cut['aspect']}
    out_w, out_h = fmt['width'], fmt['height']

    # tighten: inside each kept range, cut out pauses longer than the threshold (a jump cut per pause), so the
    # pacing reaches the recipe's cut rate instead of keeping every breath
    src_words = words_for(shoot, spk['source'])

    env = audio_envelope(src)                  # 10 ms loudness frames of the source, to find where words really end

    def quiet(t0, t1, last=False):
        """The quietest 10 ms point in [t0, t1] (the first/last frame within 3 dB of it)."""
        i0, i1 = max(0, int(t0 * 100)), min(len(env), int(t1 * 100) + 1)
        if i1 <= i0:
            return None
        seg = env[i0:i1]
        lo = seg.min()
        idx = [k for k, v in enumerate(seg) if v <= lo + 3]
        return (i0 + (idx[-1] if last else idx[0])) / 100

    def snap(a, b):
        """A cut never clips a word, and lands where the voice actually goes quiet. A cut point inside a word moves
        out to include the whole word; then each edge moves to the nearest quiet moment (the transcriber's word
        timings are ±0.1s and its word ends run early or late), never into the next or previous word."""
        for w in src_words:
            e = min(w['end'], w['start'] + 0.6)       # the transcriber stretches words over a following pause
            if w['start'] + 0.03 < a < e:             # cut inside a word: keep the word if a real part of it is in the range
                a = w['start'] if e - a > 0.08 else e
            if w['start'] < b < e - 0.03:
                b = e if b - w['start'] > 0.08 else w['start']
        prev_end = max([w['end'] for w in src_words if w['end'] <= a + 0.01] or [a - 0.3])
        next_start = min([w['start'] for w in src_words if w['start'] >= b - 0.01] or [b + 0.4])
        qa = quiet(max(prev_end, a - 0.2), a + 0.02, last=True)
        qb = quiet(b - 0.02, min(next_start, b + 0.35))
        a = qa if qa is not None else a - 0.04
        b = (qb + 0.03) if qb is not None else b + 0.06
        a = max(a, prev_end + 0.01) if prev_end < a + 0.3 else a          # never reach into the neighbouring word
        b = min(b, next_start - 0.01)
        return round(max(0.0, a), 3), round(b, 3)     # never before the clip's first frame

    keep = []
    prev_b_req = None
    entries = cut['keep']
    for ei, entry in enumerate(entries):
        if isinstance(entry, dict):           # a freeze-frame: hold one frame of the source for a moment
            keep.append(entry)
            prev_b_req = None
            continue
        a, b, note, *rest = entry             # optional: the section's transition ('cut' for none), then a speed (0.5 = slow-mo)
        tr_req = rest[0] if rest else None
        speed = rest[1] if len(rest) > 1 else 1.0
        zreq = rest[2] if len(rest) > 2 else None    # optional per-range framing (1.0 wide … 1.3 tight), e.g. measured from a reference
        contiguous = prev_b_req is not None and abs(a - prev_b_req) < 1e-6 and keep and not isinstance(keep[-1], dict)
        nxt_e = entries[ei + 1] if ei + 1 < len(entries) else None
        into_next = isinstance(nxt_e, (list, tuple)) and abs(nxt_e[0] - b) < 1e-6      # the next range continues this one
        landing_range = not any(isinstance(e, (list, tuple)) for e in entries[ei + 1:])  # its tail silence is the landing
        prev_b_req = b
        bg = any(v0 <= a < v1 and gain < 0.5 for v0, v1, gain in cut.get('volumes', []))
        if not bg and not cut.get('exact_cuts'):   # word safety on every line; a background-level shot (ambience under a
            a, b = snap(a, b)                 # montage's music) keeps its beat-timed edges (test-6, 5 Nov)
        # "exact_cuts": the director measured each edge on a breath in the audio; the transcript's word edges smear
        # across pauses (5 timings fixed by hand on test-5..7), so they would drag the cut back into sound. Preflight
        # still checks every exact edge against the audio itself, so word safety is measured, not assumed.
        if contiguous:                        # a framing change on continuous speech: one shared cut point, no audio lost
            a = keep[-1][1]                   # (5 Nov: snapped separately, the step skipped 20 ms of "stuff")
        thr = cut.get('tighten_pauses_s')
        if cut.get('no_tighten_from') is not None and a >= cut['no_tighten_from'] - 1e-6:
            thr = 0                           # a sign-off and its hold play through untouched (test-7 critic)
        if not thr:
            keep.append((a, b, note, tr_req, speed, zreq))
            continue
        # tighten: cut out pauses longer than thr, found in the audio itself (the transcriber smears a word's timing
        # across the pause next to it, so word gaps can't say where the silence is: 2 Nov, "and I won", "but lo",
        # "flipping" were cut that way). A pause is a run of 10 ms frames quieter than the range's voice by 28 dB.
        i0, i1 = int(a * 100), int(b * 100)
        seg = env[i0:i1]
        if len(seg) < 10:
            keep.append((a, b, note, tr_req, speed, zreq))
            continue
        floor = max(-55.0, float(np.percentile(seg, 90)) - 35, float(np.percentile(seg, 10)) + 6)   # a noisy room's tone sits above -55: quiet is relative to it (5 Nov, room at -43)   # soft word onsets sit 25-30 dB under the voice: keep them
        runs, k = [], 0
        while k < len(seg):
            if seg[k] < floor:
                k2 = k
                while k2 < len(seg) and seg[k2] < floor:
                    k2 += 1
                if (k2 - k) / 100 > thr and k > 0 and k2 < len(seg):
                    runs.append(((i0 + k) / 100, (i0 + k2) / 100))
                k = k2
            else:
                k += 1
        # silence at the very start or end of a range (before the first word, after the last) is a pause too
        k = 0
        while k < len(seg) and seg[k] < floor:
            k += 1
        first = min([w['start'] for w in src_words if a <= w['start'] < b] or [b])
        if k / 100 > 0.15 and not contiguous:  # both must agree it's silence: quiet audio, and before the first word
            a = round(max(0.0, min(i0 / 100 + k / 100, first) - 0.06), 3)
        k = len(seg)
        while k > 0 and seg[k - 1] < floor:
            k -= 1
        last = max([min(w['end'], w['start'] + 0.6) for w in src_words if a < w['end'] <= b + 0.6] or [a])
        if (len(seg) - k) / 100 > 0.2 and not into_next and not landing_range:   # and after the last word
            b = round(max(i0 / 100 + k / 100, min(last, b)) + 0.12, 3)
        runs = [r for r in runs if a < r[0] and r[1] < b]
        start = a
        for q0, q1 in runs:                   # keep a breath either side of the cut
            keep.append((start, round(q0 + 0.06, 3), note, tr_req, speed, zreq))
            start = round(q1 - 0.05, 3)
            note = note if note.startswith('…') else '… ' + note
            tr_req = None
        keep.append((start, b, note, tr_req, speed, zreq))

    # the landing: a reel never stops on its last syllable. After the last word, hold at least `landing_s` (default
    # 1.5s) so the line lands, the face reacts and the music comes up and resolves. Extend into the source's own
    # silence when there is any (a real reaction beats a freeze); if the next word starts first, hold that frame.
    # taste log 22: a story eases out; a line that lands ('ending': 'hard') cuts to black on the beat after it
    hard = cut.get('ending') == 'hard'
    landing = cut.get('landing_s', 0.35 if hard else 1.5)
    tail = [i for i, e in enumerate(keep) if not isinstance(e, dict)]
    if landing and tail and isinstance(keep[-1], tuple):
        a, b, note, tr_req, speed, zreq = keep[-1]
        said = [w for w in src_words if a <= (w['start'] + w['end']) / 2 <= b]
        last_end = said[-1]['end'] if said else b
        nxt = min([w['start'] for w in src_words if w['start'] >= b - 0.01] + [info.get('duration', b + 99)])
        want = last_end + landing
        if b < want:
            b2 = min(want, nxt - 0.08)
            keep[-1] = (a, round(max(b, b2), 3), note, tr_req, speed, zreq)
            if b2 < want:                         # out of silence: hold the last frame for the rest
                keep.append({'at': round(max(b, b2) - 0.04, 3), 'dur': round(want - max(b, b2), 3), 'note': 'Landing hold', 'transition': None})

    # timeline. Three kinds of segment: 'teaser' (the cold open: flashes of the best moments), 'main' (the edit)
    # and 'freeze' (one held frame). Each section of the cut opens with a transition; inside a section the framing
    # alternates (punch-in) and slowly pushes in, so the shot never sits still.
    energy = cut.get('energy') or {}
    trans_cycle = energy.get('transitions', [])
    segs, pos = [], 0.0
    for i, tz in enumerate(cut.get('teaser', [])):
        a, b = tz['src']
        segs.append({'kind': 'teaser', 'src_in': a, 'src_out': b, 'out_start': round(pos, 3), 'out_end': round(pos + b - a, 3),
                     'zoom': energy.get('teaser_zoom', 1.15) if i % 2 else 1.0, 'push': 0.06, 'note': 'Cold open: ' + tz['text'],
                     'transition': 'flash' if i == 0 else trans_cycle[i % len(trans_cycle)] if trans_cycle else None,
                     'text': None if tz.get('graphic') else tz['text'], 'graphic': tz.get('graphic')})
        pos += b - a
    teaser_end = round(pos, 3)
    prev_note, section, k = None, 0, 0
    for entry in keep:
        if isinstance(entry, dict):
            d = entry['dur']
            segs.append({'kind': 'freeze', 'src_in': entry['at'], 'src_out': entry['at'], 'out_start': round(pos, 3),
                         'out_end': round(pos + d, 3), 'zoom': entry.get('zoom', energy.get('punch') or 1.0), 'push': entry.get('push', 0.03),   # a held frame still drifts in slightly 'note': entry.get('note', 'Freeze-frame'),
                         'transition': entry.get('transition', 'flash'), 'text': entry.get('text')})
            pos += d
            continue
        a, b, note, tr_req, speed, zreq = entry
        new_section = note.lstrip('… ') != (prev_note or '').lstrip('… ')
        if new_section:
            section += 1
        prev_note = note
        tr = None
        if new_section and trans_cycle and section > 1:
            tr = trans_cycle[(section - 2) % len(trans_cycle)]
        elif new_section and section == 1 and segs:
            tr = 'flash'                          # out of the cold open, into the edit
        if new_section and tr_req:                # the editor chose this section's transition
            tr = None if tr_req == 'cut' else tr_req
        if tr and segs:                           # the outgoing shot plays its half of the transition too
            segs[-1]['transition_out'] = tr
        zoom = (energy.get('punch', 1.0) if k % 2 else 1.0) if energy.get('punch') else 1.0
        push = energy.get('push', 0.0)
        if isinstance(zreq, (list, tuple)):       # [framing, push]: a slow push across this range only
            zreq, push = zreq
        if zreq:
            zoom = zreq
        d = (b - a) / speed
        segs.append({'kind': 'main', 'src_in': a, 'src_out': b, 'out_start': round(pos, 3), 'out_end': round(pos + d, 3),
                     'zoom': zoom, 'push': push, 'note': note, 'transition': tr, 'speed': speed})
        pos += d
        k += 1
    # per-range source volume: "volumes": [[from, to, gain], ...] in source time. For montages, where a venue's own
    # music would fight the track but a stage line must play in full (test-6, 5 Nov)
    for sg in segs:
        for v0, v1, gain in cut.get('volumes', []):
            if sg['kind'] == 'main' and v0 <= sg['src_in'] < v1:
                sg['volume'] = gain
    # a hard ending cuts to black and holds it while the ending hit rings out (Riz's sampler pick, 5 Nov)
    duration = round(pos + (cut.get('black_tail_s', 0.8) if hard else 0), 3)

    # match cuts between takes: line the incoming section up with the outgoing one (cut['align']: {section: mode})
    alignments = []
    for name, mode in (cut.get('align') or {}).items():
        i = next((k for k, sg in enumerate(segs) if sg['kind'] == 'main' and sg['note'].lstrip('… ') == name), None)
        if i is None or i == 0:
            continue
        al = match_alignment(src, segs[i - 1]['src_out'], segs[i]['src_in'], mode, out_w, out_h)
        for sg in segs[i:]:                      # the section and anything held after it (the landing freeze)
            if sg['kind'] == 'main' and sg['note'].lstrip('… ') != name:
                break
            sg.update({'mirror': al['mirror'], 'offset': al['offset'], 'overscale': al['overscale']})
        alignments.append({'section': name, 'mode': mode, 'at': segs[i]['out_start'], **al})
    main_segs = [sg for sg in segs if sg['kind'] == 'main']

    # words inside kept ranges, moved onto the output timeline
    # word_fixes: {"<source start>": "text"} fix one token where a phrase fix can't (a split name, a missing full
    # stop, a word the transcriber invented: "" drops it)
    wfix = {round(float(k), 2): v for k, v in (spk.get('word_fixes') or {}).items()}
    timed, last_seg = [], None
    for w in src_words:
        mid = (w['start'] + w['end']) / 2
        txt = wfix.get(round(w['start'], 2), apply_fixes(w['text'].strip(), spk['fixes']))
        if not txt.strip():
            continue
        # a word whose timing is smeared into a removed pause has its midpoint in the gap: fall back to the
        # segment it overlaps most, so a word the audio keeps never vanishes from the captions
        # every range that plays this word gets it (a cold open repeats a later line: both are captioned, test-7)
        homes = [s for s in main_segs if s['src_in'] <= mid <= s['src_out']]
        if not homes:
            ov = [(min(w['end'], s['src_out']) - max(w['start'], s['src_in']), s) for s in main_segs]
            ov = [o for o in ov if o[0] >= 0.05]
            homes = [max(ov, key=lambda o: o[0])[1]] if ov else []
        for s in homes:
            if s.get('volume', 1.0) < 0.5:
                continue                      # a shot at background level (a montage's room sound): ambience, not speech
            off = s['out_start'] - s['src_in']
            timed.append({'text': txt, 'seg': id(s), 'start': max(s['out_start'], w['start'] + off),
                          'end': min(s['out_end'], w['end'] + off), 'speaker': speaker_at(spk['turns'], mid) or 'G'})
    timed.sort(key=lambda w: w['start'])      # output order (a cold open plays a late source line first)
    for i, w in enumerate(timed):
        w['cut'] = i > 0 and w['seg'] != timed[i - 1]['seg']
    cw = t['caption_words_median']
    cd = t['caption_duration_median_s']
    max_words = cut.get('caption_words') or int(round(cw['max'] if cut['platform'] == 'linkedin' else cw['target']))
    captions = chunk_captions(timed, max(1, max_words), cut.get('caption_min_s') or cd.get('min') or 0.8)   # word-by-word captions want a short minimum
    for sg in segs:                           # cold-open flashes and freeze-frames carry their own big line of text
        if sg.get('text'):
            captions.append({'start': sg['out_start'], 'end': sg['out_end'], 'speaker': 'X', 'text': sg['text'],
                             'new_turn': False, 'kind': sg['kind']})
    captions.sort(key=lambda c: c['start'])
    for i, c in enumerate(captions):          # a caption never runs on into the next one (or a freeze or flash)
        if i + 1 < len(captions) and c['end'] > captions[i + 1]['start']:
            c['end'] = captions[i + 1]['start']
    captions = [c for c in captions if c['end'] - c['start'] > 0.05]
    for c in captions:                      # fixes that span tokens ('1 ,500') apply to the joined caption text
        c['text'] = apply_fixes(c['text'], spk['fixes'])
        c['text'] = re.sub(r"\bi\b(?=('m|'ve|'d|'ll)?\b)", 'I', c['text'])   # the transcriber's lowercase "i" (test-7)
        c['text'] = re.sub(r'\b([A-Z]{1,3}) ?& ?([A-Z]{1,3})\b', r'\1&\2', c['text'])   # "S &P" -> "S&P" (test-7)

    # emphasis: key phrases the renderer sets apart (italic serif, the way the references mix type on a key phrase)
    for c in captions:
        c['emphasis'] = []
        for ph in cut.get('emphasis', []):
            if isinstance(ph, list):             # [phrase, from, to] in output seconds: only that once (test-11)
                ph, lo, hi = ph
                if not lo <= c['start'] < hi:
                    continue
            m = re.search(r'(?<!\w)' + re.escape(ph) + r'(?!\w)', c['text'], flags=re.I)   # whole words: no half-yellow 'push|es' (test-11)
            if m:
                c['emphasis'].append(m.group(0))

    def to_out(t_src, near=False):
        """Source time -> output time. near: if that moment was cut (a pause the tightening removed), use the next
        kept moment within 1.5s, so a graphic anchored there still lands."""
        for sg in main_segs:
            if sg['src_in'] <= t_src <= sg['src_out']:
                return round(sg['out_start'] + (t_src - sg['src_in']) / sg.get('speed', 1.0), 3)
        if near:
            nxt = [sg for sg in main_segs if 0 <= sg['src_in'] - t_src <= 1.5]
            if nxt:
                return nxt[0]['out_start']
        return None

    face_y = face_centre_y(src, info)
    crop = crop_for(info, out_w, out_h, face_y)
    band = None
    if cut.get('layout') == 'band':           # the whole landscape shot as a band across a taller frame: gestures stay in
        crop = {'x': 0, 'y': 0, 'w': info['width'], 'h': info['height']}
        bh = round(out_w * info['height'] / info['width'])
        band = {'y': int(cut.get('band_y', round((out_h - bh) * 0.42))), 'h': bh}
    popups, sfx = [], []
    for pu in cut.get('popups', []):
        at = to_out(pu['at'])
        if at is None:
            continue
        popups.append({**pu, 'at': at, 'src_at': pu['at']})
        if pu['kind'] == 'emoji':
            popups[-1]['pos'] = emoji_spot(src, info, pu['at'] + 0.3, crop, out_w, out_h)
        if pu.get('sfx'):
            sfx.append({'at': at, 'sound': pu['sfx'], 'db': pu.get('sfx_db', -6), 'why': pu['kind']})
    sc = cut.get('sfx_on_cuts')
    if sc:
        every = max(1, round(1 / sc['share']))
        for i, sg in enumerate(segs[1:], 1):
            if i % every == 0 and not any(abs(x['at'] - sg['out_start']) < 0.6 for x in sfx):
                sfx.append({'at': max(0, round(sg['out_start'] - 0.15, 3)), 'sound': sc['sounds'][(i // every) % len(sc['sounds'])],
                            'db': sc.get('db', -14), 'why': 'cut'})
    # designed scenes: placed on the output timeline, with inner cues taken from word times so each graphic
    # lands on the word that says it; each scene brings its own sounds
    graphics = []
    catalog_ = load(os.path.join(ROOT, 'references', 'sound', 'catalog.json'))
    beats = []
    if cut.get('music'):
        tr = catalog_['music'][cut['music']['track']]
        if 'beats' not in tr:                 # the track's beat grid, cached in the catalog
            import librosa
            y, sr = librosa.load(os.path.join(ROOT, tr['file']), sr=22050, mono=True)
            _, bf = librosa.beat.beat_track(y=y, sr=sr)
            tr['beats'] = [round(float(b), 3) for b in librosa.frames_to_time(bf, sr=sr)]
            json.dump(catalog_, open(os.path.join(ROOT, 'references', 'sound', 'catalog.json'), 'w'), indent=1)
        beats = tr['beats']
    LEAD = 3 / info['fps']                    # graphics lead their word by 3 frames

    def timed_at(at):
        """Lead the word slightly, and land on the music's beat if one is within 0.12s."""
        target = at - LEAD
        near = min(beats, key=lambda b: abs(b - target)) if beats else None
        return round(near if near is not None and abs(near - target) <= 0.12 else max(0.0, target), 3)

    def src_at(t_out):
        for sg in segs:
            if sg['out_start'] <= t_out < sg['out_end']:
                return sg, sg['src_in'] + (0 if sg['kind'] == 'freeze' else t_out - sg['out_start'])
        return None, None

    def people_track(at, dur, step=0.25):
        """Where the people are (union of face boxes, extended to the shoulders) in output pixels, over a graphic."""
        k = out_w / crop['w']
        origin_y = (face_y * info['height'] - crop['y']) * k
        w, h = 360, int(round(360 * info['height'] / info['width']))
        out = []
        for i in range(int(dur / step) + 1):
            sg, ts = src_at(at + i * step)
            if sg is None:
                continue
            f = media.frame_at(src, ts, w, h)
            faces = _faces(f) if f is not None else []
            if not faces:
                continue
            x0 = min(fx - fw / 2 for fx, fy, fw, fh in faces) * info['width']
            x1 = max(fx + fw / 2 for fx, fy, fw, fh in faces) * info['width']
            y0 = min(fy - fh / 2 for fx, fy, fw, fh in faces) * info['height']
            y1 = max(fy + fh * 1.7 for fx, fy, fw, fh in faces) * info['height']
            z = sg['zoom']
            X = lambda v: (out_w / 2) + ((v - crop['x']) * k - out_w / 2) * z
            Y = lambda v: origin_y + ((v - crop['y']) * k - origin_y) * z
            out.append([round(i * step, 2), round(X(x0)), round(Y(y0)), round(X(x1) - X(x0)), round(Y(y1) - Y(y0))])
        return out

    ocr_path = os.path.join(shoot, 'analysis', os.path.splitext(spk['source'])[0] + '-ocr.json')
    ocr_frames = load(ocr_path) if os.path.exists(ocr_path) else []

    def text_track(at, dur, text, side=None, step=0.2):
        """Where a piece of text in the footage is (e.g. the logo on a shirt), from the OCR, in output pixels."""
        key = re.sub(r'[^A-Z]', '', text.upper())[1:-1]          # tolerant of a misread first/last letter
        k = out_w / crop['w']
        origin_y = (face_y * info['height'] - crop['y']) * k
        out = []
        for i in range(int(dur / step) + 1):
            sg, ts = src_at(at + i * step)
            if sg is None:
                continue
            cands = [b for f in ocr_frames if abs(f['t'] - ts) <= 0.11 for b in f['boxes'] if key in re.sub(r'[^A-Z]', '', b['text'].upper())]
            if side:
                cands = [b for b in cands if (b['box'][0] + b['box'][2] / 2 < 0.5) == (side == 'left')]
            if not cands:
                continue
            x, y, w, h = cands[0]['box']
            z = sg['zoom']
            X = lambda v: (out_w / 2) + ((v * info['width'] - crop['x']) * k - out_w / 2) * z
            Y = lambda v: origin_y + ((v * info['height'] - crop['y']) * k - origin_y) * z
            out.append([round(i * step, 2), round(X(x)), round(Y(y)), round(X(x + w) - X(x)), round(Y(y + h) - Y(y))])
        return out

    def add_graphic(g, at, lead=False):
        if lead:
            at = timed_at(at)
        cues = {}
        for name, src_t in (g.get('cues') or {}).items():
            o = to_out(src_t, near=True)
            if o is not None:
                cues[name] = round(o - at, 3)
        gg = {k: v for k, v in g.items() if k not in ('cues', 'sfx')}
        gg.update({'at': round(at, 3), 'cues': cues})
        if (g.get('props') or {}).get('anchor') == 'people':
            gg['props'] = {**g['props'], 'track': people_track(at, g['dur'])}
        elif (g.get('props') or {}).get('anchor') == 'text':
            gg['props'] = {**g['props'], 'track': text_track(at, g['dur'], g['props']['text'], g['props'].get('side'))}
        graphics.append(gg)
        for snd in g.get('sfx', []):
            off = cues.get(snd['at'], 0.0) if isinstance(snd['at'], str) else snd['at']
            for k in range(snd.get('repeat', 1)):
                sfx.append({'at': round(at + off + k * snd.get('every', 0), 3), 'sound': snd['sound'], 'db': snd.get('db', -8), 'why': g['kind']})
    for sg in segs:
        if sg['kind'] == 'teaser' and sg.get('graphic'):
            add_graphic({**sg['graphic'], 'dur': round(sg['out_end'] - sg['out_start'], 3), 'full': True}, sg['out_start'])
    if cut.get('hook_line') and teaser_end:
        add_graphic({'kind': 'hook-line', 'dur': teaser_end, 'props': {'text': cut['hook_line']}}, 0.0)
    for g in cut.get('graphics', []):
        at = to_out(g['at'], near=True)
        if at is None:
            continue
        if 'until' in g:                      # a scene can run to a source moment, across any cuts in between
            end = to_out(g['until'], near=True)
            if end is None:                   # the end moment was cut: run to the end of the last kept bit before it
                before = [sg for sg in main_segs if sg['src_out'] <= g['until']]
                end = before[-1]['out_end'] if before else None
            g = {**g, 'dur': round((end if end is not None else duration) - at, 3)}
            g.pop('until')
        add_graphic(g, at, lead=g.get('lead', True))
    # captions step aside while a full-screen scene is up: the scene is already showing the line
    full = [(g['at'], g['at'] + g['dur']) for g in graphics if g.get('full')]
    captions = [c for c in captions if c.get('kind') or not any(a - 0.05 < (c['start'] + c['end']) / 2 < b for a, b in full)]

    impacts = []
    for im in energy.get('impacts', []):
        at = to_out(im['at'])
        if at is None:
            continue
        impacts.append({'at': at, 'zoom': im.get('zoom', 1.2), 'shake': im.get('shake', True), 'src_at': im['at']})
        if im.get('sfx'):
            sfx.append({'at': at, 'sound': im['sfx'], 'db': im.get('sfx_db', -6), 'why': 'impact'})
    for x in cut.get('sfx', []):               # sounds that land a spoken moment (a punchline, a cheer), not a graphic
        at = to_out(x['at'])
        if at is not None:
            sfx.append({'at': at, 'sound': x['sound'], 'db': x.get('db', -16), 'why': x.get('why', 'moment')})
    # role sounds (taste log 35): with "role_sounds": true, every cut carries the brand's sound for its job. A framing
    # change is a 'step', any other cut a 'jump'; a hard ending gets the 'ending' hit on the cut to black. A cut that
    # already lands a graphic or spoken-moment sound (within 0.4s) keeps that one.
    roles = (brand.get('sound') or {}).get('roles', {})
    if cut.get('role_sounds') and roles:
        main_ = [sg for sg in segs if sg['kind'] == 'main']
        for prev, sg in zip(main_, main_[1:]):
            role = 'step' if abs((sg.get('zoom') or 1) - (prev.get('zoom') or 1)) > 0.01 and abs(prev['src_out'] - sg['src_in']) < 0.02 else 'jump'
            if role in roles and not any(abs(x['at'] - sg['out_start']) < 0.4 for x in sfx):
                db_ = (cut.get('role_db') or {}).get(role, roles[role]['db'])     # a cut may set a role quieter (many steps on one take)
                sfx.append({'at': sg['out_start'], 'sound': roles[role]['sound'], 'db': db_, 'why': role})
        if hard and 'ending' in roles:
            sfx.append({'at': round(segs[-1]['out_end'], 3), 'sound': roles['ending']['sound'], 'db': (cut.get('role_db') or {}).get('ending', roles['ending']['db']), 'why': 'ending'})
    sfx = [x for x in sfx if not any(abs(x['at'] - m) < 0.15 for m in cut.get('mute_sfx_at', []))]   # the critic's cuts
    tsfx = energy.get('transition_sfx', {})
    for sg in segs:
        if sg.get('transition') in tsfx and not any(abs(x['at'] - sg['out_start']) < 0.25 for x in sfx):
            sfx.append({'at': sg['out_start'], 'sound': tsfx[sg['transition']], 'db': energy.get('transition_db', -8), 'why': 'transition'})
    if segs and segs[0]['kind'] == 'teaser' and energy.get('title_hit'):
        sfx.append({'at': teaser_end, 'sound': energy['title_hit'], 'db': -4, 'why': 'title'})
    sfx.sort(key=lambda x: x['at'])
    catalog = load(os.path.join(ROOT, 'references', 'sound', 'catalog.json'))
    for x in sfx:                             # line each sound's loudest moment up with its cue
        x['start'] = max(0.0, round(x['at'] - catalog['sfx'][x['sound']].get('peak_s', 0.0), 3))
    music = None
    if cut.get('music'):
        m = cut['music']
        music = {**m, **catalog['music'][m['track']]}
        if m.get('file'):                     # a prepared variant of the track (e.g. looped on bar lines to cover a long take)
            music['file'] = m['file']
        # "db_under_voice" means under the VOICE, whatever the track's own level: library files differ by 15 dB+
        # (smile was near-inaudible at 16 under, Hip Hop 04 masked words at 16 under; 5 Nov). Measure both and set
        # the gain so the bed really sits that far below the voice.
        def loud_db(path, start=0.0, dur=None):
            import subprocess as sp
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{start:.2f}'] + (['-t', f'{dur:.2f}'] if dur else []) + \
                  ['-i', path, '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-']
            y = np.frombuffer(sp.run(cmd, capture_output=True).stdout, np.float32)
            w = [float(np.sqrt(np.mean(y[i:i + 6400] ** 2))) for i in range(0, len(y) - 6400, 6400)]
            return 20 * np.log10(np.percentile(w, 90) + 1e-9) if w else -60.0
        voice_db = loud_db(src) + 20 * np.log10(max(1e-3, cut.get('source_volume', 1.0)))
        track_db = loud_db(os.path.join(ROOT, music['file']), m.get('offset_s', 0.0) or 0.0, 60)
        music['db_under_voice_requested'] = m['db_under_voice']
        music['db_under_voice'] = round(m['db_under_voice'] + track_db - voice_db, 1)
        music['measured'] = {'voice_db': round(voice_db, 1), 'track_db': round(track_db, 1)}
        if m.get('plays'):                    # music that stops and restarts with the story: [{at, until, offset_s}] in source time
            music['plays'] = []
            for pl in m['plays']:
                a0 = to_out(pl['at'], near=True) if pl.get('at') is not None else 0.0
                a1 = to_out(pl['until'], near=True) if pl.get('until') is not None else duration
                if a0 is not None and a1 is not None and a1 > a0:
                    music['plays'].append({'start': a0, 'end': a1, 'offset': pl.get('offset_s', 0.0)})
    # speech intervals on the output timeline, for ducking the music under the voice
    speech = []
    for w in timed:
        if speech and w['start'] - speech[-1][1] < 0.35:
            speech[-1][1] = w['end']
        else:
            speech.append([w['start'], w['end']])

    # punch-ins: only as many as the recipe allows, capped by the platform and by what the footage can take
    share = 0 if energy else t['punch_in_share']['target']
    zoom_cap = min(float(str(t.get('punch_in_zoom_max', {}).get('target', 1.15))), 1.12 if info['height'] <= 1920 else 1.3)
    n_punch = int(round(share * max(0, len(segs) - 1)))
    for s in segs[1::2][:n_punch]:
        s['zoom'] = zoom_cap

    plan = {
        'shoot': os.path.relpath(shoot, ROOT), 'source': spk['source'], 'cut': os.path.basename(cut_path),
        'subcategory': cut['subcategory'], 'platform': cut['platform'], 'brand': brand['name'], 'name': cut.get('name', cut['platform']),
        'format': {'width': out_w, 'height': out_h, 'fps': round(info['fps'], 3), 'aspect': fmt['aspect']},
        'source_info': {'width': info['width'], 'height': info['height'], 'fps': info['fps'], 'duration': info['duration']},
        'crop': crop, 'face_centre_y': round(face_y, 3),
        'duration': duration, 'segments': segs, 'alignments': alignments,
        'caption_colours': cut.get('caption_colours', {}), 'caption_size': cut.get('caption_size'), 'caption_font': cut.get('caption_font'), 'caption_y': cut.get('caption_y'), 'caption_case': cut.get('caption_case'), 'caption_emphasis': cut.get('caption_emphasis'),
        'band': band, 'captions_off': bool(cut.get('captions_off')), 'raw': bool(cut.get('raw')),
        'music_drives': bool(cut.get('music_drives')), 'ending': 'hard' if hard else 'ease', 'fade_out_s': 0 if hard else cut.get('fade_out_s', 1.2), 'captions': captions, 'source_volume': cut.get('source_volume', 1.0),
        # an on-screen title card: a list of lines. A plain string is a mistake (it would print letter by letter).
        'title': {'lines': cut['title'], 'style': cut.get('title_style'), 'hold_s': cut.get('title_hold_s', brand['title']['hold_s']), 'start': teaser_end} if isinstance(cut.get('title'), list) and cut['title'] else None,
        'impacts': impacts, 'style_refs': cut.get('style_refs'), 'graphics': graphics,
        'style': {'captions': brand['captions'][cut['platform']], 'fonts': brand['fonts'], 'colours': brand['colours'],
                  'caption_band': t['caption_band']['target'], 'caption_case': t['caption_case']['target'],
                  'speaker_turns': brand['speaker_turns']},
        'audio': {'loudness_lufs': t['loudness_lufs']['target'], 'music': music, 'speech': speech,
                  'sfx': [{**x, 'file': catalog['sfx'][x['sound']]['file']} for x in sfx]},
        'popups': popups,
        'removed': cut.get('removed', []),
        'recipe': {'basis': rec['basis'], 'length_s': rec['format']['length_s'],
                   'targets': {k: t[k] for k in ('cuts_per_10s', 'shot_median_s', 'caption_words_median',
                                                 'caption_duration_median_s', 'punch_in_share', 'intensity_score')}},
    }
    out = os.path.join(shoot, f"plan-{cut.get('name', cut['platform'])}.json")   # a named cut = one of several variations
    with open(out, 'w') as fh:
        json.dump(plan, fh, indent=1)
    return out, plan


def main():
    shoot, cut = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    out, p = build(shoot, cut)
    words = [len(c['text'].split()) for c in p['captions']]
    print(f"{os.path.relpath(out, ROOT)}: {p['duration']:.1f}s, {len(p['segments'])} segments, {len(p['captions'])} captions "
          f"(median {np.median(words):.0f} words), crop {p['crop']}, faces at {p['face_centre_y']:.0%} height")
    from editor.preflight import report         # caption gaps and clipped cuts, caught here instead of after a render
    report(out)


if __name__ == '__main__':
    main()
