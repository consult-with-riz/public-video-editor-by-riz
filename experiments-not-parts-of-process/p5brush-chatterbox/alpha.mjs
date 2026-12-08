import puppeteer from 'puppeteer-core'; import fs from 'fs'; import path from 'path';
const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-gpu','--allow-file-access-from-files']});
const p=await b.newPage();await p.goto('file://'+path.resolve('sketch/alpha.html'));await p.waitForFunction('window.ready');
const d=await p.evaluate('window.snap()');fs.writeFileSync('test-out/alpha.png',Buffer.from(d.split(',')[1],'base64'));await b.close();
