"""One number for how loud an edit is, 0 (calm) to 100 (frantic), built from measures the analyzer already has.

It is how a reference gets labelled clean / moderate / flashy, and how a finished LinkedIn edit is checked.
The weights and bands are a first guess: recalibrate them once there are clean and flashy references side by side.
"""

# (measure, value that counts as calm = 0, value that counts as full intensity = 1, weight)
PARTS = [
    ('cuts_per_10s', 1.5, 6.0, 3),
    ('punch_in_share', 0.0, 0.5, 2),
    ('caption_duration_median_s', 2.0, 0.4, 2),        # short-lived captions = word-by-word pops
    ('caption_highlight_word_share', 0.0, 0.25, 1),
    ('sound_hit_on_cut_share', 0.0, 0.6, 1),
    ('saturation', 90.0, 160.0, 1),
]
BANDS = [(35, 'clean'), (60, 'moderate'), (101, 'flashy')]


def score(summary):
    total = weight = 0.0
    parts = {}
    for key, calm, full, w in PARTS:
        v = summary.get(key)
        if v is None:
            continue
        x = min(1.0, max(0.0, (v - calm) / (full - calm)))
        parts[key] = round(x, 2)
        total += w * x
        weight += w
    s = round(100 * total / weight) if weight else None
    band = next(name for limit, name in BANDS if s is None or s < limit) if s is not None else None
    return s, band, parts
