// Render an edit plan:  node render.mjs <plan.json> <out.mp4> [--no-music] [--seconds=N]
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [planPath, outPath, ...flags] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const shoot = path.resolve(here, '..', '..', plan.shoot);   // plan.shoot is relative to the repo
// The shoot's work/ folder (holding the editing proxy, source.mp4) is the renderer's public folder.
// --layers=video,voice,...  draws only those layers (an export renders each layer on its own)
const layerFlag = flags.find((f) => f.startsWith('--layers='));
const ALL = ['video', 'voice', 'captions', 'graphics', 'music', 'sfx'];
const layers = layerFlag ? Object.fromEntries(ALL.map((k) => [k, layerFlag.split('=')[1].split(',').includes(k)])) : undefined;
const inputProps = {...plan, video_src: 'source.mp4', music_on: !flags.includes('--no-music'), layers};
// --codec=wav renders audio only; --codec=prores renders ProRes 4444 with a transparent background (overlays)
const codecFlag = (flags.find((f) => f.startsWith('--codec=')) ?? '--codec=h264').split('=')[1];
const codecOpts = codecFlag === 'prores'
  ? {codec: 'prores', proResProfile: '4444', imageFormat: 'png', pixelFormat: 'yuva444p10le'}
  : codecFlag === 'wav' ? {codec: 'wav'} : {codec: 'h264', crf: 17};
const sample = flags.find((f) => f.startsWith('--seconds='));
const scale = flags.find((f) => f.startsWith('--scale='));
const fromFlag = flags.find((f) => f.startsWith('--from='));

// The bundle copies the whole public folder (the proxy video included) into a temp dir: remove it when done, or
// every render leaves a gigabyte behind.
console.log('bundling');
const serveUrl = await bundle({entryPoint: path.join(here, 'src', 'index.ts'), publicDir: path.join(shoot, 'work')});
process.on('exit', () => fs.rmSync(serveUrl, {recursive: true, force: true}));
const composition = await selectComposition({serveUrl, id: 'Edit', inputProps});
const fromS = fromFlag ? Math.round(Number(fromFlag.split('=')[1]) * composition.fps) : 0;
let last = -1;
await renderMedia({
  composition, serveUrl, ...codecOpts, outputLocation: outPath, inputProps,
  // --from=S with --seconds=N renders just that stretch (one graphic on its own, for the raw timeline export)
  frameRange: sample ? [fromS, fromS + Math.round(Number(sample.split('=')[1]) * composition.fps) - 1] : undefined,
  scale: scale ? Number(scale.split('=')[1]) : 1,
  onProgress: ({progress}) => { const p = Math.floor(progress * 50); if (p !== last) { last = p; console.log(`render ${p * 2}%`); } },
});
console.log('rendered', outPath);
