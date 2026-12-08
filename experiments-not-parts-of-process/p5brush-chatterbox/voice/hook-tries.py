import json, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
dev='mps'; _l=torch.load; torch.load=lambda *a,**k:_l(*a,**{'map_location':torch.device(dev),**k})
m=ChatterboxTTS.from_pretrained(device=dev)
text=json.load(open('script.json'))['lines'][0]['text']
for s in (11,12,13):
    torch.manual_seed(s); w=m.generate(text,audio_prompt_path='voice/riz-reference-norm.wav',exaggeration=0.4,cfg_weight=0.15)
    ta.save(f'voice/hook-try-{s}.wav',w,m.sr); print('try',s,round(w.shape[-1]/m.sr,2),flush=True)
