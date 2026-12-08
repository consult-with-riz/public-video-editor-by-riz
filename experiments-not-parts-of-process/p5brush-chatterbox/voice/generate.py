"""Generate each script line in Riz's voice with Chatterbox (cloned from voice/riz-reference-norm.wav), then join them
with the script's pauses into voice/voice.wav and write voice/timings.json (start/end of every line)."""
import json, sys, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{'map_location': torch.device(dev), **k})
model = ChatterboxTTS.from_pretrained(device=dev)
script = json.load(open('script.json'))
only = sys.argv[1:]
for i, ln in enumerate(script['lines']):
    if only and ln['id'] not in only: continue
    torch.manual_seed(7 + i)
    wav = model.generate(ln['text'], audio_prompt_path='voice/riz-reference-norm.wav', exaggeration=0.45, cfg_weight=0.3)
    ta.save(f"voice/line-{i:02d}-{ln['id']}.wav", wav, model.sr)
    print('done', ln['id'], round(wav.shape[-1] / model.sr, 2), 's', flush=True)
