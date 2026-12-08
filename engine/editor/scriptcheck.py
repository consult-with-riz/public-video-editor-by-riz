"""Script check: every word the plan means to keep must be heard in the render.

The render is transcribed (no voice-activity filter) and aligned with the words the plan keeps (the source words
inside every kept range, in output order). A planned word that is missing, or heard as a different word, fails
the edit with its output time. Run inside editor.qa; also: python -m editor.scriptcheck <plan.json>.
Whisper's spelling of names wobbles ("Bolt"/"bold"), so near-matches (same sound class) count as heard.
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo root (code lives in engine/)
NUMBERS = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10'}
SIMILAR = [{'bolt', 'bold', 'bol', 'volt', 'bolts'}, {'cheque', 'check'}, {'labour', 'labor'}, {'shitting', 'shedding'}]


def run_timed(cmd, timeout=180, tries=2, **kw):
    """A transcriber run that can't hang QA: killed after `timeout` seconds and retried (5 Nov: one sat for 15 minutes
    on a 44s file that transcribes in 13s)."""
    for attempt in range(1, tries + 1):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
        except subprocess.TimeoutExpired:
            print(f'transcriber timed out after {timeout}s, attempt {attempt}/{tries}', flush=True)
    raise SystemExit(f'transcriber timed out {tries} times')


def norm(t):
    t = t.lower().replace('***', 'uck').replace('**', 'uc').replace('*', 'u')      # the transcriber censors swears
    return re.sub(r"[^a-z0-9]", '', t)


def same(a, b):
    a, b = NUMBERS.get(a, a), NUMBERS.get(b, b)
    return a == b or any(a in s and b in s for s in SIMILAR) or (len(a) > 4 and difflib.SequenceMatcher(a=a, b=b).ratio() > 0.8)


def planned(plan):
    shoot = os.path.join(ROOT, plan['shoot'])
    src = json.load(open(os.path.join(shoot, 'speakers.json')))['source']
    p = os.path.join(shoot, 'analysis', os.path.splitext(os.path.basename(src))[0] + '-words.json')
    W = json.load(open(p))
    W = W['words'] if isinstance(W, dict) else W
    # tokens prep found are not words (a click, a breath, a word the transcriber invented): fixed to "" in speakers.json
    gone = {round(float(k), 2) for k, v in (json.load(open(os.path.join(shoot, 'speakers.json'))).get('word_fixes') or {}).items()
            if not v.strip()}
    W = [w for w in W if round(w['start'], 2) not in gone]
    out, dropped = [], []
    main = [sg for sg in plan['segments'] if sg['kind'] != 'freeze']
    for p0, p1 in zip(main, main[1:]):          # a word lost in a small gap between consecutive ranges, mid-sentence
        if min(p0.get('volume', 1.0), p1.get('volume', 1.0)) < 0.5:
            continue
        if 0 < p1['src_in'] - p0['src_out'] < 1.0:
            for w in W:
                if p0['src_out'] - 0.02 <= w['start'] and w['end'] <= p1['src_in'] + 0.02 and norm(w['text']):
                    dropped.append(f"\"{w['text']}\" (source {w['start']:.2f}s) falls in the gap between two ranges")
    for sg in plan['segments']:
        if sg['kind'] == 'freeze' or sg.get('volume', 1.0) < 0.5:   # background level: ambience, not lines
            continue
        sp = sg.get('speed') or 1.0
        for w in W:
            if w['end'] > sg['src_in'] + 0.03 and w['start'] < sg['src_out'] - 0.03:     # any overlap with the range
                out.append({'text': w['text'], 'src': w['start'], 'n': norm(w['text']), 'at': round(sg['out_start'] + max(0, w['start'] - sg['src_in']) / sp, 2),
                            'clipped': w['start'] < sg['src_in'] - 0.03 or min(w['end'], w['start'] + 0.6) > sg['src_out'] + 0.05})
    return [w for w in out if w['n']], dropped


def heard(video):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, 'a.wav')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-map', '0:a:0', '-ac', '1', '-ar', '16000', wav], check=True)
        code = ("import json,sys\nfrom faster_whisper import WhisperModel\nm=WhisperModel('small.en',compute_type='int8')\n"
                "s,_=m.transcribe(sys.argv[1],vad_filter=False,word_timestamps=True,condition_on_previous_text=False)\n"
                "print(json.dumps([[w.word,w.start] for x in s for w in x.words]))")
        out = run_timed([sys.executable, '-c', code, wav], cwd=ROOT).stdout
    return [(norm(t), s) for t, s in json.loads(out) if norm(t)]


def heard_window(path, start, dur):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, 'w.wav')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{max(0, start):.2f}', '-t', f'{dur:.2f}', '-i', path,
                        '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-af', 'apad=pad_dur=1', wav], check=True)   # a word at the very end of a file is misheard without a tail
        code = ("import json,sys\nfrom faster_whisper import WhisperModel\nm=WhisperModel('small.en',compute_type='int8')\n"
                "s,_=m.transcribe(sys.argv[1],vad_filter=False,word_timestamps=True,condition_on_previous_text=False)\n"
                "print(json.dumps([[w.word,w.start] for x in s for w in x.words]))")
        out = run_timed([sys.executable, '-c', code, wav], cwd=ROOT).stdout
    return [(norm(t), s_) for t, s_ in json.loads(out or '[]') if norm(t)]


def check(plan_path):
    plan = json.load(open(plan_path))
    shoot = os.path.join(ROOT, plan['shoot'])
    video = os.path.join(shoot, 'out', f"{plan.get('name', plan['platform'])}.mp4")
    if not plan['audio']['speech']:
        return [], ['no speech planned: script check skipped']
    (want, dropped), got = planned(plan), heard(video)
    cut_path = os.path.join(shoot, f"cut-{plan.get('name', plan['platform'])}.json")
    quiet_lines = json.load(open(cut_path)).get('quiet_lines', []) if os.path.exists(cut_path) else []
    plan_segs = [sg for sg in plan['segments'] if sg['kind'] != 'freeze']
    def declared_quiet(w):                     # a deliberately quiet line (a whispered aside), carried by the captions
        for a0, b0, why in quiet_lines:
            for sg in plan_segs:
                if a0 <= sg['src_in'] <= b0 and sg['out_start'] - 0.05 <= w['at'] <= sg['out_end'] + 0.05:
                    return True
        return False
    notes_q = [f'quiet line kept on purpose: {a0}-{b0}s, {why}' for a0, b0, why in quiet_lines]
    accepted = json.load(open(cut_path)).get('accepted_mishearings', []) if os.path.exists(cut_path) else []
    notes_q += [f'accepted: "{k}", {why}' for k, why in accepted]
    keep_idx = [i for i, w in enumerate(want) if not declared_quiet(w)]
    want = [want[i] for i in keep_idx]
    a, b = [w['n'] for w in want], [g[0] for g in got]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    fails = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            continue
        miss = [want[i] for i in range(i1, i2)]
        alt = b[j1:j2]
        for k, w in enumerate(miss):
            if k < len(alt) and same(w['n'], alt[k]):
                continue
            fails.append(f"\"{w['text']}\" at {w['at']:.2f}s {'heard as \"' + alt[k] + '\"' if k < len(alt) else 'not heard'}")
    # second listen: a long transcription drifts and skips words. Re-hear each flagged word in a short window of the
    # render; if it's there, or the raw mishears it the same way (the transcriber, not the edit), it passes.
    if fails:
        src_path = os.path.join(shoot, json.load(open(os.path.join(shoot, 'speakers.json')))['source'])
        seg_of = lambda t: next((x for x in plan['segments'] if x['kind'] != 'freeze' and x['out_start'] - 0.05 <= t <= x['out_end'] + 0.05), None)
        kept = []
        for f in fails:
            m_ = re.match(r'"(.+?)" at ([0-9.]+)s', f)
            if not m_:
                kept.append(f)
                continue
            word, t = norm(m_.group(1)), float(m_.group(2))
            near = [g for g, _ in heard_window(video, t - 1.5, 3.2)]
            if not any(same(word, g) for g in near):        # a window starting at the word (context can swallow it)
                near += [g for g, _ in heard_window(video, t - 0.3, 2.6)]
            if any(word == norm(k) for k, why in accepted):  # declared in the cut, with the reason, after comparing
                continue
            if any(same(word, g) for g in near):
                continue
            sg = seg_of(t)
            if sg:
                raw_near = [g for g, _ in heard_window(src_path, sg['src_in'] + (t - sg['out_start']) - 1.5, 3.2)]
                if not any(same(word, g) for g in raw_near) and set(near) & set(raw_near):
                    continue                   # the raw is misheard the same way: the word is intact
            kept.append(f)
        fails = kept

    # a cut that chops a word is one that lands while the voice is still sounding: measured in the source audio at
    # every cut point (word timings can't tell; the transcriber smears them across pauses)
    from editor.plan import audio_envelope
    import numpy as np
    src = os.path.join(shoot, json.load(open(os.path.join(shoot, 'speakers.json')))['source'])
    env = audio_envelope(src)
    clipped = []
    accepted = json.load(open(cut_path)).get('accepted_cuts', []) if os.path.exists(cut_path) else []
    mains = [x for x in plan['segments'] if x['kind'] != 'freeze']
    for n_, sg in enumerate(mains):
        i0, i1 = int(sg['src_in'] * 100), int(sg['src_out'] * 100)
        # a punch-in mid-sentence (the next range continues from the same moment) changes framing, not sound: skip
        cont_in = n_ > 0 and abs(mains[n_ - 1]['src_out'] - sg['src_in']) < 0.05
        cont_out = n_ + 1 < len(mains) and abs(mains[n_ + 1]['src_in'] - sg['src_out']) < 0.05
        voice = float(np.percentile(env[max(0, i0 - 300):i1 + 300], 90))
        if sg.get('volume', 1.0) < 0.5:          # a background-level shot: ambience, not a line being cut
            continue
        for edge, at, side in [(i0, sg['out_start'], 'starts'), (i1, sg['out_end'], 'ends')]:
            if (side == 'starts' and cont_in) or (side == 'ends' and cont_out):
                continue
            w = env[max(0, edge - 2):edge + 3]
            near = [x['text'] for x in want if abs(x['at'] - at) < 0.6]
            src_t = sg['src_in'] if side == 'starts' else sg['src_out']
            if any(abs(src_t - float(a_[0])) < 0.05 for a_ in accepted):
                continue                                   # declared in the cut with its reason (preflight's list)
            if len(w) and w.min() > voice - 12 and near:   # loud with no planned word near: applause, music, room
                clipped.append(f"the cut at {at:.2f}s {side} while Riz is still speaking ({' '.join(near[:3])})")
    return fails + clipped + dropped, [f'script check: {len(want)} planned words, {len(want) - len(fails)} heard'] + notes_q


if __name__ == '__main__':
    f, n = check(sys.argv[1])
    for x in f:
        print('FAIL', x)
    for x in n:
        print('-', x)
