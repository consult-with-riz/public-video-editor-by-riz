"""What kind of sound is in a reel, over time: music, speech, laughter. Uses the Audio Spectrogram Transformer
fine-tuned on AudioSet (527 sound classes), run with onnxruntime (already installed with faster-whisper).

Why a classifier: energy between words and beat-tracker confidence cannot tell a music bed from room tone, street
noise or an audience laughing. Every reel has *some* periodic onsets and *some* sound between words, so the old rule
called nearly every reel "voice + music bed". The classifier hears music as music.

The model (int8, ~90 MB) downloads into the Hugging Face cache on first use, like the transcription model. If it
cannot be loaded, classify() returns None and the caller falls back to a beat-only rule.
"""
import json
import sys

import numpy as np

REPO = 'onnx-community/ast-finetuned-audioset-10-10-0.4593-ONNX'
REVISION = '2fe67046c486b8b8bc90a7b469239b2dec822f72'     # pinned: the labels and weights the thresholds were set on
SR = 16000
WIN_S = 10.24          # the model's input: 1024 frames of 10ms
HOP_S = 2.5            # windows overlap; each one speaks for the 2.5s at its centre
MEAN, STD = -4.2677393, 4.5689974
LAUGH = ('Laughter', 'Chuckle, chortle', 'Snicker', 'Giggle', 'Belly laugh', 'Baby laughter')

_model = None


def _load():
    global _model
    if _model is None:
        try:
            import onnxruntime as ort
            from huggingface_hub import hf_hub_download
            cfg = json.load(open(hf_hub_download(REPO, 'config.json', revision=REVISION)))
            labels = [cfg['id2label'][str(i)] for i in range(len(cfg['id2label']))]
            path = hf_hub_download(REPO, 'onnx/model_quantized.onnx', revision=REVISION)
            sess = ort.InferenceSession(path, providers=['CPUExecutionProvider'])
            _model = (sess, labels)
        except Exception as e:          # offline, or the packages are missing
            print(f'  sound classifier unavailable ({type(e).__name__}: {e}); music judged from the beat alone',
                  file=sys.stderr)
            _model = False
    return _model or None


def _mel_bank(nbins=128, nfft=512, lo=20.0, hi=SR / 2):
    """Kaldi-style triangular mel filters (what the model was trained on)."""
    mel = lambda f: 1127.0 * np.log(1 + f / 700.0)
    m = mel(np.arange(nfft // 2 + 1) * SR / nfft)
    ml, step = mel(lo), (mel(hi) - mel(lo)) / (nbins + 1)
    bank = np.zeros((nbins, nfft // 2 + 1))
    for b in range(nbins):
        l, c, r = ml + b * step, ml + (b + 1) * step, ml + (b + 2) * step
        bank[b] = np.maximum(0, np.minimum((m - l) / (c - l), (r - m) / (r - c)))
    return bank


_MEL = _mel_bank()


def _fbank(y):
    """Log mel filterbank like torchaudio's kaldi.fbank (25ms hanning frames, 10ms hop, pre-emphasis 0.97)."""
    fl, hop = 400, 160
    n = 1 + (len(y) - fl) // hop
    if n < 1:
        return np.zeros((0, 128))
    fr = y[np.arange(fl)[None, :] + hop * np.arange(n)[:, None]].astype(np.float64)
    fr -= fr.mean(1, keepdims=True)
    fr = np.concatenate([fr[:, :1] * 0.03, fr[:, 1:] - 0.97 * fr[:, :-1]], 1)
    fr *= 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(fl) / (fl - 1))
    power = np.abs(np.fft.rfft(fr, 512)) ** 2
    return np.log(np.maximum(power @ _MEL.T, 1.1920929e-07))


def classify(y16):
    """Class probabilities over time. y16: mono float audio at 16 kHz.
    Returns {'labels', 'windows': [(start_s, end_s, probs)], 'regions': [(a, b)]} or None without the model.
    regions[i] is the stretch of the reel window i speaks for (its centre), so per-time masks do not smear."""
    m = _load()
    if m is None:
        return None
    sess, labels = m
    dur = len(y16) / SR
    L, H = int(WIN_S * SR), int(HOP_S * SR)
    starts = list(range(0, max(1, len(y16) - L + H), H))
    windows = []
    for s in starts:
        seg = y16[s:s + L]
        f = _fbank(seg)
        x = np.zeros((1024, 128), np.float32)
        x[:min(1024, len(f))] = f[:1024]
        x = (x - MEAN) / (STD * 2)
        logits = sess.run(None, {sess.get_inputs()[0].name: x[None]})[0][0]
        windows.append((s / SR, min(dur, (s + L) / SR), 1 / (1 + np.exp(-logits))))
    regions = []
    for i, (a, b, _) in enumerate(windows):
        c = (a + b) / 2
        lo = 0.0 if i == 0 else c - HOP_S / 2
        hi = dur if i == len(windows) - 1 else c + HOP_S / 2
        regions.append((max(0.0, lo), min(dur, hi)))
    return {'labels': labels, 'windows': windows, 'regions': regions}


def track(res, names):
    """Per-window probability of a class family (the most likely member)."""
    idx = [res['labels'].index(n) for n in names if n in res['labels']]
    return np.array([max(p[i] for i in idx) for _, _, p in res['windows']])


def mask(res, values, thr, t):
    """Boolean per time point in t: inside a region whose window scores >= thr."""
    out = np.zeros(len(t), bool)
    for (a, b), v in zip(res['regions'], values):
        if v >= thr:
            out |= (t >= a) & (t <= b)
    return out


def top(res, n=6):
    avg = np.mean([p for _, _, p in res['windows']], 0)
    return [(res['labels'][i], round(float(avg[i]), 2)) for i in np.argsort(-avg)[:n]]
