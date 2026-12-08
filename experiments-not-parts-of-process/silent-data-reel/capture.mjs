// Frame-by-frame capture of film/film.html (GSAP + three.js) in headless Chrome, served over a local http server
// (ES modules and fonts don't load reliably from file://).
//   node capture.mjs stills <out dir> t1 t2 ...            full frames (ink background) as PNG
//   node capture.mjs full <out.mp4> <dur>                   full frames → H.264 (QA render, no audio)
//   node capture.mjs groups <hand-over dir>                 one see-through ProRes 4444 clip per group + video-clean.mp4
// window.film: {END, groups: [{name, from, to}], drawAt(t, {group, alpha})}
import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
import {execFileSync, spawn} from 'child_process'; import {fileURLToPath} from 'url';
const ROOT = path.dirname(fileURLToPath(import.meta.url)); const FPS = 30;
const types = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.woff': 'font/woff', '.json': 'application/json'};
const server = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'Content-Type': types[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r); });
await new Promise((ok) => server.listen(0, '127.0.0.1', ok)); const port = server.address().port;
const b = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true,
  args: ['--use-angle=metal', '--enable-gpu', '--force-device-scale-factor=1'], protocolTimeout: 600000});
const p = await b.newPage(); await p.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
p.on('console', (m) => { if (process.env.DEBUG || m.type() === 'error' || m.text().startsWith('film:')) console.log('page:', m.type(), m.text()); }); p.on('requestfailed', (r) => console.log('FAILED', r.url())); p.on('response', (r) => { if (r.status() >= 400) console.log('HTTP', r.status(), r.url()); });
p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:${port}/film/film.html` + (process.env.TIMES ? '?t=' + encodeURIComponent(process.env.TIMES) : '')); await p.waitForFunction('window.film && window.film.ready', {timeout: 60000});
const info = await p.evaluate(() => ({END: window.film.END, groups: window.film.groups, T: window.T, yearTicks: window.YEAR_TICKS}));
const shot = async (t, opt = {}) => { await p.evaluate((t, o) => window.film.drawAt(t, o), t, opt);
  return p.screenshot({type: 'png', omitBackground: !!opt.alpha, clip: {x: 0, y: 0, width: 1080, height: 1920}}); };
const ff = (...a) => execFileSync('ffmpeg', ['-nostdin', '-v', 'error', '-y', ...a], {stdio: 'inherit'});
const pipe = (args) => spawn('ffmpeg', ['-nostdin', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', ...args], {stdio: ['pipe', 'inherit', 'inherit']});
const write = (proc, buf) => new Promise((ok) => proc.stdin.write(buf) ? ok() : proc.stdin.once('drain', ok));
const done = (proc) => new Promise((ok, no) => { proc.on('close', (c) => c ? no(new Error('ffmpeg ' + c)) : ok()); proc.stdin.end(); });
const stamp = (t) => `${Math.floor(t / 60)}m${(t % 60).toFixed(1).padStart(4, '0')}s`;
const [mode, ...args] = process.argv.slice(2);
if (mode === 'plan') { fs.writeFileSync(args[0], JSON.stringify(info, null, 1)); console.log('->', args[0]); }
else if (mode === 'stills') { fs.mkdirSync(args[0], {recursive: true});
  for (const t of args.slice(1)) { fs.writeFileSync(path.join(args[0], `still-${t}.png`), await shot(+t)); console.log('still', t); } }
else if (mode === 'full') { const n = Math.round(+args[1] * FPS); const proc = pipe(['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', args[0]]);
  for (let i = 0; i < n; i++) { await write(proc, await shot(i / FPS)); if (i % 90 === 0) console.log(`frame ${i}/${n}`); }
  await done(proc); console.log('->', args[0]); }
else if (mode === 'groups') { const OUT = args[0]; fs.mkdirSync(path.join(OUT, 'graphics'), {recursive: true}); const timeline = [];
  ff('-f', 'lavfi', '-i', `color=c=0x22332C:s=1080x1920:r=${FPS}:d=${info.END}`, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16',
     '-t', String(info.END), path.join(OUT, 'video-clean.mp4'));
  timeline.push({file: 'video-clean.mp4', role: 'main', start: 0, end: info.END, volume: 1, note: 'ink background, no sound'});
  const only = process.env.ONLY ? new RegExp(process.env.ONLY) : null;
  for (const g of info.groups.filter((g) => !only || only.test(g.name))) {
    const from = Math.floor(g.from * FPS) / FPS, n = Math.ceil((Math.min(g.to, info.END) - from) * FPS);
    const file = `graphics/${g.name}-at-${stamp(from)}.mov`;
    const proc = pipe(['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', path.join(OUT, file)]);
    for (let i = 0; i < n; i++) await write(proc, await shot(from + i / FPS, {group: g.name, alpha: true}));
    await done(proc); console.log(file, n, 'frames');
    timeline.push({file, role: 'overlay', start: +from.toFixed(3), end: +(from + n / FPS).toFixed(3), volume: 0, optional: g.name.endsWith('-optional')});
  }
  fs.writeFileSync(path.join(OUT, 'timeline-graphics.json'), JSON.stringify(timeline, null, 1)); }
await b.close(); server.close();
