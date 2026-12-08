"""The look: brightness, contrast, saturation, warmth, shadow lift and a small palette."""
import cv2
import numpy as np


def frame_stats(rgb):
    f = rgb.astype(np.float32)
    luma = 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]
    sat = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[..., 1].astype(np.float32)
    return {'brightness': float(luma.mean()), 'contrast': float(luma.std()),
            'shadows_p5': float(np.percentile(luma, 5)), 'highlights_p95': float(np.percentile(luma, 95)),
            'saturation': float(sat.mean()),
            'warmth': float(f[..., 0].mean() - f[..., 2].mean()),             # red minus blue
            'tint': float(f[..., 1].mean() - (f[..., 0].mean() + f[..., 2].mean()) / 2)}   # green vs magenta


def palette(samples, k=6):
    px = np.concatenate([rgb[::6, ::6].reshape(-1, 3) for _, rgb in samples]).astype(np.float32)
    if len(px) < k:
        return []
    _, labels, centers = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3,
                                    cv2.KMEANS_PP_CENTERS)
    share = np.bincount(labels.ravel(), minlength=k) / len(labels)
    order = np.argsort(-share)
    return [{'hex': '#%02x%02x%02x' % tuple(int(c) for c in centers[i]), 'share': round(float(share[i]), 3)}
            for i in order]


def analyze(samples, shots, fps):
    stats = [(i, frame_stats(rgb)) for i, rgb in samples]
    keys = list(stats[0][1]) if stats else []
    overall = {k: round(float(np.mean([s[k] for _, s in stats])), 1) for k in keys}
    for shot in shots:
        sub = [s for i, s in stats if shot['start'] * fps <= i < shot['end'] * fps]
        shot['colour'] = {k: round(float(np.mean([s[k] for s in sub])), 1) for k in keys} if sub else None
    spread = {k: round(float(np.std([sh['colour'][k] for sh in shots if sh['colour']])), 1) for k in keys}
    return {'overall': overall, 'shot_to_shot_spread': spread, 'palette': palette(samples)}
