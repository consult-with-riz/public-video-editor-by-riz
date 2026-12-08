"""test-13 voice: an expressive read by Chatterbox's built-in voice (for emotion and a neutral accent), converted into
Riz's voice with ChatterboxVC (reference B, the one Riz rated good). 3 takes per line; pick later."""
import json, torch, torchaudio as ta
dev = 'mps'; _l = torch.load; torch.load = lambda *a, **k: _l(*a, **{'map_location': torch.device(dev), **k})
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
S = json.load(open('test13/script.json'))['lines']
tts = ChatterboxTTS.from_pretrained(device=dev)
for i, ln in enumerate(S):
    for s in (1, 2, 3):
        torch.manual_seed(100 * i + s)
        w = tts.generate(ln['text'], exaggeration=0.65, cfg_weight=0.3)
        ta.save(f"test13/voice/src-{i}-{ln['id']}-{s}.wav", w, tts.sr)
    print('read', ln['id'], flush=True)
del tts
vc = ChatterboxVC.from_pretrained(dev)
for i, ln in enumerate(S):
    for s in (1, 2, 3):
        w = vc.generate(audio=f"test13/voice/src-{i}-{ln['id']}-{s}.wav", target_voice_path='voice-tests/ref-b-25s.wav')
        ta.save(f"test13/voice/riz-{i}-{ln['id']}-{s}.wav", w, vc.sr)
    print('converted', ln['id'], flush=True)
