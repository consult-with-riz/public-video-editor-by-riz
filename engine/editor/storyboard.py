"""A storyboard of an edit plan, for approval before anything renders: every kept beat with a frame, its captions and
why it is kept, everything that was cut and why, and how the plan compares with the recipe.

Usage:  .venv/bin/python -m editor.storyboard <shoot dir>/plan-<platform>.json [--open]
Writes  <shoot dir>/storyboard-<platform>.html (local only: it shows your footage)
"""
import html
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

from analyzer import media
from analyzer.analyze import ROOT

SPEAKER = {'R': 'You', 'G': 'Guest'}


def tc(s):
    return f'{int(s // 60)}:{s % 60:04.1f}'


def thumb(src, t, crop, info, out):
    """One frame at time t, cropped to the output format."""
    w = 270
    h = int(round(w * info['height'] / info['width']))
    f = media.frame_at(src, t, w, h)
    if f is None:
        return
    k = w / info['width']
    Image.fromarray(f[int(crop['y'] * k):int((crop['y'] + crop['h']) * k), int(crop['x'] * k):int((crop['x'] + crop['w']) * k)]).save(out, quality=82)


def check_rows(p):
    segs, caps = p['segments'], p['captions']
    cuts = len(segs) - 1
    words = [len(c['text'].split()) for c in caps]
    durs = [c['end'] - c['start'] for c in caps]
    tg = p['recipe']['targets']
    L = p['recipe']['length_s']
    rows = [
        ('Length', f"{p['duration']:.0f}s", f"sweet spot {L['sweet'][0]}–{L['sweet'][1]}s, max {L['max']}s",
         L['min'] <= p['duration'] <= L['max']),
        ('Cuts per 10s', f"{10 * cuts / p['duration']:.2f}", f"{tg['cuts_per_10s']['min']:g}–{tg['cuts_per_10s']['max']:g}",
         10 * cuts / p['duration'] <= tg['cuts_per_10s']['max'] + 0.3),
        ('Words per caption', f"{np.median(words):g}", f"{tg['caption_words_median']['min']:g}–{tg['caption_words_median']['max']:g}",
         tg['caption_words_median']['min'] - 1 <= np.median(words) <= tg['caption_words_median']['max'] + 1),
        ('Seconds per caption', f"{np.median(durs):.1f}", f"{tg['caption_duration_median_s']['min']:g}–{tg['caption_duration_median_s']['max']:g}",
         np.median(durs) >= tg['caption_duration_median_s']['min'] - 0.2),
        ('Punch-ins', f"{sum(s['zoom'] > 1 for s in segs)}", 'none (the references never punch in)' if tg['punch_in_share']['max'] == 0 else f"up to {tg['punch_in_share']['max']:.0%} of cuts",
         True),
    ]
    return rows


