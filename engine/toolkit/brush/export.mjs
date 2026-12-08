// The hand-over for an Edits project (SKILL.md step 6, done by hand for this experiment):
//   video-clean.mp4  the paper, full length, with the voice (deleting every graphic leaves paper, not black)
//   graphics/NN-<name>-at-MmSS.Ss.mov  one see-through ProRes 4444 clip per graphic, from its first stroke to its sheet's end
//   music.wav, sfx/*.wav, captions.srt, timeline.json, README.txt
// node export.mjs <out folder>        (run audio.py first; captions.srt is written separately)
import puppeteer from 'puppeteer-core'; import fs from 'fs'; import path from 'path'; import {execFileSync} from 'child_process';
const OUT = path.resolve(process.argv[2]); const FPS = 30; const O = process.env.OUTDIR || 'out';
const plan = JSON.parse(fs.readFileSync(O + '/edit-plan.json', 'utf8')); const END = plan.end;
fs.mkdirSync(path.join(OUT, 'graphics'), {recursive: true}); fs.mkdirSync(path.join(OUT, 'sfx'), {recursive: true});
const stamp = (t) => `${Math.floor(t / 60)}m${(t % 60).toFixed(1).padStart(4, '0')}s`;
const ff = (...a) => execFileSync('ffmpeg', ['-nostdin', '-v', 'error', '-y', ...a], {stdio: 'inherit'});
const timeline = [];

// main track: paper + voice
if (!process.env.NO_MAIN) ff('-f', 'lavfi', '-i', `color=c=0xF5F0E8:s=1080x1920:r=${FPS}:d=${END}`, '-i', O + '/audio/voice.wav',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-b:a', '256k', '-t', String(END), '-movflags', '+faststart', path.join(OUT, 'video-clean.mp4'));
timeline.push({file: 'video-clean.mp4', role: 'main', start: 0, end: END, volume: 1, note: 'paper + voice'});

const b = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true,
  args: ['--use-angle=metal', '--enable-gpu', '--allow-file-access-from-files'], protocolTimeout: 600000});
const p = await b.newPage(); await p.setViewport({width: 1080, height: 1920});
p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto('file://' + path.resolve(process.env.FILM || 'sketch/film.html')); await p.waitForFunction('window.ready');
const tmp = path.resolve(O + '/tmp-frames');
const ONLY = process.env.ONLY ? new RegExp(process.env.ONLY) : null;      // e.g. only the optional overlays
for (const [i, g] of plan.groups.filter((g) => !ONLY || ONLY.test(g.name)).entries()) {
  const from = Math.floor(g.from * FPS) / FPS, to = Math.min(g.to, END), n = Math.ceil((to - from) * FPS);
  fs.rmSync(tmp, {recursive: true, force: true}); fs.mkdirSync(tmp);
  for (let f = 0; f < n; f++) {
    const d = await p.evaluate((t, name) => window.drawAt(t, {group: name, alpha: true}), from + f / FPS, g.name);
    fs.writeFileSync(path.join(tmp, `${String(f).padStart(5, '0')}.png`), Buffer.from(d.split(',')[1], 'base64'));
  }
  if (fs.readdirSync(tmp).length !== n) throw new Error(`incomplete frames for ${g.name}`);
  const file = `graphics/${g.name}-at-${stamp(from)}.mov`;
  ff('-framerate', String(FPS), '-i', path.join(tmp, '%05d.png'), '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', path.join(OUT, file));
  timeline.push({file, role: 'overlay', start: +from.toFixed(3), end: +(from + n / FPS).toFixed(3), volume: 0, optional: g.name.endsWith('-optional')});
  console.log(`${file}  ${n} frames`);
}
await b.close(); fs.rmSync(tmp, {recursive: true, force: true});

fs.copyFileSync(O + '/audio/music.wav', path.join(OUT, 'music.wav'));
timeline.push({file: 'music.wav', role: 'music', start: 0, end: END, volume: 1, note: 'Lo-Fi 01, ducked, out from 38.4 s'});
for (const s of JSON.parse(fs.readFileSync(O + '/audio/sfx.json', 'utf8'))) { fs.copyFileSync(path.join(O + '/audio', s.file), path.join(OUT, s.file)); timeline.push(s); }
fs.copyFileSync(O + '/handover/captions.srt', path.join(OUT, 'captions.srt'));
timeline.push({file: 'captions.srt', role: 'captions', start: 0, end: END, note: 'add as Edits captions: ink, coral keywords, lower third'});
fs.writeFileSync(path.join(OUT, 'timeline.json'), JSON.stringify({shoot: 'test-12', name: 'instagram', aspect: '9:16', size: [1080, 1920], fps: FPS, duration: END, items: timeline}, null, 1));
fs.writeFileSync(path.join(OUT, 'README.txt'), [
  'test-12 "Timing problem" (Instagram 9:16), made with the p5brush-chatterbox experiment.',
  'video-clean.mp4   main track: the paper, full length, with the voice',
  'graphics/         one see-through clip per drawing, placed at the time in its name; -optional ones are the doubtful ones',
  'music.wav         Lo-Fi 01 under the voice, out before the last line',
  'sfx/              each sound effect alone, at its time',
  'captions.srt      the captions (from the script)',
  'timeline.json     every piece with its role, start, end and volume', ''].join('\n'));
console.log('done', timeline.length, 'pieces');
