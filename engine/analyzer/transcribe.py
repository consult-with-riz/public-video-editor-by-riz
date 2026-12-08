"""Word-level transcript of a wav, as JSON on stdout.

Runs in its own process on purpose: faster-whisper's PyAV and OpenCV each bundle a copy of ffmpeg's libraries,
and loading both into one process risks crashes on macOS.
Usage:  python -m analyzer.transcribe <file.wav> [model]
"""
import json
import sys

from faster_whisper import WhisperModel


def main():
    wav = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else 'small.en'
    m = WhisperModel(model, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(wav, word_timestamps=True, vad_filter=True)
    words = [{'text': w.word.strip(), 'start': round(w.start, 3), 'end': round(w.end, 3), 'p': round(w.probability, 2)}
             for s in segs for w in s.words]
    words += recover_gaps(m, wav, words)
    words.sort(key=lambda w: w['start'])
    json.dump(words, sys.stdout)


def recover_gaps(m, wav, words, min_gap=1.5, loud_db=-38):
    """The voice-activity filter sometimes drops a whole line said after a long pause between takes (test-2's
    restart, test-4's 'By the way, if you want to read the full case'). Re-transcribe, without the filter, every
    gap of 1.5s+ that has sound in it, and keep what it finds."""
    import numpy as np
    import soundfile as sf
    y, sr = sf.read(wav, dtype='float32')
    if y.ndim > 1:
        y = y.mean(1)
    dur = len(y) / sr
    edges = [0.0] + [x for w in words for x in (w['start'], w['end'])] + [dur]
    found = []
    for a, b in zip(edges[0::2], edges[1::2]):
        if b - a < min_gap:
            continue
        seg = y[int(a * sr):int(b * sr)]
        win = int(0.25 * sr)
        if len(seg) < win:
            continue
        r = np.sqrt((seg[:len(seg) // win * win].reshape(-1, win) ** 2).mean(1) + 1e-12)
        if 20 * np.log10(r.max()) < loud_db:
            continue
        segs, _ = m.transcribe(seg, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
        for s_ in segs:
            ws = list(s_.words)
            # in near-silence the model invents stock phrases ("Thank you.", a name): keep only confident speech
            if s_.no_speech_prob > 0.4 or not ws or sum(w.probability for w in ws) / len(ws) < 0.7 or len(ws) < 3:
                continue
            for w in ws:
                found.append({'text': w.word.strip(), 'start': round(a + w.start, 3), 'end': round(a + w.end, 3),
                              'p': round(w.probability, 2), 'recovered': True})
    return found


if __name__ == '__main__':
    main()
