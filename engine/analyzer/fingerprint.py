"""Combine every analysed reel in a subcategory into its fingerprint: the typical value and range of each measure,
which measures the references agree on, and which reel is the odd one out.

Usage:  .venv/bin/python -m analyzer.fingerprint references/library/talking-head/hot-take [--platform linkedin]
Writes fingerprint.json + fingerprint.md (all references) into the subcategory folder, or with --platform
fingerprint-<platform>.json/.md built only from references tagged for that platform in refs.json.
Riz's own posted reels sit apart in riz/ (riz/NN.mp4, riz/refs.json, riz/analysis/): they are not mixed into the
references' typical values, they get their own "riz" section side by side, and the recipe takes Riz's value as the target.
These hold numbers only, no frames or words from the reels, so they can be committed.
"""
import glob
import json
import os
import sys
from collections import Counter

import numpy as np

from . import intensity

SECTIONS = [
    ('Overall intensity', ['intensity_score', 'intensity_band']),
    ('Length and pacing', ['duration_s', 'shot_count', 'shot_median_s', 'shot_mean_s', 'cuts_per_10s']),
    ('Hook', ['first_cut_at_s', 'cuts_in_first_3s', 'first_word_at_s']),
    ('Cuts and camera', ['jump_cut_share', 'punch_in_share', 'new_shot_share', 'static_shot_share',
                         'handheld_shot_share', 'moving_shot_share']),
    ('Speech and sound', ['audio_verdict', 'speech_coverage', 'words_per_minute', 'pauses_over_0_4s', 'tempo_bpm',
                          'cuts_on_beat_share', 'cuts_on_beat_lift', 'sound_hit_on_cut_share', 'loudness_lufs']),
    ('Captions', ['caption_on_screen_share', 'caption_words_median', 'caption_duration_median_s', 'caption_band',
                  'caption_case', 'caption_line_height_px', 'caption_highlight_colour', 'caption_highlight_word_share',
                  'captions_follow_speech', 'has_title_card']),
    ('Colour', ['brightness', 'contrast', 'saturation', 'warmth', 'shadows_p5']),
]
# measures where wide disagreement between references is expected and not a sign of a mixed subcategory
LOOSE = {'duration_s', 'shot_count', 'tempo_bpm', 'first_word_at_s', 'loudness_lufs', 'pauses_over_0_4s'}


def fmt(v):
    if v is None:
        return '–'
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, float):
        return f'{v:.2f}'.rstrip('0').rstrip('.') if abs(v) < 100 else f'{v:.0f}'
    return str(v)


def manifest(subdir):
    """refs.json: per reel file, which platform it is a reference for ('instagram', 'linkedin' or 'both') plus where
    it came from. Reels missing from it count as Instagram references."""
    path = os.path.join(subdir, 'refs.json')
    return json.load(open(path)) if os.path.exists(path) else {}


def platform_of(man, name):
    entry = next((v for k, v in man.items() if os.path.splitext(k)[0] == name), {})
    return entry.get('platform', 'instagram')


def _summaries(folder):
    files = sorted(f for f in glob.glob(os.path.join(folder, '*.json')) if not f.endswith(('-words.json', '-ocr.json', '-graphics.json')))
    out = {os.path.splitext(os.path.basename(f))[0]: json.load(open(f))['summary'] for f in files}
    for s in out.values():            # analyses made before the intensity score existed
        if 'intensity_score' not in s:
            s['intensity_score'], s['intensity_band'], _ = intensity.score(s)
    return out


def riz(subdir, platform=None):
    """Riz's own posted reels in riz/: per measure, his value (one reel) or the median / most common across his reels.
    platform: only his reels tagged for that platform (or 'both') in riz/refs.json. None when he has none."""
    folder = os.path.join(subdir, 'riz')
    reels = _summaries(os.path.join(folder, 'analysis'))
    if platform:
        man = manifest(folder)
        reels = {n: s for n, s in reels.items() if platform_of(man, n) in (platform, 'both')}
    if not reels:
        return None
    measures = {}
    for _, keys in SECTIONS:
        for k in keys:
            vals = {n: reels[n].get(k) for n in reels}
            present = [v for v in vals.values() if v is not None]
            if not present:
                value = None
            elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in present):
                value = round(float(np.median(present)), 3)
            else:
                value = Counter(fmt(v) for v in present).most_common(1)[0][0]
            measures[k] = {'value': value, 'values': vals}
    return {'reels': list(reels), 'measures': measures}


