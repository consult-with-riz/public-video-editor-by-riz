"""Analyse every reference reel in one or more subcategories, then build each subcategory's fingerprints
(all references, plus one per platform that has tagged references) and a recipe for every platform profile.

Usage:  .venv/bin/python -m analyzer.learn references/library/talking-head/hot-take [more subcategories ...] [--force]
        .venv/bin/python -m analyzer.learn --all        every subcategory that has reels in refs/
"""
import glob
import os
import sys

from . import fingerprint, recipe
from .analyze import ROOT, VIDEO_EXT, analyze_one


def has_refs(sub):
    refs = os.path.join(sub, 'refs')
    return os.path.isdir(refs) and any(f.lower().endswith(VIDEO_EXT) for f in os.listdir(refs))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    force = '--force' in sys.argv
    if '--all' in sys.argv:
        args = sorted(os.path.dirname(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, 'references', 'library', '*', '*', 'refs', '')))
        args = [a for a in args if '/_template' not in a and has_refs(a)]
        if not args:
            sys.exit('No subcategory has reels in refs/ yet.')
    for sub in map(os.path.abspath, args):
        print(f'\n== {os.path.relpath(sub, ROOT)}')
        if not has_refs(sub):
            print('  no reels in refs/ yet, skipped')
            continue
        refs = os.path.join(sub, 'refs')
        for f in sorted(os.listdir(refs)):
            if f.lower().endswith(VIDEO_EXT):
                analyze_one(os.path.join(refs, f), os.path.join(sub, 'measured', 'analysis'), force)
        own = os.path.join(sub, 'riz')          # Riz's own posted reels: their own tier, analysed into riz/analysis
        if os.path.isdir(own):
            for f in sorted(os.listdir(own)):
                if f.lower().endswith(VIDEO_EXT):
                    analyze_one(os.path.join(own, f), os.path.join(own, 'analysis'), force)
        print('  fingerprint ->', os.path.relpath(fingerprint.write(sub, fingerprint.build(sub)), ROOT))
        platforms = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'rules', 'platforms')) if f.endswith('.json'))
        for p in platforms:
            own = fingerprint.build(sub, p)
            if own and len(own['reels']) >= recipe.MIN_PLATFORM_REFS:
                print(f'  fingerprint ({p}) ->', os.path.relpath(fingerprint.write(sub, own), ROOT))
            print(f'  recipe ({p}) ->', os.path.relpath(recipe.write(sub, recipe.build(sub, p)), ROOT))


if __name__ == '__main__':
    main()
