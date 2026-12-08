"""Measure a reel's edit and write its analysis.

Usage (from the repo root, with the project's Python):
  .venv/bin/python -m analyzer.analyze references/library/talking-head/hot-take        every reel in that subcategory's refs/
  .venv/bin/python -m analyzer.analyze path/to/reel.mp4 [--out DIR]        one reel anywhere
  add --force to re-analyse reels that already have an analysis (the OCR cache is still reused: the caption rules
  run fresh on it); add --reocr to also read the on-screen text from the video again

For each reel it writes, next to refs/ in analysis/:
  <name>.json          every measurement (the input for the subcategory fingerprint)
  <name>-shots.jpg     one frame per shot, labelled with time, length, cut type and camera motion
  <name>-captions.jpg  the on-screen text up close (font, weight, stroke, highlight colours)
  <name>-rhythm.png    timeline of cuts, beats, speech and captions
  <name>-words.json    the transcript with word timings
  <name>-ocr.json      every text line OCR read (cache: caption logic re-runs without reading the video)
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

from . import audio, captions, colour, intensity, media, sheets, shots

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo root (code lives in engine/)
VIDEO_EXT = ('.mp4', '.mov', '.m4v', '.webm')


def transcribe(wav):
    r = subprocess.run([sys.executable, '-m', 'analyzer.transcribe', wav], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print('  transcription failed:', r.stderr.strip().splitlines()[-1:] or '?', file=sys.stderr)
        return []
    return json.loads(r.stdout or '[]')


def structure(info, sh, cap, aud, path):
    d = info['duration']
    lens = np.array([s['length'] for s in sh['shots']])
    cuts = sh['cuts']
    q = []
    for k in range(4):
        a, b = d * k / 4, d * (k + 1) / 4
        sel = [s['length'] for s in sh['shots'] if a <= s['start'] < b]
        q.append(round(float(np.mean(sel)), 2) if sel else None)
    first, last = media.frame_at(path, 0.05, 72, 128), media.frame_at(path, max(0, d - 0.1), 72, 128)
    loop = None
    if first is not None and last is not None:
        loop = round(1 - float(np.abs(first.astype(float) - last.astype(float)).mean()) / 255, 3)
    kinds = lambda key: {k: round(v / len(sh['shots']), 2) for k, v in
                         zip(*np.unique([key(s) for s in sh['shots']], return_counts=True))}
    return {
        'duration_s': round(d, 2), 'shot_count': len(sh['shots']),
        'shot_length': {'mean': round(float(lens.mean()), 2), 'median': round(float(np.median(lens)), 2),
                        'p10': round(float(np.percentile(lens, 10)), 2), 'p90': round(float(np.percentile(lens, 90)), 2),
                        'shortest': round(float(lens.min()), 2), 'longest': round(float(lens.max()), 2)},
        'cuts_per_10s': round(len(cuts) / d * 10, 2),
        'pacing_by_quarter_mean_shot_s': q,
        'hook': {'first_cut_at_s': cuts[0] if cuts else None,
                 'cuts_in_first_3s': sum(c < 3 for c in cuts),
                 'first_word_at_s': aud['speech'].get('first_word_at_s'),
                 'first_caption_at_s': cap.get('first_caption_at_s'),
                 'hook_words': aud['speech'].get('hook_words_first_3s')},
        'ending': {'last_shot_s': round(float(lens[-1]), 2), 'first_last_frame_similarity': loop},
        'cut_types': kinds(lambda s: s['cut_in']['type']) if len(sh['shots']) > 1 else {},
        'camera_motion': kinds(lambda s: s['motion']['kind']),
    }


def summary(st, cap, aud, col, words):
    """The flat set of numbers the fingerprint compares across reels."""
    ct, cm = st['cut_types'], st['camera_motion']
    n_cuts = max(1, st['shot_count'] - 1)
    cut_share = lambda k: round(round(ct.get(k, 0) * st['shot_count']) / n_cuts, 2)   # ct is rounded: back to a count first
    cap_words = set(w for t in cap.get('timeline', []) for w in captions._norm(t['text']).split())
    spoken = set() if aud['music'].get('verdict') == audio.SUNG else set(captions._norm(' '.join(w['text'] for w in words)).split())
    out = {
        'duration_s': st['duration_s'], 'shot_count': st['shot_count'],
        'shot_median_s': st['shot_length']['median'], 'shot_mean_s': st['shot_length']['mean'],
        'cuts_per_10s': st['cuts_per_10s'],
        'first_cut_at_s': st['hook']['first_cut_at_s'], 'cuts_in_first_3s': st['hook']['cuts_in_first_3s'],
        'jump_cut_share': cut_share('jump-cut'), 'punch_in_share': round(cut_share('punch-in') + cut_share('punch-out'), 2),
        'new_shot_share': cut_share('new-shot'),
        'static_shot_share': cm.get('static', 0), 'handheld_shot_share': cm.get('handheld', 0),
        'moving_shot_share': round(cm.get('pan/tracking', 0) + cm.get('push-in', 0) + cm.get('pull-out', 0), 2),
        'speech_coverage': aud['speech'].get('coverage', 0), 'words_per_minute': aud['speech'].get('words_per_minute', 0),
        'first_word_at_s': aud['speech'].get('first_word_at_s'),
        'pauses_over_0_4s': aud['speech'].get('pauses_over_0_4s', 0),
        'audio_verdict': aud['music'].get('verdict'), 'tempo_bpm': aud['music'].get('tempo_bpm'),
        'cuts_on_beat_share': aud.get('cuts_on_beat', {}).get('share'),
        'cuts_on_beat_lift': aud.get('cuts_on_beat', {}).get('lift_over_chance'),
        'sound_hit_on_cut_share': aud.get('sound_hit_on_cut_share'),
        'loudness_lufs': aud.get('loudness', {}).get('integrated_lufs'),
        'caption_on_screen_share': cap.get('caption_on_screen_share', 0),
        'caption_words_median': cap.get('words_per_caption_median'),
        'caption_duration_median_s': cap.get('caption_duration_median_s'),
        'caption_band': cap.get('band'), 'caption_case': cap.get('case'),
        'caption_line_height_px': cap.get('line_height_px_at_1920'),
        'caption_highlight_colour': cap.get('highlight_colour'),
        'caption_highlight_word_share': cap.get('highlight_word_share'),
        'captions_follow_speech': round(len(cap_words & spoken) / len(cap_words), 2) if cap_words and spoken else None,
        'has_title_card': any(o['kind'] == 'title/card' for o in cap.get('overlays', [])),
        'brightness': col['overall'].get('brightness'), 'contrast': col['overall'].get('contrast'),
        'saturation': col['overall'].get('saturation'), 'warmth': col['overall'].get('warmth'),
        'shadows_p5': col['overall'].get('shadows_p5'),
    }
    out['intensity_score'], out['intensity_band'], _ = intensity.score(out)
    return out


def analyze_one(path, outdir, force=False, reocr=False):
    name = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(outdir, exist_ok=True)
    out_json = os.path.join(outdir, f'{name}.json')
    if not (force or reocr) and os.path.exists(out_json) and os.path.getmtime(out_json) > os.path.getmtime(path):
        print(f'{name}: up to date (use --force to redo)')
        return out_json
    t0 = time.time()
    info = media.probe(path)
    print(f"{name}: {info['width']}x{info['height']} {info['fps']:.2f}fps {info['duration']:.1f}s")
    sh, colour_samples = shots.analyze(path, info)
    print(f"  shots: {len(sh['shots'])} ({time.time() - t0:.0f}s)")
    col = colour.analyze(colour_samples, sh['shots'], shots.FPS)
    cap, crops = captions.analyze(path, info, os.path.join(outdir, f'{name}-ocr.json'), fresh=reocr)
    print(f"  captions: {cap['events']} events ({time.time() - t0:.0f}s)")
    words = []
    with tempfile.TemporaryDirectory() as tmp:
        aud = {'speech': audio.speech([], info['duration']), 'music': {'verdict': 'no audio track'}}
        if info['has_audio']:
            words = transcribe(media.extract_wav(path, os.path.join(tmp, 'a16.wav'), 16000))
            aud = audio.analyze(media.extract_wav(path, os.path.join(tmp, 'a22.wav'), 22050),
                                info['duration'], sh['cuts'], words)
            aud['loudness'] = media.loudness(path)
    print(f"  audio: {aud['music'].get('verdict')}, {len(words)} words ({time.time() - t0:.0f}s)")
    st = structure(info, sh, cap, aud, path)
    beats = aud['music'].get('beats', [])
    result = {'file': os.path.relpath(path, ROOT), 'analysed_at': time.strftime('%Y-%m-%d %H:%M'),
              'video': info, 'summary': summary(st, cap, aud, col, words), 'structure': st,
              'captions': cap, 'audio': {k: v for k, v in aud.items() if k != 'music'} |
              {'music': {k: v for k, v in aud['music'].items() if k != 'beats'}},
              'colour': col, 'shots': sh['shots'], 'cuts': sh['cuts'], 'beats': beats}
    with open(os.path.join(outdir, f'{name}-words.json'), 'w') as fh:
        json.dump(words, fh, indent=1)
    sheets.shot_sheet(path, info, sh['shots'], os.path.join(outdir, f'{name}-shots.jpg'))
    sheets.caption_sheet(crops, os.path.join(outdir, f'{name}-captions.jpg'))
    sheets.rhythm_strip(info['duration'], sh['cuts'], words, beats, cap.get('timeline', []),
                        os.path.join(outdir, f'{name}-rhythm.png'))
    with open(out_json, 'w') as fh:
        json.dump(result, fh, indent=1)
    print(f'  done in {time.time() - t0:.0f}s -> {os.path.relpath(out_json, ROOT)}')
    return out_json


def recaption(out_json):
    """Redo the caption step of an analysed reel from its saved OCR (seconds, not minutes), then its summary."""
    d = json.load(open(out_json))
    outdir, name = os.path.dirname(out_json), os.path.splitext(os.path.basename(out_json))[0]
    path = os.path.join(ROOT, d['file'])
    cap, crops = captions.analyze(path, d['video'], os.path.join(outdir, f'{name}-ocr.json'))
    words = json.load(open(os.path.join(outdir, f'{name}-words.json')))
    d['structure']['hook']['first_caption_at_s'] = cap.get('first_caption_at_s')
    d['captions'], d['summary'] = cap, summary(d['structure'], cap, d['audio'], d['colour'], words)
    sheets.caption_sheet(crops, os.path.join(outdir, f'{name}-captions.jpg'))
    sheets.rhythm_strip(d['video']['duration'], d['cuts'], words, d['beats'], cap.get('timeline', []),
                        os.path.join(outdir, f'{name}-rhythm.png'))
    with open(out_json, 'w') as fh:
        json.dump(d, fh, indent=1)
    return d['summary']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('targets', nargs='+')
    ap.add_argument('--out')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--reocr', action='store_true')
    a = ap.parse_args()
    for target in a.targets:
        target = os.path.abspath(target)
        if os.path.isdir(target):
            refs = os.path.join(target, 'refs')
            vids = sorted(os.path.join(refs, f) for f in os.listdir(refs) if f.lower().endswith(VIDEO_EXT)) \
                if os.path.isdir(refs) else []
            if not vids:
                print(f'{os.path.relpath(target, ROOT)}: no reels in refs/ yet')
            for v in vids:
                analyze_one(v, a.out or os.path.join(target, 'measured', 'analysis'), a.force, a.reocr)
        else:
            name = os.path.splitext(os.path.basename(target))[0]
            analyze_one(target, a.out or os.path.join(ROOT, 'engine', 'analysis-out', name), a.force, a.reocr)


if __name__ == '__main__':
    main()
