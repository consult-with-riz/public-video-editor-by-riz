"""Four ways to make Riz's voice with Chatterbox, on the same two lines, to judge the accent by ear."""
import torch, torchaudio as ta
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
_l = torch.load; torch.load = lambda *a, **k: _l(*a, **{'map_location': torch.device(dev), **k})
TEXT = "Most people don't have a money problem. They have a timing problem. Salary lands on the first. By the twentieth, it's gone."
REF_A, REF_B = 'voice/riz-reference-norm.wav', 'voice-tests/ref-b-25s.wav'
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device=dev)
torch.manual_seed(5); ta.save('voice-tests/A-current-settings.wav', m.generate(TEXT, audio_prompt_path=REF_A, exaggeration=0.45, cfg_weight=0.3), m.sr); print('A', flush=True)
torch.manual_seed(5); ta.save('voice-tests/B-new-reference-calmer.wav', m.generate(TEXT, audio_prompt_path=REF_B, exaggeration=0.3, cfg_weight=0.5), m.sr); print('B', flush=True)
torch.manual_seed(5); neutral = m.generate(TEXT, exaggeration=0.4, cfg_weight=0.4)          # the model's own built-in voice
ta.save('voice-tests/neutral-source.wav', neutral, m.sr); print('neutral', flush=True)
del m
from chatterbox.vc import ChatterboxVC
vc = ChatterboxVC.from_pretrained(dev)
ta.save('voice-tests/D-voice-conversion.wav', vc.generate(audio='voice-tests/neutral-source.wav', target_voice_path=REF_B), vc.sr); print('D', flush=True)
del vc
from chatterbox.tts_turbo import ChatterboxTurboTTS
t = ChatterboxTurboTTS.from_pretrained(device=dev)
torch.manual_seed(5); ta.save('voice-tests/C-turbo.wav', t.generate(TEXT, audio_prompt_path=REF_B), t.sr); print('C', flush=True)