def build(subdir, platform=None, only=None):
    """only: a list of reel names (e.g. ['04', '05']) to build the fingerprint from those references alone."""
    reels = _summaries(os.path.join(subdir, 'measured', 'analysis'))
    if only:
        reels = {n: s for n, s in reels.items() if n in only}
    elif platform:
        man = manifest(subdir)
        reels = {n: s for n, s in reels.items() if platform_of(man, n) in (platform, 'both')}
    if not reels:
        return None
    names = list(reels)
    fp = {'subcategory': os.path.relpath(subdir, os.path.join(subdir, '..', '..')), 'platform': platform or 'all',
          'reels': names, 'measures': {}}
    zs = {n: [] for n in names}
    for _, keys in SECTIONS:
        for k in keys:
            vals = {n: reels[n].get(k) for n in names}
            present = [v for v in vals.values() if v is not None]
            if not present:
                fp['measures'][k] = {'values': vals, 'kind': 'empty'}
                continue
            if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in present):
                a = np.array(present, float)
                med = float(np.median(a))
                spread = float((a.max() - a.min()) / (abs(med) + 1e-6)) if len(a) > 1 else 0.0
                agree = len(a) < 2 or k in LOOSE or spread <= 0.6 or (a.max() - a.min()) <= 0.15
                fp['measures'][k] = {'kind': 'number', 'median': round(med, 3), 'min': round(float(a.min()), 3),
                                     'max': round(float(a.max()), 3), 'agree': bool(agree), 'values': vals}
                mad = float(np.median(np.abs(a - med))) or (abs(med) * 0.1 + 1e-6)
                if k not in LOOSE:
                    for n, v in vals.items():
                        if v is not None:
                            zs[n].append(abs(v - med) / mad)
            else:
                c = Counter(fmt(v) for v in present)
                top, cnt = c.most_common(1)[0]
                fp['measures'][k] = {'kind': 'category', 'typical': top, 'agreement': round(cnt / len(present), 2),
                                     'agree': cnt / len(present) >= 0.66, 'values': vals}
    if len(names) >= 3:
        # share of measures on which a reel sits far (over 3 robust deviations) from the others
        score = {n: round(float(np.mean(np.array(z) > 3)), 2) for n, z in zs.items() if z}
        odd = max(score, key=score.get)
        fp['odd_one_out'] = {'reel': odd, 'score': score[odd], 'all_scores': score, 'flag': score[odd] >= 0.25}
    own = riz(subdir, None if platform in (None, 'all') else platform)
    if own:
        fp['riz'] = own
    return fp


def markdown(fp):
    names = fp['reels']
    title = fp['subcategory'] + ('' if fp.get('platform', 'all') == 'all' else f" ({fp['platform']} references)")
    out = [f"# Fingerprint: {title}", '',
           f"Built from {len(names)} reel{'s' * (len(names) != 1)}: {', '.join(names)}. "
           '"Agree" means the references are consistent on that measure, so the editor should hold to it. '
           'A ✗ means they disagree, so either it does not define the style or the subcategory mixes two styles.', '']
    head = '| Measure | Typical | Range | ' + ' | '.join(names) + ' | Agree |'
    rule = '|' + '---|' * (4 + len(names))
    for title, keys in SECTIONS:
        out += [f'## {title}', '', head, rule]
        for k in keys:
            m = fp['measures'][k]
            vals = ' | '.join(fmt(m['values'].get(n)) for n in names)
            if m['kind'] == 'number':
                rng = f"{fmt(m['min'])}–{fmt(m['max'])}" if len(names) > 1 else ''
                out.append(f"| {k} | {fmt(m['median'])} | {rng} | {vals} | {'✓' if m['agree'] else '✗'} |")
            elif m['kind'] == 'category':
                out.append(f"| {k} | {m['typical']} | {int(m['agreement'] * 100)}% agree | {vals} | {'✓' if m['agree'] else '✗'} |")
            else:
                out.append(f'| {k} | – | | {vals} | |')
        out.append('')
    if 'odd_one_out' in fp:
        o = fp['odd_one_out']
        pct = lambda v: f'{round(v * 100)}%'
        msg = (f"**{o['reel']}** is far from the others on {pct(o['score'])} of measures, so it probably belongs in another "
               'subcategory.' if o['flag'] else f"No reel stands out (most different: {o['reel']}, far off on "
               f"{pct(o['score'])} of measures; 25% or more would mean a misfit).")
        out += ['## Odd one out', '', msg, '', 'All reels: ' + ', '.join(f'{n} {pct(v)}' for n, v in o['all_scores'].items()), '']
    if fp.get('riz'):
        rz = fp['riz']
        out += ["## Riz's own reels", '',
                f"Riz's posted reels in riz/ ({', '.join(rz['reels'])}), side by side with the references. They are not part of "
                "the typical values above; where Riz has a value, the recipe uses it as the target.", '',
                '| Measure | References typical | Riz | ' + ' | '.join(f'riz {n}' for n in rz['reels']) + ' |',
                '|' + '---|' * (3 + len(rz['reels']))]
        for _, keys in SECTIONS:
            for k in keys:
                m, r = fp['measures'][k], rz['measures'][k]
                typ = fmt(m['median']) if m['kind'] == 'number' else m.get('typical', '–')
                out.append(f"| {k} | {typ} | {fmt(r['value'])} | " + ' | '.join(fmt(r['values'].get(n)) for n in rz['reels']) + ' |')
        out.append('')
    return '\n'.join(out)


def write(subdir, fp):
    suffix = '' if fp.get('platform', 'all') == 'all' else '-' + fp['platform']
    os.makedirs(os.path.join(subdir, 'measured'), exist_ok=True)     # machine-made files live in measured/ (7 Dec 2026)
    with open(os.path.join(subdir, 'measured', f'fingerprint{suffix}.json'), 'w') as fh:
        json.dump(fp, fh, indent=1)
    with open(os.path.join(subdir, 'measured', f'fingerprint{suffix}.md'), 'w') as fh:
        fh.write(markdown(fp))
    return os.path.join(subdir, 'measured', f'fingerprint{suffix}.md')


def main():
    subdir = os.path.abspath(sys.argv[1])
    platform = sys.argv[sys.argv.index('--platform') + 1] if '--platform' in sys.argv else None
    fp = build(subdir, platform)
    if fp is None:
        sys.exit(f'No analysed reels{" tagged " + platform if platform else ""} in {subdir}. '
                 f'Run: .venv/bin/python -m analyzer.learn {subdir}')
    print(f"fingerprint of {len(fp['reels'])} reels -> {os.path.relpath(write(subdir, fp))}")


if __name__ == '__main__':
    main()
