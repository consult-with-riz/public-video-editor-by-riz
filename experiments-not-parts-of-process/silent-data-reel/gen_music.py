"""Three instrumental beds for test-15 with ACE-Step 1.5 (turbo DiT + 0.6B LM on MLX), made to the reel's length and tempo.
Riz's music taste (taste log 36): laid-back groove, warm and dark, ~98 bpm median for his yeses; no house/EDM/bright pop.

    cd ace-step && HF_HUB_DISABLE_XET=1 uv run python ../gen_music.py
Writes ../music/<name>.wav and ../music/prompts.json (caption, bpm, key, seed per variant).
"""
import json, os, sys, time, shutil, glob

HERE = os.path.dirname(os.path.abspath(__file__)); ACE = os.path.join(HERE, 'ace-step')
sys.path.insert(0, ACE)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

DUR = 36.0                                  # the reel is ~33 s; 3 s spare to place the downbeats
VARIANTS = [
    ('a-lofi-hiphop', 'laid-back lo-fi hip hop instrumental, dusty boom-bap drums, warm Rhodes electric piano, deep round bass, '
                      'vinyl crackle, melancholic minor chords, calm and reflective, no vocals', 94, 'A minor', 1101),
    ('b-dark-chill', 'dark chillhop instrumental, soft kick and brushed snare, muted guitar, warm analog synth pad, sub bass, '
                     'slow and pensive, late night, minimal, no vocals', 98, 'D minor', 2202),
    ('c-jazz-noir', 'downtempo jazz-hop instrumental, upright bass, soft brushed drums, muted trumpet hints, mellow piano, '
                    'smoky and thoughtful, restrained, no vocals', 92, 'F minor', 3303),
]

def main():
    out = os.path.join(HERE, 'music'); os.makedirs(out, exist_ok=True)
    t0 = time.time(); dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=ACE, config_path='acestep-v15-turbo', device='auto', offload_to_cpu=False)
    print('DiT', ok, msg, f'{time.time() - t0:.0f}s', flush=True)
    if not ok: sys.exit(1)
    llm = LLMHandler()
    msg, ok = llm.initialize(checkpoint_dir=os.path.join(ACE, 'checkpoints'), lm_model_path='acestep-5Hz-lm-0.6B', backend='mlx',
                             device='auto', offload_to_cpu=False, dtype=None)
    print('LM', ok, msg, flush=True)
    meta = []
    for name, caption, bpm, key, seed in VARIANTS:
        t0 = time.time(); tmp = os.path.join(out, 'tmp-' + name)
        params = GenerationParams(task_type='text2music', thinking=ok, caption=caption, lyrics='[Instrumental]', instrumental=True,
                                  bpm=bpm, keyscale=key, duration=DUR, seed=seed)
        cfg = GenerationConfig(batch_size=1, audio_format='wav', use_random_seed=False, seeds=[seed])
        res = generate_music(dit, llm if ok else None, params, cfg, save_dir=tmp)
        if not res.success:
            print('FAILED', name, res.error, flush=True); continue
        src = res.audios[0]['path']; dst = os.path.join(out, name + '.wav'); shutil.move(src, dst); shutil.rmtree(tmp, ignore_errors=True)
        meta.append({'name': name, 'caption': caption, 'bpm': bpm, 'key': key, 'seed': seed, 'seconds': round(time.time() - t0)})
        print('->', dst, f'{time.time() - t0:.0f}s', flush=True)
    json.dump(meta, open(os.path.join(out, 'prompts.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
