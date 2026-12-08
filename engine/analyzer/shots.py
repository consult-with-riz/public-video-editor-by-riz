"""Cuts, shot lengths, what kind of cut each one is, and how the camera moves inside each shot."""
import cv2
import numpy as np

from . import media

SW, SH = 144, 256           # analysis size for 9:16 footage (scaled, aspect may squash for other ratios: fine for diffs)
MIN_SHOT = 4                # frames; anything shorter is a flash, not a shot
FPS = 30                    # every reel is analysed on a constant 30fps clock: screen recordings and re-encoded
                            # reels have uneven frame timing, so frame index / source fps is not a reliable time
MOTION_FPS = 10
MOTION_CUT_MIN = 12         # cut inside motion: pixel change at least this (a hard cut scores 30-60, plain motion 2-10)
MOTION_CUT_SPIKE = 1.25     # ... and this many times the busiest of the 2 frames either side
MOTION_CUT_HIST = 0.2       # ... and the colour histogram moves at least this much (0 same, 1 nothing shared)
MOTION_CUT_HIST_SPIKE = 2.0 # ... and at least twice as much as on any of the 2 frames either side


def scan(path, info):
    """One decode pass: per-frame cut scores, colour samples, 10fps grayscale for motion, and sharper grayscale
    frames either side of every likely cut (kept from this same pass, so they line up exactly with the cut clock)."""
    step = FPS // MOTION_FPS
    scores, hist_scores, colour_samples, motion = [], [], [], []
    near_cut, last_big = {}, None
    prev = prev_hist = None
    for i, big in enumerate(media.frames(path, SW * 2, SH * 2, fps=FPS)):
        rgb = cv2.resize(big, (SW, SH), interpolation=cv2.INTER_AREA)
        gray_big = cv2.cvtColor(big, cv2.COLOR_RGB2GRAY)
        if i - 1 in near_cut and near_cut[i - 1][1] is None:
            near_cut[i - 1] = (near_cut[i - 1][0], gray_big)          # the frame after the candidate cut
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
        hist = _hist(hsv)
        hist_scores.append(float(np.abs(hist - prev_hist).sum()) / 2 if prev_hist is not None else 0.0)
        prev_hist = hist
        if prev is not None:
            d = np.abs(hsv - prev)
            d[..., 0] = np.minimum(d[..., 0], 180 - d[..., 0])            # hue wraps around
            scores.append(float(d.mean(axis=(0, 1)) @ np.array([1.0, 1.0, 1.0])) / 3)
        else:
            scores.append(0.0)
        prev = hsv
        if i and scores[-1] >= 6:
            near_cut[i] = (last_big, None)                               # the frame before the candidate cut
        last_big = gray_big
        if i % 3 == 0:
            colour_samples.append((i, rgb))
        if i % step == 0:
            motion.append((i, cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)))
    return np.array(scores), colour_samples, motion, near_cut, np.array(hist_scores)


def _hist(hsv):
    """Colour make-up of a frame, ignoring where things are: hue x saturation (16 x 8) and brightness (16 bins),
    each normalised. Camera motion moves pixels but barely changes this; a cut to another place changes it."""
    hs = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]).ravel()
    v = cv2.calcHist([hsv], [2], None, [16], [0, 256]).ravel()
    return np.concatenate([hs / (hs.sum() + 1e-9), v / (v.sum() + 1e-9)]) / 2


def detect_cuts(scores, fps, hist_scores=None):
    """Adaptive threshold: a frame is a cut when its change score towers over the local median.

    Second rule, for cuts hidden inside motion (a whip pan into the next shot, a cut between two handheld moves):
    there the neighbours are busy too, so the local median is high and the first rule misses the cut. Such a cut is
    still a one-frame spike over its immediate neighbours, and the colour make-up of the frame changes at that frame
    far more than on the frames around it (camera motion shifts pixels, not the colour histogram). The neighbours must
    not include a near-still frame, which is how a duplicated frame (24 to 30 fps) fakes a spike in plain motion."""
    n = len(scores)
    cuts = []
    win = max(5, int(fps * 0.5))
    for i in range(1, n):
        lo, hi = max(1, i - win), min(n, i + win + 1)
        local = np.delete(scores[lo:hi], i - lo)
        base = float(np.median(local)) if len(local) else 0.0
        s = scores[i]
        peak = s == scores[max(1, i - 2):min(n, i + 3)].max()
        cut = s >= 6 and s >= 3.0 * base + 3 and peak
        if not cut and peak and hist_scores is not None and s >= MOTION_CUT_MIN and 2 <= i < n - 2:
            nb = np.concatenate([scores[i - 2:i], scores[i + 1:i + 3]])
            hn = np.concatenate([hist_scores[i - 2:i], hist_scores[i + 1:i + 3]])
            cut = (s >= MOTION_CUT_SPIKE * nb.max() and nb.min() >= 0.25 * nb.max()
                   and hist_scores[i] >= MOTION_CUT_HIST and hist_scores[i] >= MOTION_CUT_HIST_SPIKE * hn.max())
        if cut and (not cuts or i - cuts[-1] >= MIN_SHOT):
            cuts.append(i)
    return cuts


