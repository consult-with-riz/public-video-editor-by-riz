"""Self-check: measure a finished reel with the same analyzer that measured the references, and compare it with
the recipe it was meant to follow. Anything outside the recipe's range is flagged with which way it is off.

Usage:  .venv/bin/python -m editor.check <shoot dir>/plan-<platform>.json
Writes  <shoot dir>/out/check-<platform>.md
"""
import json
import os
import sys

from analyzer import recipe
from analyzer.analyze import ROOT, analyze_one

MEASURES = [
    ('duration_s', 'Length (s)'), ('cuts_per_10s', 'Cuts per 10s'), ('shot_median_s', 'Median shot (s)'),
    ('punch_in_share', 'Punch-in share'), ('caption_words_median', 'Words per caption'),
    ('caption_duration_median_s', 'Seconds per caption'), ('loudness_lufs', 'Loudness (LUFS)'),
    ('saturation', 'Saturation'), ('intensity_score', 'Intensity (0–100)'),
]


def check(plan_path):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    video = os.path.join(shoot, 'out', f"{plan['platform']}.mp4")
    res = analyze_one(video, os.path.join(shoot, 'out', 'check'), force=True)
    got = json.load(open(res))['summary']
    targets = recipe.build(os.path.join(ROOT, 'references', 'library', plan['subcategory']), plan['platform'], only=plan.get('style_refs'))['targets']
    length = plan['recipe']['length_s']
    rows, flags = [], 0
    for key, label in MEASURES:
        v = got.get(key)
        if key == 'duration_s':
            lo, hi, tgt = length['min'], length['max'], f"{length['sweet'][0]}–{length['sweet'][1]}"
        else:
            t = targets.get(key, {})
            if 'min' not in t:
                continue
            lo, hi, tgt = t['min'], t['max'], t['target']
            if key == 'loudness_lufs':          # loudness is a platform target, not a range: allow ±1 LU
                lo, hi = t['target'] - 1, t['target'] + 1
        if v is None:
            status = 'not measured'
        elif v < lo - 1e-9:
            status, flags = f'below ({lo:g})', flags + 1
        elif v > hi + 1e-9:
            status, flags = f'above ({hi:g})', flags + 1
        else:
            status = 'ok'
        rows.append(f"| {label} | {v if v is None else round(v, 2)} | {tgt if isinstance(tgt, str) else round(tgt, 2)} | {lo:g}–{hi:g} | {status} |")
    report = '\n'.join([f"# Self-check: {plan['subcategory']} for {plan['platform']}", '',
                        f"Measured with the analyzer that built the recipe. {flags} measure(s) outside the recipe's range.", '',
                        '| Measure | This reel | Recipe target | Recipe range | |', '|---|---|---|---|---|', *rows, ''])
    out = os.path.join(shoot, 'out', f"check-{plan['platform']}.md")
    open(out, 'w').write(report)
    return out, report


if __name__ == '__main__':
    print(check(os.path.abspath(sys.argv[1]))[1])
