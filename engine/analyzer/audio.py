"""Sound: speech pacing, music and beat, whether cuts land on the beat, sound hits on cuts, loudness.

Whether there is music comes from a sound classifier (sounds.py), not from energy between words or beat-tracker
confidence: room tone, street noise and an audience laughing fill the gaps between words too, and every recording has
some periodic onsets, so those signals called nearly every reel "voice + music bed". Tempo, beats and cuts-on-beat
are only measured where there is music; without music they are None.
"""
import librosa
import numpy as np

from . import sounds

BEAT_TOL = 0.07      # a cut within 70ms of a beat counts as "on the beat"
MUSIC_PROB = 0.3     # a stretch has music when the classifier's "Music" probability reaches this
# (on the 82 references: no-music reels stay under 0.2 almost everywhere, music beds sit at 0.4-0.95)
MUSIC_BED = 0.5      # music on at least half the reel: a music bed (or music only)
MUSIC_PARTS = 0.15   # music on 15-50% of the reel: music in parts (an intro sting, a drop-out, a section)
LAUGH_MEAN = 0.1     # mean laughter probability that makes the audience a part of the sound (stand-up)
PERIODIC = 0.28      # beat periodicity above which a track counts as a beat even without a "Music" label
                     # (a bare click or drum loop under a voice); the no-music references measure 0.04-0.21
ROOM_DB = -30        # sound between words within 30 dB of the voice: room tone / ambience is audible


def speech(words, duration):
    if not words:
        return {'has_speech': False, 'coverage': 0.0}
    spoken = sum(w['end'] - w['start'] for w in words)
    gaps = [b['start'] - a['end'] for a, b in zip(words, words[1:])]
    return {'has_speech': True, 'word_count': len(words),
            'coverage': round(min(1.0, spoken / duration), 2),
            'words_per_minute': round(len(words) / duration * 60),
            'first_word_at_s': words[0]['start'],
            'pauses_over_0_4s': sum(g > 0.4 for g in gaps),
            'longest_pause_s': round(max(gaps), 2) if gaps else 0.0,
            'hook_words_first_3s': ' '.join(w['text'] for w in words if w['start'] < 3.0)}


def sung(pulse, bed_gap, coverage):
    """Whisper transcribes song lyrics as if they were speech. A voiceover sits above its music, so the gaps between
    words are much quieter than the words; in a song the "gaps" are as loud as the singing, the beat is strong and
    the words cover little of the reel. A first rule, set from three lyric-only reels against 21 spoken ones."""
    return pulse >= 2.95 and bed_gap is not None and bed_gap > -4 and coverage < 0.7


SUNG = 'music with vocals (lyrics, no voiceover)'
NO_MUSIC = ('voice only', 'voice + room sound', 'voice + laughter', 'ambience / natural sound only', 'silent',
            'no audio track')


def periodicity(onset, sr, hop):
    """How steady the beat is over the whole reel: the onset envelope's autocorrelation peak at a beat-like lag
    (0.25-1s). A drum loop or click under a voice scores ~0.3 and up; speech, laughter and crowd noise are not
    periodic (0.04-0.21 on the no-music references)."""
    o = onset - onset.mean()
    lo, hi = int(0.25 * sr / hop), int(1.0 * sr / hop)
    if len(o) <= hi:
        return 0.0
    ac = np.correlate(o, o, 'full')[len(o) - 1:]
    return float((ac[lo:hi] / ac[0]).max()) if ac[0] > 0 else 0.0


