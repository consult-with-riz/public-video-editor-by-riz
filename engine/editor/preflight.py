"""Preflight: catch the bugs that used to surface only after a full render and a review, in seconds, before rendering.

Checks (each one is a bug that reached a review at least once; every new bug a review finds should become one here):
- captions: every word the plan keeps appears in the captions exactly once, in order (5 Nov: "When", "But" and
  "You" vanished from the captions after cuts while the audio kept them).
- cuts: no cut runs through a sound. A clean cut has quiet on at least one side of the cut point in the source;
  sound on both sides means a word's tail or onset is chopped (5 Nov: the /s/ of "experts" and the /f/ of "stuff"
  were clipped, and the script check heard the words anyway).
- audio: the mix built from the plan's stems meets the level rules (music under the voice, effects clear of the music,
  nothing over the voice). Seconds, not a render.

A cut that is chopped on purpose goes in the cut file's "accepted_cuts": [[source time, "why"]], and that time is
then skipped.
Usage:  .venv/bin/python -m editor.preflight <plan.json>     (also run by editor.plan and editor.render)
"""
import difflib
import json
import os
import subprocess
import sys

import numpy as np

from editor.scriptcheck import ROOT, norm, planned

SR = 16000
EDGE = 0.03     # seconds either side of a cut point that are measured
FAIL_DB = 11    # sound on BOTH sides of a cut, this far over the room tone: the cut runs through a sound (fails)
LISTEN_DB = 7   # quieter, but still sound on both sides: listen to it (warns)
# Calibrated 5 Nov on test-5: the /s/ of "experts" clipped at 33.96 measured 20 dB before / 12 dB after;
# the fixed cut at 34.19 measures 2 / 8 (quiet on one side). A clean cut has quiet on at least one side.


def _source_audio(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', str(SR),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def _db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) if len(x) else -120.0


def _tokens(text):
    return [n for n in (norm(t) for t in text.split()) if n]


def caption_check(plan):
    """Compare the captions with the kept words after the same transcript fixes prep made (speakers.json)."""
    from editor.plan import apply_fixes
    spk = json.load(open(os.path.join(ROOT, plan['shoot'], 'speakers.json')))
    wfix = {round(float(k), 2): v for k, v in (spk.get('word_fixes') or {}).items()}
    words, last_at = [], {}
    for w in planned(plan)[0]:        # a word smeared across a removed pause overlaps two ADJACENT ranges: count it once
        key = (round(w['src'], 2), w['n'])        # start AND word: two tokens can share a start ("the"/"tech", test-7)
        if key in last_at and abs(w['at'] - last_at[key]) < 2.0:
            continue                              # (a cold open that repeats a later line is two real occurrences)
        last_at[key] = w['at']
        words.append(w)
    text = ' '.join(wfix.get(round(w['src'], 2), w['text']) for w in words)
    want = _tokens(apply_fixes(text, spk.get('fixes', [])))
    got = _tokens(' '.join(c['text'] for c in plan['captions'] if c.get('kind') not in ('freeze', 'teaser')))
    issues = []
    sm = difflib.SequenceMatcher(a=want, b=got, autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal':
            continue
        miss, extra = want[a0:a1], got[b0:b1]
        ctx = ' '.join(want[max(0, a0 - 3):a0])
        if miss and extra and len(miss) == len(extra) and all(difflib.SequenceMatcher(a=m, b=e).ratio() > 0.6 for m, e in zip(miss, extra)):
            continue                                   # a spelling fix ("valley" for "value"), not a lost word
        if miss and extra and ''.join(miss) == ''.join(extra):
            continue                                   # the same letters, joined differently ("S &P" -> "S&P")
        if miss:
            issues.append(f"captions miss {' '.join(miss)!r} after '…{ctx}' (the audio keeps it)")
        if extra:
            issues.append(f"captions show {' '.join(extra)!r} after '…{ctx}' that the audio does not have (or shows it twice)")
    return issues


def cut_check(plan, accepted=()):
    """Returns (fails, warnings)."""
    shoot = os.path.join(ROOT, plan['shoot'])
    y = _source_audio(os.path.join(shoot, plan['source']))
    room = float(np.percentile([_db(y[i:i + 160]) for i in range(0, len(y) - 160, 160)], 10))
    main = [s for s in plan['segments'] if s.get('kind') != 'freeze']
    fails, warns = [], []

    def level(t0, t1):
        return _db(y[max(0, int(t0 * SR)):min(len(y), int(t1 * SR))]) - room

    for i, s in enumerate(main):
        prev, nxt = (main[i - 1] if i else None), (main[i + 1] if i + 1 < len(main) else None)
        points = []
        if prev is not None and abs(prev['src_out'] - s['src_in']) >= 0.02:    # contiguous: one continuous take, no cut
            points.append(('in', s['src_in'], s['out_start']))
        if nxt is not None and abs(nxt['src_in'] - s['src_out']) >= 0.02:      # the last range ends on the landing
            points.append(('out', s['src_out'], s['out_end']))
        if s.get('volume', 1.0) < 0.5:   # a shot at background level under the music: a chop there is masked
            points = []
        for kind, t, at in points:
            if any(abs(t - float(a[0])) < 0.05 for a in accepted):
                continue
            both = min(level(t - EDGE, t), level(t, t + EDGE))
            what = 'goes out through' if kind == 'out' else 'comes in on'
            msg = (f"cut at source {t:.2f}s (output {at:.2f}s) {what} a sound: {both:.0f} dB over room on both sides. "
                   "Move it to quiet, or list it in accepted_cuts")
            if both >= FAIL_DB:
                fails.append(msg)
            elif both >= LISTEN_DB:
                warns.append(msg.replace('Move it to quiet, or list it in accepted_cuts', 'listen to it'))
    return fails, warns


def check(plan_path):
    """Returns (fails, warnings)."""
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    cut_path = os.path.join(shoot, plan.get('cut', ''))
    cut = json.load(open(cut_path)) if os.path.isfile(cut_path) else {}
    fails = caption_check(plan) if plan['audio'].get('speech') else []
    n_cut, n_plan = len(cut.get('graphics', [])), len([g for g in plan.get('graphics', []) if not g.get('full')])
    if n_plan < n_cut:                 # a graphic anchored to a moment no longer in the cut is silently dropped (test-6)
        fails.append(f'{n_cut - n_plan} graphic(s) in the cut are missing from the plan: is each one\'s "at" inside a kept range?')
    f, warns = cut_check(plan, cut.get('accepted_cuts', []))
    # the mix levels (music under the voice, each effect clear of the music, nothing over the voice) are measured
    # from the plan's own stems: no render needed (5 Nov: a loud track masked words, found only after a full render)
    from editor.audioqa import check as audio_check
    a_fails = audio_check(plan_path, transcribe_words=False, render_checks=False)[0]
    return fails + f + [f'audio: {x}' for x in a_fails], warns


def report(plan_path):
    fails, warns = check(plan_path)
    for x in fails:
        print('PREFLIGHT FAIL:', x)
    for x in warns:
        print('PREFLIGHT LISTEN:', x)
    print(f"preflight: {'pass' if not fails else f'{len(fails)} failure(s)'}" + (f", {len(warns)} to listen to" if warns else ''))
    return fails


if __name__ == '__main__':
    sys.exit(1 if report(os.path.abspath(sys.argv[1])) else 0)
