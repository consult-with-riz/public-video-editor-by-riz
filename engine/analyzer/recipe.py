"""The editing targets for one subcategory on one platform: its fingerprint, adapted by the platform profile.

Usage:  .venv/bin/python -m analyzer.recipe references/library/talking-head/explainer --platform linkedin
Writes recipe-<platform>.json (for the editor) and recipe-<platform>.md (for you) into the subcategory folder.

Where the numbers come from:
- At least 2 references tagged for the platform in refs.json: their own fingerprint; the platform only clamps.
- Otherwise: the fingerprint of all the subcategory's references, scaled and clamped by the platform profile.
- Riz's own posted reels for the platform (riz/ in the subcategory, see fingerprint.riz): wherever he has a measured
  value it is the target (from: "riz"); the references' value is kept alongside, and the range widens to include his.
  A style pinned to chosen references (only=...) leaves his values out.
Every value says which, so you can see what the references decided, what Riz did and what the platform imposed.
"""
import argparse
import json
import os

from . import fingerprint

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo root (code lives in engine/)
MIN_PLATFORM_REFS = 2


def load_platform(name):
    path = os.path.join(ROOT, 'rules', 'platforms', f'{name}.json')
    if not os.path.exists(path):
        raise SystemExit(f"Unknown platform '{name}'. Profiles: "
                         + ', '.join(f[:-5] for f in os.listdir(os.path.join(ROOT, 'rules', 'platforms')) if f.endswith('.json')))
    return json.load(open(path))


def adapt(m, rule, scale_it):
    """Apply one platform rule to one numeric measure.
    Returns target, min, max, whether anything changed, and which cap bound the whole range (if one did)."""
    t, lo, hi = m['median'], m['min'], m['max']
    if scale_it and 'scale' in rule:
        t, lo, hi = t * rule['scale'], lo * rule['scale'], hi * rule['scale']
    cap = None
    if 'min' in rule and hi <= rule['min']:
        cap = f"at least {fingerprint.fmt(rule['min'])}"
    if 'max' in rule and lo >= rule['max']:
        cap = f"at most {fingerprint.fmt(rule['max'])}"
    if 'min' in rule:
        t, lo, hi = max(t, rule['min']), max(lo, rule['min']), max(hi, rule['min'])
    if 'max' in rule:
        t, lo, hi = min(t, rule['max']), min(lo, rule['max']), min(hi, rule['max'])
    changed = (round(t, 3), round(lo, 3), round(hi, 3)) != (round(m['median'], 3), round(m['min'], 3), round(m['max'], 3))
    return round(t, 3), round(lo, 3), round(hi, 3), changed, cap


def build(subdir, platform_name, only=None):
    """only: build from these named references alone (a style pinned to chosen reels); the platform still clamps."""
    plat = load_platform(platform_name)
    own = fingerprint.build(subdir, platform_name, only=only)
    if only and own:
        fp, basis, scale_it = own, f'references {", ".join(only)} (style pinned)', False
    elif own and len(own['reels']) >= MIN_PLATFORM_REFS:
        fp, basis, scale_it = own, f'{len(own["reels"])} references tagged {platform_name}', False
    else:
        fp = fingerprint.build(subdir)
        if fp is None:
            raise SystemExit(f'No analysed reels in {subdir}. Run: .venv/bin/python -m analyzer.learn {subdir}')
        basis = f'all {len(fp["reels"])} references, adapted by the {plat["label"]} profile'
        scale_it = True
    targets = {}
    for k, m in fp['measures'].items():
        rule = plat['measures'].get(k, {})
        if m['kind'] == 'number':
            t, lo, hi, changed, cap = adapt(m, rule, scale_it)
            targets[k] = {'target': t, 'min': lo, 'max': hi, 'from': 'platform' if changed else 'references',
                          'references_agree': m['agree']}
            if cap:                       # the references sat entirely past a platform limit: a cap, not a range
                targets[k]['limit'] = cap
            if changed and rule.get('why'):
                targets[k]['why'] = rule['why']
        elif m['kind'] == 'category':
            targets[k] = {'target': m['typical'], 'from': 'references', 'references_agree': m['agree']}
    for k, v in plat['set'].items():
        targets[k] = {'target': v, 'from': 'platform'}
    rz = None if only else fingerprint.riz(subdir, platform_name)
    if rz:
        basis += f"; Riz's own reels ({', '.join(rz['reels'])}) set the target wherever measured"
        for k, m in rz['measures'].items():
            v, old = m['value'], targets.get(k)
            if v is None or old is None:
                continue
            new = {'target': v, 'from': 'riz', 'references_target': old['target'],
                   'references_agree': old.get('references_agree', True)}
            if isinstance(v, (int, float)) and 'min' in old:
                new['min'], new['max'] = round(min(old['min'], v), 3), round(max(old['max'], v), 3)
            targets[k] = new
    return {'subcategory': fp['subcategory'], 'platform': plat['name'], 'basis': basis, 'feel': plat['feel'],
            'format': plat['format'], 'safe_zone_px': plat['safe_zone_px'], 'targets': targets,
            'rules': plat['rules'], 'banned': plat['banned'], 'platform_status': plat['status']}


def markdown(r):
    fmtv = lambda v: fingerprint.fmt(v) if not isinstance(v, (dict, list)) else json.dumps(v)
    f = r['format']['default']
    out = [f"# Recipe: {r['subcategory']} on {r['platform']}", '',
           f"**Feel:** {r['feel']}", '',
           f"**Built from:** {r['basis']}.", '',
           f"**Format:** {f['width']}x{f['height']} ({f['aspect']}), {r['format']['length_s']['sweet'][0]}–"
           f"{r['format']['length_s']['sweet'][1]}s ideal. Safe margins (px): " +
           ', '.join(f'{k} {v}' for k, v in r['safe_zone_px'].items() if k != 'note') + '.', '',
           '| Measure | Target | Range | From | Why |', '|---|---|---|---|---|']
    for k, t in r['targets'].items():
        rng = t.get('limit') or (f"{fmtv(t['min'])}–{fmtv(t['max'])}" if 'min' in t else '')
        src = t['from'] + ('' if t.get('references_agree', True) else ' (references disagree)')
        why = t.get('why', '') or (f"references: {fmtv(t['references_target'])}" if 'references_target' in t else '')
        out.append(f"| {k} | {fmtv(t['target'])} | {rng} | {src} | {why} |")
    out += ['', '## Rules', ''] + [f'- {x}' for x in r['rules']]
    if r['banned']:
        out += ['', '## Never', ''] + [f'- {x}' for x in r['banned']]
    out += ['', f"_Platform profile status: {r['platform_status']}_", '']
    return '\n'.join(out)


def write(subdir, r):
    os.makedirs(os.path.join(subdir, 'measured'), exist_ok=True)
    base = os.path.join(subdir, 'measured', f"recipe-{r['platform']}")
    with open(base + '.json', 'w') as fh:
        json.dump(r, fh, indent=1)
    with open(base + '.md', 'w') as fh:
        fh.write(markdown(r))
    return base + '.md'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('subcategory')
    ap.add_argument('--platform', default='instagram')
    a = ap.parse_args()
    sub = os.path.abspath(a.subcategory)
    print('recipe ->', os.path.relpath(write(sub, build(sub, a.platform))))


if __name__ == '__main__':
    main()
