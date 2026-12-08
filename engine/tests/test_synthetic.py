"""Check the analyzer against the synthetic reel whose edit is known exactly.

Run:  .venv/bin/python engine/tests/make_fixture.py && .venv/bin/python -m analyzer.analyze engine/tests/fixtures/synthetic.mp4 --force
      .venv/bin/python engine/tests/test_synthetic.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
truth = json.load(open(os.path.join(ROOT, 'engine/tests/fixtures/synthetic.truth.json')))
a = json.load(open(os.path.join(ROOT, 'engine/analysis-out/synthetic/synthetic.json')))
s, cap = a['summary'], a['captions']
checks = []


def check(name, ok, got):
    checks.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name.ljust(34), got)


cuts = a['cuts']
check('cut count', len(cuts) == len(truth['cuts']), cuts)
check('cut times within 1 frame', len(cuts) == len(truth['cuts']) and all(abs(x - y) <= 1 / 30 + 1e-6 for x, y in zip(cuts, truth['cuts'])), cuts)
got_types = [sh['cut_in']['type'] for sh in a['shots'][1:]]
check('cut types', got_types == truth['cut_types'], got_types)
check('pan detected', a['shots'][truth['pan_shot_index']]['motion']['kind'] == 'pan/tracking'
      if len(a['shots']) > truth['pan_shot_index'] else False, [sh['motion']['kind'] for sh in a['shots']])
check('caption band', cap.get('band') == truth['caption_band'], cap.get('band'))
check('caption case', cap.get('case') == truth['caption_case'], cap.get('case'))
check('words per caption', cap.get('words_per_caption_median') == truth['caption_words'], cap.get('words_per_caption_median'))
hc = cap.get('highlight_colour')
near = lambda h, t: h and all(abs(int(h[i:i + 2], 16) - int(t[i:i + 2], 16)) <= 48 for i in (1, 3, 5))
check('highlight colour ~ yellow', bool(near(hc, truth['highlight_colour_near'])), hc)
check('title card found', any(o['text'] == truth['title_card'] for o in cap['overlays']), [o['text'] for o in cap['overlays']])
t = s['tempo_bpm'] or 0
check('tempo ~120 (or half/double)', any(abs(t - m) < 6 for m in (60, 120, 240)), t)
check('cuts on beat', (s['cuts_on_beat_share'] or 0) >= 0.8, s['cuts_on_beat_share'])
words = json.load(open(os.path.join(ROOT, 'engine/analysis-out/synthetic/synthetic-words.json')))
said = ' '.join(w['text'] for w in words).lower()
hits = sum(w in said for w in truth['spoken_words'].lower().split())
check('transcript', hits / len(truth['spoken_words'].split()) > 0.8, f'{hits}/{len(truth["spoken_words"].split())} words')
check('captions follow speech', (s['captions_follow_speech'] or 0) > 0.8, s['captions_follow_speech'])
print(f'\n{sum(checks)}/{len(checks)} passed')
sys.exit(0 if all(checks) else 1)