def analyze(wav22, duration, cuts, words):
    y, sr = librosa.load(wav22, sr=22050, mono=True)
    out = {'speech': speech(words, duration)}
    if not len(y) or float(np.abs(y).max()) < 1e-4:
        out['music'] = {'verdict': 'silent', 'tempo_bpm': None}
        return out
    hop = 512
    harm, perc = librosa.effects.hpss(y)
    # beats from the percussive part only: speech syllables otherwise pull the tracker off the music
    onset = librosa.onset.onset_strength(y=perc, sr=sr, hop_length=hop)
    t = librosa.frames_to_time(np.arange(len(onset)), sr=sr, hop_length=hop)
    period = periodicity(onset, sr, hop)

    # what the sound is, over time
    cls = sounds.classify(librosa.resample(y, orig_sr=sr, target_sr=sounds.SR))
    if cls is not None:
        music_p = sounds.track(cls, ['Music'])
        laugh_p = sounds.track(cls, sounds.LAUGH)
        music_t = sounds.mask(cls, music_p, MUSIC_PROB, t)
        laugh_mean = float(laugh_p.mean())
    else:
        music_p, laugh_mean, music_t = None, 0.0, np.zeros(len(t), bool)
    if period >= PERIODIC:               # a steady beat is a beat track even if the classifier hears only clicks
        music_t[:] = True
    music_share = float(music_t.mean()) if len(t) else 0.0

    # energy where nobody is talking: how loud the sound between words is next to the voice
    rms = librosa.feature.rms(y=y, hop_length=hop)[0][:len(t)]
    talk = np.zeros(len(t), bool)
    for w in words:
        talk |= (t >= w['start'] - 0.05) & (t <= w['end'] + 0.05)
    db = lambda v: float(20 * np.log10(v + 1e-9))
    talk_db = db(rms[talk].mean()) if talk.any() else None
    gap_db = db(rms[~talk].mean()) if (~talk).sum() * hop / sr > 0.3 else None
    bed_gap = (gap_db - talk_db) if (talk_db is not None and gap_db is not None) else None

    has_music = music_share >= MUSIC_PARTS
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset, sr=sr, hop_length=hop, trim=False)
    tempo = float(np.atleast_1d(tempo)[0])
    pulse = float(onset[beat_frames].mean() / (onset.mean() + 1e-6)) if len(beat_frames) else 0.0

    if out['speech']['has_speech'] and has_music and sung(pulse, bed_gap, out['speech']['coverage']):
        verdict = SUNG
        out['speech'] = speech([], duration) | {'sung_words': len(words)}
    elif not out['speech']['has_speech']:
        verdict = 'music only' if has_music else 'ambience / natural sound only'
    elif music_share >= MUSIC_BED:
        verdict = 'voice + music bed'
    elif has_music:
        verdict = 'voice + music in parts'
    elif laugh_mean >= LAUGH_MEAN:
        verdict = 'voice + laughter'
    elif bed_gap is not None and bed_gap > ROOM_DB:
        verdict = 'voice + room sound'
    else:
        verdict = 'voice only'

    beats = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)
    if has_music:                        # only beats that fall where the music is
        beats = np.array([b for b in beats if music_t[min(len(t) - 1, np.searchsorted(t, b))]])
    out['music'] = {'verdict': verdict,
                    'music_share': round(music_share, 2),
                    'music_prob_median': round(float(np.median(music_p)), 2) if music_p is not None else None,
                    'laughter_prob_mean': round(laugh_mean, 2) if cls is not None else None,
                    'beat_periodicity': round(period, 2),
                    'sound_classes': sounds.top(cls) if cls is not None else None,
                    'tempo_bpm': round(tempo, 1) if has_music else None,
                    'pulse_clarity': round(pulse, 2) if has_music else None,
                    'bed_level_vs_voice_db': round(bed_gap, 1) if bed_gap is not None else None,
                    'harmonic_to_percussive': round(float(np.sum(harm ** 2) / (np.sum(perc ** 2) + 1e-9)), 2),
                    'beats': [round(float(b), 3) for b in beats] if has_music else []}

    # "on the beat" is judged against actual percussive hits, not the tracked beat grid: the tracker's tempo is
    # quantised (117.5 for a true 120) and its grid drifts off the drums over a reel
    hit_frames = librosa.onset.onset_detect(onset_envelope=onset, sr=sr, hop_length=hop, backtrack=False)
    # every hit counts (under a voice the drums are quieter than the syllables); lift_over_chance corrects for density
    hits_t = librosa.frames_to_time(hit_frames, sr=sr, hop_length=hop)
    out['music']['percussive_hits_per_s'] = round(len(hits_t) / duration, 2)
    in_music = lambda c: bool(music_t[min(len(t) - 1, np.searchsorted(t, c))])
    music_cuts = [c for c in cuts if in_music(c)] if has_music else []
    music_hits = np.array([h for h in hits_t if in_music(h)]) if has_music else np.array([])
    music_s = music_share * duration
    if music_cuts and len(music_hits) and music_s > 0:
        on = [float(np.min(np.abs(music_hits - c))) <= BEAT_TOL for c in music_cuts]
        chance = min(1.0, 2 * BEAT_TOL * len(music_hits) / music_s)
        out['cuts_on_beat'] = {'share': round(sum(on) / len(music_cuts), 2), 'chance_level': round(chance, 2),
                               'lift_over_chance': round((sum(on) / len(music_cuts)) / chance, 2) if chance else None,
                               'cuts_judged': len(music_cuts)}
    if cuts:
        # a sound hit is a sharp onset on the cut. Without music, an onset there is usually the voice starting a word
        # on a jump cut, so cuts that land on a word start are not counted as hits
        starts = np.array([w['start'] for w in words]) if words else np.array([])
        thr = np.percentile(onset, 90)
        hits = 0
        for c in cuts:
            if not has_music and len(starts) and float(np.min(np.abs(starts - c))) <= 0.12:
                continue
            m = (t >= c - 0.08) & (t <= c + 0.08)
            hits += bool(m.any() and onset[m].max() >= thr)
        out['sound_hit_on_cut_share'] = round(hits / len(cuts), 2)
    return out
