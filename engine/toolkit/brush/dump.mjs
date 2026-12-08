import puppeteer from 'puppeteer-core'; import fs from 'fs'; import path from 'path';
const b = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--allow-file-access-from-files']});
const p = await b.newPage(); await p.goto('file://' + path.resolve(process.env.FILM || 'sketch/film.html')); await p.waitForFunction('window.ready');
const d = await p.evaluate(() => ({groups: window.groupList(), sfx: window.sfxList(), end: window.END}));
fs.writeFileSync((process.env.OUTDIR || 'out') + '/edit-plan.json', JSON.stringify(d, null, 1)); await b.close();
console.log(d.groups.length, 'graphics,', d.sfx.length, 'sounds, end', d.end);
