// node capture.mjs stills t1 t2 ...   -> test-out/still-<t>.png
// node capture.mjs frames <fps> <dur> -> frames/000000.png ...
import puppeteer from 'puppeteer-core'; import fs from 'fs'; import path from 'path';
const [mode, ...args] = process.argv.slice(2);
const FR = process.env.FRAMES || 'frames';
const b = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true,
  args: ['--use-angle=metal', '--enable-gpu', '--allow-file-access-from-files'], protocolTimeout: 600000});
const p = await b.newPage(); await p.setViewport({width: 1080, height: 1920});
p.on('console', (m) => console.log('page:', m.text())); p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto('file://' + path.resolve(process.env.FILM || 'sketch/film.html')); await p.waitForFunction('window.ready', {timeout: 30000});
const OPTS = process.env.EXCLUDE ? {exclude: process.env.EXCLUDE} : {};
const save = async (file, t) => { const d = await p.evaluate((t, o) => window.drawAt(t, o), t, OPTS); fs.writeFileSync(file, Buffer.from(d.split(',')[1], 'base64')); };
if (mode === 'stills') { fs.mkdirSync('test-out', {recursive: true}); for (const t of args) { await save(`test-out/still-${t}.png`, +t); console.log('still', t); } }
else { const fps = +args[0], dur = +args[1]; fs.mkdirSync(FR, {recursive: true}); const n = Math.ceil(fps * dur); const t0 = Date.now();
  const T0F = +(process.env.FROM || 0);
  for (let i = 0; i < n; i++) { await save(`${FR}/${String(i).padStart(6, '0')}.png`, T0F + i / fps); if (i % 50 === 0) console.log(`frame ${i}/${n} ${((Date.now() - t0) / 1000).toFixed(0)}s`); } }
await b.close();
if (mode !== 'stills') { const n = Math.ceil(+args[0] * +args[1]); const got = fs.readdirSync(FR).length; if (got !== n) { console.error(`INCOMPLETE: ${got}/${n} frames`); process.exit(1); } console.log(`complete: ${got} frames`); }
