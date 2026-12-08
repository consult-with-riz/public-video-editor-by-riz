"""The gate before anything reaches Riz. Nothing is shown to him unless all of these hold for the current render:
  1. editor.qa passed (no FAIL in qa/<name>/qa.md), run after this render (script, audio, setup, stray checks)
  2. the riz-proxy agent's verdict, qa/<name>/proxy.md, says SHOW and is newer than this render
  3. when the cut names a reference (cut['reference']), the comparison report is newer than this render
Then it clears the render for hand-over: editor.export, then the Edits project (SKILL.md 6-7). Since 3 Dec 2026
Riz gets the Edits project, not the out/ render, so it no longer opens the file. Usage: python -m editor.ship <plan.json>
The agents are a gate, not a suggestion: on 2 Nov a render went to Riz without the riz-proxy review and with
clipped words that a 30-second script check would have caught.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repo root (code lives in engine/)


def main():
    plan = json.load(open(sys.argv[1]))
    shoot = os.path.join(ROOT, plan['shoot'])
    name = plan.get('name', plan['platform'])
    video = os.path.join(shoot, 'out', f'{name}.mp4')
    qa_dir = os.path.join(shoot, 'qa', name)
    t = os.path.getmtime(video)
    problems = []
    qa = os.path.join(qa_dir, 'qa.md')
    if not os.path.exists(qa) or os.path.getmtime(qa) < t:
        problems.append('QA has not been run on this render (python -m editor.qa <plan> --moments …)')
    elif '- FAIL' in open(qa).read():
        problems.append('QA failed: fix every FAIL in ' + os.path.relpath(qa, ROOT))
    proxy = os.path.join(qa_dir, 'proxy.md')
    if not os.path.exists(proxy) or os.path.getmtime(proxy) < t:
        problems.append('no riz-proxy verdict for this render (run the riz-proxy agent; it writes ' + os.path.relpath(proxy, ROOT) + ')')
    elif 'SHOW' not in open(proxy).read().split('\n', 3)[0:3].__str__():
        problems.append('riz-proxy says FIX: ' + os.path.relpath(proxy, ROOT))
    cut_path = os.path.join(shoot, f'cut-{name}.json')
    ref = json.load(open(cut_path)).get('reference') if os.path.exists(cut_path) else None
    if ref:
        rep = os.path.join(shoot, f'compare-{name}.md')
        if not os.path.exists(rep) or os.path.getmtime(rep) < t:
            problems.append(f'reference {ref} named but not compared on this render (python -m editor.compare)')
    if problems:
        print('NOT READY for Riz:')
        for p in problems:
            print(' -', p)
        sys.exit(1)
    print('ready:', os.path.relpath(video, ROOT))
    print(f'next: .venv/bin/python -m editor.export {os.path.relpath(sys.argv[1], ROOT)}, then build the Edits project '
          'from its timeline.json (SKILL.md step 7)')


if __name__ == '__main__':
    main()
