// Render single frames of a plan for review:  node stills.mjs <plan.json> <outdir> <t1> <t2> ...  (output seconds)
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const [planPath, outDir, ...times] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const shoot = path.resolve(here, '..', '..', plan.shoot);
const inputProps = {...plan, video_src: 'source.mp4', music_on: false};
const serveUrl = await bundle({entryPoint: path.join(here, 'src', 'index.ts'), publicDir: path.join(shoot, 'work')});
process.on('exit', () => fs.rmSync(serveUrl, {recursive: true, force: true}));
const composition = await selectComposition({serveUrl, id: 'Edit', inputProps});
fs.mkdirSync(outDir, {recursive: true});
for (const t of times) {
  const out = path.join(outDir, `t${Number(t).toFixed(2)}.png`);
  await renderStill({composition, serveUrl, inputProps, frame: Math.round(Number(t) * composition.fps), output: out, scale: 0.5});
  console.log(out);
}
