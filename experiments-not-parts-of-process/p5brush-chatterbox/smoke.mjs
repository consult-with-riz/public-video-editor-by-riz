import puppeteer from 'puppeteer-core'; import fs from 'fs'; import path from 'path';
const b=await puppeteer.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-gpu','--allow-file-access-from-files']});
const p=await b.newPage(); p.on('console',m=>console.log('page:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.resolve('sketch/smoke.html')); await p.waitForFunction('window.ready',{timeout:20000});
const d=await p.evaluate('window.snap()'); fs.writeFileSync('test-out/smoke.png',Buffer.from(d.split(',')[1],'base64')); await b.close(); console.log('saved');