def classify_cut(a, b):
    """Compare the frame before and after a cut: same framing (jump cut), zoomed in/out (punch), or a new shot."""
    if a is None or b is None:
        return {'type': 'new-shot', 'scale': None}
    orb = cv2.ORB_create(1500)
    ka, da = orb.detectAndCompute(a, None)
    kb, db = orb.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 20 or len(kb) < 20:
        return {'type': 'new-shot', 'scale': None}
    matches = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(da, db, k=2)
    good = [m for m, *rest in matches if rest and m.distance < 0.75 * rest[0].distance]
    if len(good) < 20:
        return {'type': 'new-shot', 'scale': None}
    pa = np.float32([ka[m.queryIdx].pt for m in good])
    pb = np.float32([kb[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=4)
    if M is None or inl is None or inl.sum() < 15 or inl.sum() / len(good) < 0.3:
        return {'type': 'new-shot', 'scale': None}
    # on-screen text that stays put across a cut matches perfectly even when the shot changes, so also demand
    # that most of the frame lines up after the warp (median pixel difference, which ignores small text areas)
    h, w = a.shape
    warped = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    valid = cv2.warpAffine(np.full_like(a, 255), M, (w, h)) > 0
    if valid.mean() < 0.3 or float(np.median(np.abs(warped[valid].astype(int) - b[valid].astype(int)))) > 18:
        return {'type': 'new-shot', 'scale': None}
    scale = float(np.hypot(M[0, 0], M[1, 0]))
    if scale > 1.1:
        kind = 'punch-in'
    elif scale < 0.91:
        kind = 'punch-out'
    else:
        kind = 'jump-cut'     # same framing, time skipped
    return {'type': kind, 'scale': round(scale, 3)}


def shot_motion(motion_frames, start, end):
    """Global camera movement inside a shot from optical flow: pan speed, shake and zoom drift."""
    fr = [g for i, g in motion_frames if start <= i < end]
    if len(fr) < 3:
        return {'kind': 'too-short', 'pan': 0.0, 'shake': 0.0, 'zoom_per_s': 0.0}
    ys, xs = np.mgrid[0:SH, 0:SW].astype(np.float32)
    rx, ry = xs - SW / 2, ys - SH / 2
    rr = rx * rx + ry * ry
    trans, zooms = [], []
    for g0, g1 in zip(fr, fr[1:]):
        f = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        tx, ty = float(np.median(f[..., 0])), float(np.median(f[..., 1]))
        trans.append((tx, ty))
        fx, fy = f[..., 0] - tx, f[..., 1] - ty
        zooms.append(float((fx * rx + fy * ry).sum() / rr.sum()))   # radial expansion per step
    t = np.array(trans) / SW                                         # fraction of frame width per step
    speed = float(np.hypot(t[:, 0], t[:, 1]).mean()) * MOTION_FPS     # frame-widths per second
    shake = float(np.hypot(*np.diff(t, axis=0).T).mean()) * MOTION_FPS if len(t) > 2 else 0.0
    zoom = float(np.mean(zooms)) * MOTION_FPS
    if abs(zoom) > 0.03:
        kind = 'push-in' if zoom > 0 else 'pull-out'
    elif shake > 0.08:
        kind = 'handheld'
    elif speed > 0.05:
        kind = 'pan/tracking'
    else:
        kind = 'static'
    return {'kind': kind, 'pan': round(speed, 3), 'shake': round(shake, 3), 'zoom_per_s': round(zoom, 3)}


def analyze(path, info):
    fps = FPS
    scores, colour_samples, motion, near_cut, hist_scores = scan(path, info)
    n = len(scores)
    cuts = detect_cuts(scores, fps, hist_scores)
    bounds = [0] + cuts + [n]
    shots = []
    for k in range(len(bounds) - 1):
        s, e = bounds[k], bounds[k + 1]
        shot = {'index': k, 'start': round(s / fps, 3), 'end': round(e / fps, 3), 'length': round((e - s) / fps, 3),
                'motion': shot_motion(motion, s, e)}
        shot['cut_in'] = classify_cut(*near_cut.get(s, (None, None))) if k else {'type': 'start', 'scale': None}
        shots.append(shot)
    return {'frame_count': n, 'cuts': [round(c / fps, 3) for c in cuts], 'shots': shots}, colour_samples
