"""RETIRED 3 Dec 2026 (Riz moved from CapCut to the Edits app; see editor.export). Kept for reference.
Raw timeline for CapCut: the WHOLE source, split at every cut the edit made, each piece named for what happened to it.

Drop every file into CapCut's timeline in name order and the full raw take plays back, split exactly where the edit
cut. CapCut shows each clip's file name on the timeline, so the names read as labels: delete the CUT pieces you
agree with, keep any you want back. (CapCut's own project format is closed, so this is the portable way.)

Usage:  .venv/bin/python -m editor.rawtimeline <plan.json> [--source=<original file>] [--min-cut=0.25]
Writes  <shoot>/export/<name>/raw-timeline/NNN_KEPT|CUT_<m>m<ss>s_<words>.mp4 and timeline.csv
The pieces are cut from --source (default: the shoot's raw original if there is exactly one, else the working
proxy), re-encoded so every split is frame-exact. Pieces shorter than --min-cut merge into their neighbour.
"""
import csv
import glob
import json
import os
import re
import subprocess
import sys

from analyzer.analyze import ROOT


def kept_intervals(plan):
    """The source ranges the edit plays, merged and in source order; a range played twice (a cold open) counts once."""
    iv = sorted((s['src_in'], s['src_out']) for s in plan['segments'] if s['kind'] == 'main' and s.get('src_out', 0) > s['src_in'])
    out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 0.02:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def words_between(words, a, b, limit=12):
    # by start time: the transcriber stretches a word's END across the pause after it, so a pause would otherwise be
    # labelled with the word before it ("CUT philosophy" on test-7)
    ws = [w['text'] for w in words if a - 0.05 <= w['start'] < b - 0.05]
    return ' '.join(ws[:limit]) + (' …' if len(ws) > limit else '')


def voiced_share(env, a, b, room):
    seg = env[int(a * 100):max(int(a * 100) + 1, int(b * 100))]
    return float((seg > room + 15).mean()) if len(seg) else 0.0


def slug(text, n=40):
    s = re.sub(r'[^A-Za-z0-9 ]+', '', text).strip().replace(' ', '-')
    return s[:n].rstrip('-') or 'silence'


