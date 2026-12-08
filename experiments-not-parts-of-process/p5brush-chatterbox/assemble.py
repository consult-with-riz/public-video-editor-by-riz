"""Join the generated lines into voice/voice.wav with the script's pauses, time every word, write sketch/times.js.
Run with the video editor's venv (it has faster-whisper):
    "../../.venv/bin/python" assemble.py
"""
import glob, json, os, subprocess
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
B = os.environ.get('BASE', '.'); VD = f'{B}/voice'
script = json.load(open(f'{B}/script.json'))
SR = 24000
LEAD = 0.35                      # silence before the first word
model = WhisperModel('medium.en', device='cpu', compute_type='int8')

def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)

def trim(src, dst):
    """Trim the generated line's own leading/trailing silence so the pauses are the script's."""
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af',
                    'adeclip,volume=-1.5dB,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
                    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse',
                    '-ar', str(SR), '-ac', '1', dst], check=True)

times, parts, t = {}, [], LEAD
os.makedirs(f'{VD}/trimmed', exist_ok=True)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=mono', '-t', str(LEAD), f'{VD}/trimmed/lead.wav'], check=True)
parts.append(f'{VD}/trimmed/lead.wav')
for i, ln in enumerate(script['lines']):
    src = glob.glob(f"{VD}/line-{i:02d}-{ln['id']}.wav")[0]
    dst = f"{VD}/trimmed/{i:02d}.wav"
    trim(src, dst)
    d = dur(dst)
    # timings: transcribed with the script as a prompt, so the words are spelled as scripted (cues match)
    segs, _ = model.transcribe(dst, word_timestamps=True, language='en', initial_prompt=ln['text'])
    words = [{'w': w.word.strip(), 's': round(t + w.start, 3), 'e': round(t + w.end, 3)} for s in segs for w in s.words]
    # the real check: an unprompted transcription, so a misheard word ("sprint" for "spend") shows up
    chk, _ = model.transcribe(dst, language='en')
    heard = ' '.join(x.text.strip() for x in chk)
    times[ln['id']] = {'start': round(t, 3), 'end': round(t + d, 3), 'words': words, 'heard': heard}
    print(f"{ln['id']:6s} {t:6.2f}-{t + d:6.2f}  {heard}")
    pause = f"{VD}/trimmed/{i:02d}-pause.wav"
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=mono', '-t', str(ln['pause']), pause], check=True)
    parts += [dst, pause]
    t += d + ln['pause']
with open(f'{VD}/concat.txt', 'w') as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{VD}/concat.txt', '-ar', str(SR), f'{VD}/voice.wav'], check=True)
json.dump(times, open(f'{VD}/timings.json', 'w'), indent=1)
open(os.environ.get('TIMES_JS', 'sketch/times.js'), 'w').write('window.TIMES=' + json.dumps(times) + ';')
print('total', round(t, 2), 's')
