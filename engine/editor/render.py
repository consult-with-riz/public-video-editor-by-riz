"""Render an approved edit plan: the reel with music, a voice-only version (for adding a trending sound in the app),
both levelled to the platform's loudness.

Usage:  .venv/bin/python -m editor.render <shoot dir>/plan-<platform>.json [--sample=SECONDS] [--animatic] [--force]\nRuns editor.preflight first and stops on a failure (--force renders anyway). A frozen render is killed and retried.
Writes  <shoot dir>/out/<platform>.mp4 and <platform>-voice-only.mp4 (or <platform>-sample.mp4)
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time

from analyzer.analyze import ROOT


def finish_audio(src, dst):
    """Keep the voice at the level it was recorded (Riz uses a mic): no loudness boost, only a peak limiter so
    nothing clips. Music and effects are already mixed under the voice by the renderer."""
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-c:v', 'copy', '-af', 'alimiter=limit=0.89:level=false',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', dst], check=True)


def loudnorm(src, dst, lufs):
    """Two-pass EBU R128 levelling to the target loudness; the video stream is copied untouched."""
    first = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', src, '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json',
                            '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', first, re.S).group(0))
    af = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-c:v', 'copy', '-af', af, '-ar', '48000',
                    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', dst], check=True)


STALL_S = 180      # no progress line for this long = the render has frozen (5 Nov: one sat frozen for 2.5 hours)
TRIES = 3


def run_watched(cmd, cwd, stall_s=STALL_S, tries=TRIES):
    """Run the renderer, killing and retrying it if its progress output stops. Remotion prints a line every 2%."""
    for attempt in range(1, tries + 1):
        proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        last = [time.time()]
        tail = []

        def pump():
            for line in proc.stdout:
                last[0] = time.time()
                tail.append(line.rstrip())
                del tail[:-20]
        threading.Thread(target=pump, daemon=True).start()
        while proc.poll() is None:
            if time.time() - last[0] > stall_s:
                os.killpg(proc.pid, signal.SIGKILL)        # the whole group: node, headless Chrome and ffmpeg
                proc.wait()
                print(f'render stalled ({stall_s}s with no progress), attempt {attempt}/{tries}: killed', flush=True)
                break
            time.sleep(2)
        else:
            if proc.returncode == 0:
                return
            print('\n'.join(tail[-10:]))
            print(f'render failed (exit {proc.returncode}), attempt {attempt}/{tries}', flush=True)
    raise SystemExit(f'render failed {tries} times: {" ".join(cmd[:3])}')


def render(plan_path, sample=None, animatic=False, force=False):
    plan = json.load(open(plan_path))
    if not animatic:
        from editor.preflight import report
        if report(plan_path) and not force:
            raise SystemExit('preflight failed: fix the plan (or render with --force to look at it anyway)')
    shoot = os.path.join(ROOT, plan['shoot'])
    work, out = os.path.join(shoot, 'work'), os.path.join(shoot, 'out')
    os.makedirs(out, exist_ok=True)
    files = [x['file'] for x in plan['audio']['sfx']] + ([plan['audio']['music']['file']] if plan['audio']['music'] else [])
    for f in set(files):                           # the renderer reads audio from the shoot's work folder
        shutil.copy2(os.path.join(ROOT, f), os.path.join(work, os.path.basename(f)))
    assets = os.path.join(shoot, 'assets')           # real material (screenshots, cut-outs, tiles) for the templates
    if os.path.isdir(assets):
        shutil.copytree(assets, os.path.join(work, 'assets'), dirs_exist_ok=True)
    if animatic:
        jobs = [('animatic', ['--scale=0.5'])]
    else:
        # the voice-only copy exists to add a trending sound in the Instagram app; elsewhere it doubles the render time
        vo = plan['platform'] == 'instagram' and bool(plan['audio'].get('music'))
        jobs = [('sample', ['--seconds=' + str(sample)])] if sample else [('', [])] + ([('voice-only', ['--no-music'])] if vo else [])
    results = []
    for tag, flags in jobs:
        name = plan.get('name', plan['platform']) + (f'-{tag}' if tag else '')
        raw = os.path.join(work, f'{name}-raw.mp4')
        run_watched(['node', 'render.mjs', os.path.abspath(plan_path), raw, *flags], os.path.join(ROOT, 'engine', 'renderer'))
        final = os.path.join(out, f'{name}.mp4')
        finish_audio(raw, final)
        os.remove(raw)
        results.append(final)
        print('->', os.path.relpath(final, ROOT))
    return results


if __name__ == '__main__':
    s = next((a.split('=')[1] for a in sys.argv if a.startswith('--sample=')), None)
    render(os.path.abspath(sys.argv[1]), float(s) if s else None, animatic='--animatic' in sys.argv, force='--force' in sys.argv)