def build(plan_path, source=None, min_cut=0.25):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    spk = json.load(open(os.path.join(shoot, 'speakers.json')))
    proxy = os.path.join(shoot, spk['source'])
    if source is None:
        raws = [f for f in glob.glob(os.path.join(shoot, 'raw', '*')) if f.lower().endswith(('.mp4', '.mov', '.m4v'))]
        source = raws[0] if len(raws) == 1 else proxy
    W = json.load(open(os.path.join(shoot, 'analysis', os.path.splitext(os.path.basename(spk['source']))[0] + '-words.json')))
    W = W['words'] if isinstance(W, dict) else W
    fixes = {round(float(k), 2): v for k, v in (spk.get('word_fixes') or {}).items()}
    W = [{**w, 'text': fixes.get(round(w['start'], 2), w['text'])} for w in W]
    W = [w for w in W if w['text'].strip()]
    for w in W:
        w['text'] = re.sub(r"^i('m|'ve|'d|'ll)?$", lambda m: 'I' + (m.group(1) or ''), w['text'])
    import numpy as np
    from editor.plan import audio_envelope
    env = audio_envelope(proxy)
    room = float(np.percentile(env, 10))
    total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', proxy],
                                 capture_output=True, text=True).stdout)
    cold = [(s['src_in'], s['src_out']) for s in plan['segments'] if s['kind'] == 'main'][:1]

    # pieces: kept and cut, covering 0..total with no gaps
    pieces, t = [], 0.0
    for a, b in kept_intervals(plan):
        if a > t:
            pieces.append(['CUT', t, a])
        pieces.append(['KEPT', a, b])
        t = b
    if t < total:
        pieces.append(['CUT', t, total])
    merged = []                                  # slivers merge into the piece before them
    for p in pieces:
        if merged and p[2] - p[1] < min_cut:
            merged[-1][2] = p[2]
        else:
            merged.append(p)
    pieces = merged

    out = os.path.join(shoot, 'export', name, 'raw-timeline')
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, '*.mp4')):
        os.remove(f)
    rows = []
    for i, (kind, a, b) in enumerate(pieces, 1):
        said = words_between(W, a, b)
        if kind == 'CUT':
            why = f'pause {b - a:.1f}s' if voiced_share(env, a, b, room) < 0.3 or not said else said
        else:
            why = said
        if kind == 'KEPT' and cold and a <= cold[0][0] < b and plan['segments'][0]['out_start'] == 0 and cold[0][0] > 5:
            why = '(also the cold open) ' + why
        fname = f"{i:03d}_{kind}_{int(a // 60)}m{int(a % 60):02d}s_{slug(why)}.mp4"
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', source, '-t', f'{b - a:.3f}',
                        '-map', '0:v:0', '-map', '0:a:0', '-c:v', 'hevc_videotoolbox', '-b:v', '45M', '-tag:v', 'hvc1',
                        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', os.path.join(out, fname)], check=True)
        rows.append({'n': i, 'status': kind, 'source_from': round(a, 2), 'source_to': round(b, 2),
                     'length_s': round(b - a, 2), 'what': why, 'file': fname})
        print(f"{i:03d} {kind:4s} {a:7.2f}-{b:7.2f}  {why[:70]}", flush=True)
    # labels.srt: one caption per piece, as long as the piece. The pieces fill the source end to end, so timeline time =
    # source time: imported as captions in CapCut, each label sits on its own track right above its clip.
    def ts(t):
        ms = int(round(t * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    with open(os.path.join(out, 'labels.srt'), 'w', encoding='utf-8') as fh:
        for r in rows:
            txt = r['what'] if len(r['what']) <= 48 else r['what'][:48].rsplit(' ', 1)[0] + ' …'   # whole words
            label = f"{r['n']:03d} {r['status']} · " + (txt if r['status'] == 'CUT' and txt.startswith('pause') else f'"{txt}"')
            fh.write(f"{r['n']}\n{ts(r['source_from'])} --> {ts(r['source_to'])}\n{label}\n\n")

    # where the edit's own moves land on these pieces: graphics (each rendered alone, transparent, with its sounds)
    # and framing changes, so the CapCut version can be rebuilt from the raw timeline
    def piece_at(src):
        return next((r for r in rows if r['source_from'] <= src < r['source_to']), rows[-1])
    def to_src(t_out):
        sg = next((s for s in plan['segments'] if s['kind'] == 'main' and s['out_start'] <= t_out < s['out_end']), None)
        return None if sg is None else sg['src_in'] + (t_out - sg['out_start']) * (sg.get('speed') or 1.0)
    moves = []
    for gi, g in enumerate(plan.get('graphics', []), 1):
        src = to_src(g['at'])
        if src is None:
            continue
        pc = piece_at(src)
        gname = f"graphic-{gi}_{g['kind']}_place-on-{pc['n']:03d}-at-{src - pc['source_from']:.1f}s.mov"
        subprocess.run(['node', 'render.mjs', os.path.abspath(plan_path), os.path.join(out, gname), '--layers=graphics,sfx',
                        '--codec=prores', f"--from={g['at']:.3f}", f"--seconds={g['dur']:.3f}"],
                       cwd=os.path.join(ROOT, 'engine', 'renderer'), check=True, capture_output=True)
        moves.append({'what': f"graphic {gi} ({g['kind']}) + its sounds", 'piece': pc['n'],
                      'at_in_piece_s': round(src - pc['source_from'], 2), 'length_s': round(g['dur'], 2), 'file': gname})
        print(f'-> {gname}', flush=True)
    for sg in plan['segments']:
        if sg['kind'] != 'main' or (abs((sg.get('zoom') or 1) - 1) < 0.01 and not sg.get('push')):
            continue
        pc = piece_at(sg['src_in'] + 0.01)
        moves.append({'what': f"framing {sg['zoom']:.2f}x" + (f" with a slow push +{sg['push']:.0%}" if sg.get('push') else ''),
                      'piece': pc['n'], 'at_in_piece_s': round(sg['src_in'] - pc['source_from'], 2),
                      'length_s': round(sg['src_out'] - sg['src_in'], 2), 'file': ''})
    if moves:
        with open(os.path.join(out, 'moves.csv'), 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(moves[0]))
            w.writeheader()
            w.writerows(moves)

    with open(os.path.join(out, 'timeline.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, 'README.txt'), 'w') as fh:
        fh.write(f"""Raw timeline for the "{name}" edit: the whole source, split at every cut.

In CapCut: select every .mp4 here, drag them onto the main track together (they keep name order), and the full raw
take plays back, split exactly where the edit cut. Each clip's name is its label:
  KEPT = in the edit          CUT = taken out (a pause, a restart, or a section)
To SEE the labels on the timeline: import labels.srt as captions (Text > Local captions). Each label sits on its own
track right above its clip, exactly as long as it. Delete that caption track when you're done.
Delete the CUT clips you agree with; keep any you want back. timeline.csv lists every piece with the words in it.
The edit's own moves are in moves.csv: each graphic is a transparent .mov here, with its sounds inside, named for the
piece and the second to place it at; framing changes (punch-ins) are listed against their pieces.
Cut from: {os.path.basename(source)} (frame-exact re-encode, HEVC).
Note: the edit itself may reorder (a cold open plays a later KEPT line first); this timeline is in recording order.
""")
    kept = sum(r['length_s'] for r in rows if r['status'] == 'KEPT')
    print(f"raw timeline: {len(rows)} pieces ({sum(1 for r in rows if r['status'] == 'CUT')} cut), "
          f"{kept:.0f}s kept of {total:.0f}s -> {os.path.relpath(out, ROOT)}")
    return out


if __name__ == '__main__':
    arg = lambda k, d: next((a.split('=', 1)[1] for a in sys.argv if a.startswith(f'--{k}=')), d)
    build(os.path.abspath(sys.argv[1]), arg('source', None), float(arg('min-cut', 0.25)))