def build(plan_path, open_it=False):
    p = json.load(open(plan_path))
    shoot = os.path.join(ROOT, p['shoot'])
    src = os.path.join(shoot, p['source'])
    tdir = os.path.join(shoot, f"storyboard-{p['platform']}")
    os.makedirs(tdir, exist_ok=True)
    ratio = p['crop']['w'] / p['crop']['h']

    beats = []
    for i, s in enumerate(p['segments'], 1):
        img = f'{i:02d}.jpg'
        thumb(src, (s['src_in'] + s['src_out']) / 2, p['crop'], p['source_info'], os.path.join(tdir, img))
        caps = [c for c in p['captions'] if s['out_start'] - 0.05 <= c['start'] < s['out_end'] - 0.05]
        lines = ''.join(f"<div class='cap {c['speaker']}'><span class='who'>{SPEAKER.get(c['speaker'], c['speaker'])}</span>"
                        f"{'– ' if c['new_turn'] else ''}{html.escape(c['text'])}</div>" for c in caps)
        zoom = f"<span class='tag'>punch-in {s['zoom']:.2f}×</span>" if s['zoom'] > 1 else ''
        pops = [u for u in p.get('popups', []) if s['out_start'] - 0.05 <= u['at'] < s['out_end'] - 0.05]
        zoom += ''.join(f"<span class='tag pop'>{html.escape(u.get('content') or (u.get('title', '') + ' · ' + u.get('subtitle', '')))} at {tc(u['at'])}</span>" for u in pops)
        beats.append(f"""<section class='beat'><img src='storyboard-{p['platform']}/{img}' style='aspect-ratio:{ratio}'>
          <div class='body'><div class='head'><b>{i}. {html.escape(s['note'])}</b>{zoom}</div>
          <div class='times'>in the reel {tc(s['out_start'])}–{tc(s['out_end'])} · from your footage {tc(s['src_in'])}–{tc(s['src_out'])}</div>
          {lines}</div></section>""")

    removed = ''.join(f"<li><span class='times'>{tc(a)}–{tc(b)}</span> {html.escape(why)}</li>" for a, b, why in p['removed'])
    checks = ''.join(f"<tr><td>{k}</td><td>{v}</td><td>{t}</td><td>{'✓' if ok else '⚠'}</td></tr>" for k, v, t, ok in check_rows(p))
    title = ' / '.join(p['title']['lines']) if p.get('title') else 'none'
    m = p['audio']['music']
    music = (f"“{m['track'].replace('-', ' ').title()}” ({m['tempo_bpm']} bpm, Mixkit), {m['db_under_voice']} dB under the voice, ducks while anyone talks. "
             f"A voice-only version is exported too.") if m else 'None'
    sfx = p['audio']['sfx']
    music += f" {len(sfx)} sound effects ({sum(x['why'] != 'cut' for x in sfx)} on pop-ups, {sum(x['why'] == 'cut' for x in sfx)} on cuts)."
    sample = os.path.join(shoot, 'out', f"{p['platform']}-sample.mp4")
    sample_html = (f"<h2>Style sample (first 14s)</h2><video src='out/{p['platform']}-sample.mp4' controls playsinline "
                   f"style='max-width:320px;width:100%;border-radius:12px;background:#000'></video>") if os.path.exists(sample) else ''
    page = f"""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Storyboard {p['platform']}</title><style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1f;--muted:#6b6b70;--line:#e3e1dc;--you:#2f6fdf;--guest:#b4691f}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151517;--card:#1f1f22;--ink:#ececef;--muted:#9a9aa2;--line:#2e2e33;--you:#7aa7ff;--guest:#e0a35e}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,system-ui,sans-serif}}
main{{max-width:980px;margin:0 auto;padding:24px 16px 64px}} h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:17px;margin:28px 0 10px}}
.sub{{color:var(--muted)}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:14px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}} .card b{{display:block;font-size:12px;color:var(--muted);font-weight:600}}
.beat{{display:flex;gap:14px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;margin:10px 0}}
.beat img{{width:150px;border-radius:8px;object-fit:cover;flex:none;background:#000}} .body{{flex:1;min-width:0}}
.head{{display:flex;gap:8px;align-items:center;flex-wrap:wrap}} .tag{{font-size:12px;border:1px solid var(--line);border-radius:20px;padding:1px 8px;color:var(--muted)}}
.times{{color:var(--muted);font-size:12.5px;margin:2px 0 8px}} .cap{{padding:2px 0}} .who{{display:inline-block;width:46px;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em}}
.tag.pop{{border-color:var(--guest);color:var(--ink)}} .cap.R .who{{color:var(--you)}} .cap.G .who{{color:var(--guest)}}
table{{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
td{{padding:7px 10px;border-top:1px solid var(--line)}} tr:first-child td{{border-top:0}} ul{{padding-left:18px}} li{{margin:4px 0}}
@media (max-width:560px){{.beat{{flex-direction:column}} .beat img{{width:100%;max-width:260px}}}}
</style></head><body><main>
<h1>Storyboard: {html.escape(p['subcategory'])} for {p['platform'].title()}</h1>
<div class='sub'>{p['format']['width']}×{p['format']['height']} ({p['format']['aspect']}) · {p['duration']:.0f}s · {len(p['segments'])} beats · {len(p['captions'])} captions · built from {html.escape(p['recipe']['basis'])}</div>
<div class='grid'>
 <div class='card'><b>Title card</b>{html.escape(title)}</div>
 <div class='card'><b>Captions</b>{p['style']['caption_case']}, {p['style']['caption_band']} third, {p['style']['captions']['style']} style; a dash marks each new speaker</div>
 <div class='card'><b>Music and sound</b>{html.escape(music)}</div>
 <div class='card'><b>Audio</b>levelled to {p['audio']['loudness_lufs']} LUFS</div>
</div>
{sample_html}<h2>The reel, beat by beat</h2>{''.join(beats)}
<h2>Cut from your footage</h2><ul>{removed}</ul>
<h2>Against the recipe</h2><table>{checks}</table>
<p class='sub'>Reply in chat: "approve", or changes like "use take 1 of the bit", "keep the target-market answer", "end on the outro".</p>
</main></body></html>"""
    out = os.path.join(shoot, f"storyboard-{p['platform']}.html")
    with open(out, 'w') as fh:
        fh.write(page)
    if open_it:
        subprocess.run(['open', out])
    return out


if __name__ == '__main__':
    print(build(os.path.abspath(sys.argv[1]), '--open' in sys.argv))
