"""Export a finished edit as pieces for Riz to keep editing in Instagram's Edits app (Mac), one clip per graphic.

Usage:  .venv/bin/python -m editor.export <shoot dir>/plan-<platform>.json [--only=video,graphics,captions,music]
Writes  ~/Movies/Edits/<shoot>-<name>/   (Edits is sandboxed: it reads only under ~/Movies)
        and links it from <shoot dir>/export/<name>
  video-clean.mp4        Riz full-frame for the whole take: the cut, the zoom staircase and the voice. No split
                         windows, graphics, captions, music or effects.
  graphics/NN-<what>-at-MmSS.Ss.<ext>
                         one clip per graphic, to place at its time:
                         .mp4 = a split-layout segment (the graphic with Riz in his window, full frame to full frame),
                                opaque, silent; it covers the main video while it plays
                         .mov = an overlay (screenshot strip, popup, title), ProRes 4444 with transparency
  captions.mov           the styled captions on a transparent background, full length (ProRes 4444)
  captions.srt           the caption text and timings
  music.wav              the music bed with its levels, ducking and fades, full length
  sfx/NN-<sound>-at-MmSS.Ss.wav
                         every effect on its own, at its final level
  timeline.json          every piece: file, role, start, end, volume (linear gain for Edits), why
  README.txt             what is what
Then build the Edits project from timeline.json (SKILL.md, "Into Edits"; the Edits playbook has the MCP steps).
"""
import json
import os
import re
import shutil
import sys
import time

from analyzer.analyze import ROOT
from editor.render import run_watched

EDITS = os.path.expanduser('~/Movies/Edits')
SLUG = {'gh-grid': 'green-squares', 'drive-repo': 'drive-to-github', 'push-loop': 'website-loop'}


def stamp(t):
    return f'{int(t // 60)}m{t % 60:04.1f}s'


