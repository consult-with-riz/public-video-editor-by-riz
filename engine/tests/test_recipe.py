"""Recipe logic without any video: fake analyses in a temp subcategory, then check the platform adaptation.

Run:  .venv/bin/python engine/tests/test_recipe.py
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyzer import intensity, recipe  # noqa: E402

FLASHY = {'shot_median_s': 0.9, 'shot_mean_s': 1.0, 'cuts_per_10s': 9.0, 'punch_in_share': 0.5,
          'caption_duration_median_s': 0.3, 'caption_words_median': 1, 'caption_highlight_word_share': 0.3,
          'sound_hit_on_cut_share': 0.7, 'saturation': 150, 'caption_case': 'ALL CAPS'}
CALM = {'shot_median_s': 3.0, 'shot_mean_s': 3.5, 'cuts_per_10s': 2.0, 'punch_in_share': 0.05,
        'caption_duration_median_s': 2.2, 'caption_words_median': 7, 'caption_highlight_word_share': 0.0,
        'sound_hit_on_cut_share': 0.0, 'saturation': 95, 'caption_case': 'mixed'}
checks = []


def check(name, ok, got):
    checks.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name.ljust(46), got)


check('flashy summary scores flashy', intensity.score(FLASHY)[1] == 'flashy', intensity.score(FLASHY)[:2])
check('calm summary scores clean', intensity.score(CALM)[1] == 'clean', intensity.score(CALM)[:2])

with tempfile.TemporaryDirectory() as tmp:
    sub = os.path.join(tmp, 'cat', 'sub')
    os.makedirs(os.path.join(sub, 'measured', 'analysis'))
    for name, base, jitter in [('01', FLASHY, 1.0), ('02', FLASHY, 1.1), ('03', CALM, 1.0), ('04', CALM, 0.9)]:
        summ = {k: (v * jitter if isinstance(v, (int, float)) else v) for k, v in base.items()}
        json.dump({'summary': summ}, open(os.path.join(sub, 'measured', 'analysis', f'{name}.json'), 'w'))

    ig = recipe.build(sub, 'instagram')['targets']
    li = recipe.build(sub, 'linkedin')
    t = li['targets']
    check('instagram keeps the reference pacing', ig['cuts_per_10s']['from'] == 'references', ig['cuts_per_10s'])
    check('linkedin (untagged) adapts from all refs', 'adapted' in li['basis'], li['basis'])
    check('linkedin cuts_per_10s capped at 4.5', t['cuts_per_10s']['max'] <= 4.5, t['cuts_per_10s'])
    check('linkedin shots held at least 1.4s', t['shot_median_s']['min'] >= 1.4, t['shot_median_s'])
    check('linkedin captions sentence case', t['caption_case']['target'] == 'Sentence case', t['caption_case'])
    check('linkedin bans frantic effects', 'cold-open montage' in li['banned'] and 'glitch or shake effects' in li['banned'], li['banned'])

    json.dump({'03.mp4': {'platform': 'linkedin'}, '04.mp4': {'platform': 'both'}}, open(os.path.join(sub, 'refs.json'), 'w'))
    li2 = recipe.build(sub, 'linkedin')
    check('linkedin with 2 tagged refs uses them', li2['basis'].startswith('2 references tagged linkedin'), li2['basis'])
    check('tagged calm refs need no scaling', li2['targets']['shot_median_s']['from'] == 'references', li2['targets']['shot_median_s'])
    ig2 = recipe.build(sub, 'instagram')
    check('instagram excludes linkedin-only refs', '3 references' in ig2['basis'] or 'tagged instagram' in ig2['basis'], ig2['basis'])

print(f'\n{sum(checks)}/{len(checks)} passed')
sys.exit(0 if all(checks) else 1)