def srt_time(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def write_srt(plan, path):
    caps = [c for c in plan['captions'] if c['end'] > c['start']]
    with open(path, 'w', encoding='utf-8') as fh:
        for i, c in enumerate(caps, 1):
            text = c['text'].replace('⁠', '')            # the word joiner that stops a hyphen wrapping
            fh.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{text}\n\n")
    return len(caps)


def slug(g):
    if g.get('label'):
        s = g['label']
    elif g.get('kind') == 'doc' and g.get('props', {}).get('src'):
        s = os.path.splitext(os.path.basename(g['props']['src']))[0].replace('band-', '') + '-strip'
    else:
        s = SLUG.get(g.get('kind'), g.get('kind', 'graphic'))
        if g.get('props', {}).get('mode'):
            s += '-' + g['props']['mode']
    if g.get('optional') or g.get('props', {}).get('optional'):   # the critic doubted it; Riz decides (taste log 39)
        s += '-optional'
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def render(plan_path, out, layers, codec, start=None, seconds=None):
    t = time.time()
    flags = [f'--layers={layers}', f'--codec={codec}']
    if seconds is not None:
        flags += [f'--from={start:.3f}', f'--seconds={seconds:.3f}']
    run_watched(['node', 'render.mjs', plan_path, out, *flags], os.path.join(ROOT, 'engine', 'renderer'))
    print(f'-> {os.path.basename(out)} ({os.path.getsize(out) / 1e6:.0f} MB, {time.time() - t:.0f}s)', flush=True)


def export(plan_path, only=None):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    work = os.path.join(shoot, 'work')
    # A shoot is shoots/<id>/ (what Riz opens: ABOUT.md and the hand-over shortcut) with everything the engine
    # reads and writes in shoots/<id>/working-files/ (7 Dec 2026). Older shoots without it still work.
    top = os.path.dirname(shoot) if os.path.basename(shoot) == 'working-files' else shoot
    folder = os.path.join(EDITS, f"{os.path.basename(top)}-{name}")
    os.makedirs(os.path.join(folder, 'graphics'), exist_ok=True)
    os.makedirs(os.path.join(folder, 'sfx'), exist_ok=True)
    link = os.path.join(top, f'Edits hand-over - {name}')
    if os.path.islink(link):
        os.remove(link)
    if not os.path.exists(link):
        os.symlink(folder, link)
    else:
        print(f'note: {os.path.relpath(link, ROOT)} is an old export folder; the new one is {folder}')
    want = lambda k: not only or k in only
    files = [x['file'] for x in plan['audio']['sfx']] + ([plan['audio']['music']['file']] if plan['audio']['music'] else [])
    for f in set(files):                                   # the renderer reads audio from the shoot's work folder
        shutil.copy2(os.path.join(ROOT, f), os.path.join(work, os.path.basename(f)))

    # no final.mp4: Riz finishes in Edits and exports the video himself (4 Dec 2026)
    duration = plan['segments'][-1]['out_end'] if plan.get('segments') else None
    items = []

    # the main track: Riz full-frame all the way. A split graphic shrinks him into a window; that lives in the
    # graphic's own segment clip, so deleting the clip in Edits leaves him full-frame, never a window over nothing.
    clean_plan = os.path.join(work, f'plan-{name}-clean.json')
    json.dump({**plan, 'graphics': [g for g in plan.get('graphics', []) if not g.get('props', {}).get('split')]},
              open(clean_plan, 'w'))
    if want('video'):
        render(clean_plan, os.path.join(folder, 'video-clean.mp4'), 'video,voice', 'h264')
    items.append({'file': 'video-clean.mp4', 'role': 'main', 'start': 0, 'end': duration, 'volume': 1,
                  'why': 'Riz full-frame with the zooms and his voice'})

    pieces = [dict(g, _kind='graphic') for g in plan.get('graphics', [])]
    pieces += [dict(u, dur=u['hold_s'], kind='popup', _kind='popup') for u in plan.get('popups', [])]
    if plan.get('title'):
        t = plan['title']
        pieces.append(dict(at=t.get('start', 0), dur=t['hold_s'], kind='title', label='title', _kind='title'))
    for i, g in enumerate(sorted(pieces, key=lambda g: g['at']), 1):
        split = bool(g.get('props', {}).get('split'))
        fname = f"graphics/{i:02d}-{slug(g)}-at-{stamp(g['at'])}.{'mp4' if split else 'mov'}"
        if want('graphics'):
            render(os.path.abspath(plan_path), os.path.join(folder, fname), 'video,graphics' if split else 'graphics',
                   'h264' if split else 'prores', g['at'], g['dur'])
        items.append({'file': fname, 'role': 'segment' if split else 'overlay', 'start': round(g['at'], 3),
                      'end': round(g['at'] + g['dur'], 3), 'volume': 0, 'why': g.get('why', g['kind'])})

    if plan['captions'] and not plan.get('captions_off'):
        n_caps = write_srt(plan, os.path.join(folder, 'captions.srt'))
        if want('captions'):
            render(os.path.abspath(plan_path), os.path.join(folder, 'captions.mov'), 'captions', 'prores')
        items.append({'file': 'captions.mov', 'role': 'captions', 'start': 0, 'end': duration, 'volume': 0,
                      'why': f'{n_caps} styled captions; text in captions.srt'})

    if plan['audio']['music']:
        if want('music'):
            render(os.path.abspath(plan_path), os.path.join(folder, 'music.wav'), 'music', 'wav')
        items.append({'file': 'music.wav', 'role': 'music', 'start': 0, 'end': duration, 'volume': 1,
                      'why': f"{plan['audio']['music'].get('track', 'music')} bed, ducking and fades inside"})

    for i, s in enumerate(sorted(plan['audio']['sfx'], key=lambda s: s.get('start', s['at'])), 1):
        start = s.get('start', s['at'])
        src = os.path.join(ROOT, s['file'])
        fname = f"sfx/{i:02d}-{s.get('sound', 'sfx')}-at-{stamp(start)}{os.path.splitext(src)[1]}"
        shutil.copy2(src, os.path.join(folder, fname))
        items.append({'file': fname, 'role': 'sfx', 'start': round(start, 3), 'volume': round(10 ** (s.get('db', 0) / 20), 4),
                      'db': s.get('db'), 'why': s.get('why', '')})

    manifest = {'shoot': plan['shoot'], 'name': name, 'aspect': plan.get('aspect') or f"{plan['format']['width']}x{plan['format']['height']}", 'fps': 30, 'duration': duration,
                'folder': folder, 'items': items}
    json.dump(manifest, open(os.path.join(folder, 'timeline.json'), 'w'), indent=1)
    with open(os.path.join(folder, 'README.txt'), 'w') as fh:
        fh.write(readme(manifest))
    for old in ('graphics.mov', 'voice.wav', 'sfx.wav', 'cues.csv'):     # left by the CapCut export, if any
        if os.path.exists(os.path.join(folder, old)):
            print(f'note: {old} is from the old CapCut export')
    print(f"export: {folder} ({sum(i['role'] in ('segment', 'overlay') for i in items)} graphics, "
          f"{sum(i['role'] == 'sfx' for i in items)} effects)")
    return folder


def readme(m):
    g = [i for i in m['items'] if i['role'] in ('segment', 'overlay')]
    lines = [f"{m['name']} ({m['aspect']}), for the Edits app. Claude builds the Edits project from timeline.json; this is what each piece is.",
             '',
             'video-clean.mp4   main track: you full-frame with the zooms and your voice, the whole length',
             'graphics/         one clip per graphic, placed at the time in its name:']
    lines += [f"  {os.path.basename(i['file'])}  ({'covers the picture: graphic + you in a window' if i['role'] == 'segment' else 'see-through overlay'})"
              for i in g]
    lines += ['captions.mov      the styled captions, see-through, full length (text and timings in captions.srt)',
              'music.wav         the music bed, full length, ducking under your voice already in it',
              'sfx/              each sound effect on its own, at the time in its name; its level is in timeline.json',
              '',
              'Delete a graphic clip and you are simply back to full frame underneath. Each clip starts and ends on full frame.']
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    o = next((a.split('=')[1].split(',') for a in sys.argv if a.startswith('--only=')), None)
    export(os.path.abspath(sys.argv[1]), o)
