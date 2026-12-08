// test-14 graphics: the paper 2027 scene, the Drive → repo split drawing, optional overlays; Riz real footage composited in python drawn entirely with p5.brush (standalone build, no p5.js).
// window.drawAt(t) paints the frame at t seconds; capture.mjs calls it frame by frame.
// Every element is tied to a word in the voice-over (window.TIMES, from voice/timings.json).

const W = 1080, H = 1920;
// Riz's brand palette (rules/brand/riz.json): paper, ink, coral, amber, muted. Amber = money, coral = the problem.
const PAPER = '#F5F0E8', INK = '#22332C', CORAL = '#EA6A47', AMBER = '#D79A36', MUTED = '#8A857B', AMBER_D = '#B07A26';
const canvas = brush.createCanvas(W, H, {pixelDensity: 1});
brush.scaleBrushes(5);

// ---------------------------------------------------------------- hand lettering (single-stroke alphabet)
const arc = (cx, cy, rx, ry, a0, a1, n = 18) => Array.from({length: n + 1}, (_, i) => {
  const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)];
});
const G = {
  A: [.7, [[[0, 1], [.35, 0], [.7, 1]], [[.13, .62], [.57, .62]]]],
  D: [.7, [[[0, 0], [0, 1]], [[0, 0], [.25, 0], ...arc(.25, .5, .45, .5, -90, 90).slice(1), [0, 1]]]],
  E: [.6, [[[.6, 0], [0, 0], [0, 1], [.6, 1]], [[0, .5], [.45, .5]]]],
  F: [.6, [[[.6, 0], [0, 0], [0, 1]], [[0, .5], [.45, .5]]]],
  G: [.8, [[...arc(.4, .5, .4, .5, -40, -320, 26)], [[.45, .58], [.78, .58], [.78, .86]]]],
  I: [.15, [[[.07, 0], [.07, 1]]]],
  M: [.85, [[[0, 1], [0, 0], [.42, .62], [.85, 0], [.85, 1]]]],
  N: [.7, [[[0, 1], [0, 0], [.7, 1], [.7, 0]]]],
  O: [.8, [arc(.4, .5, .4, .5, -90, 270, 28)]],
  P: [.62, [[[0, 1], [0, 0], [.3, 0], ...arc(.3, .27, .3, .27, -90, 90).slice(1), [0, .54]]]],
  R: [.66, [[[0, 1], [0, 0], [.3, 0], ...arc(.3, .27, .3, .27, -90, 90).slice(1), [0, .54]], [[.28, .54], [.66, 1]]]],
  S: [.66, [[...arc(.33, .25, .31, .25, -20, -270, 14), ...arc(.33, .75, .31, .25, -90, 160, 14).slice(1)]]],
  T: [.7, [[[0, 0], [.7, 0]], [[.35, 0], [.35, 1]]]],
  B: [.66, [[[0, 1], [0, 0], [.3, 0], ...arc(.3, .25, .28, .25, -90, 90).slice(1), [0, .5]], [[0, .5], [.32, .5], ...arc(.32, .75, .32, .25, -90, 90).slice(1), [0, 1]]]],
  U: [.62, [[[0, 0], [0, .68], ...arc(.31, .68, .31, .32, 180, 0, 12).slice(1), [.62, 0]]]],
  C: [.7, [arc(.4, .5, .4, .5, -45, -315, 22)]],
  L: [.55, [[[0, 0], [0, 1], [.55, 1]]]],
  V: [.7, [[[0, 0], [.35, 1], [.7, 0]]]],
  Y: [.7, [[[0, 0], [.35, .5], [.7, 0]], [[.35, .5], [.35, 1]]]],
  '0': [.6, [arc(.3, .5, .3, .5, -90, 270, 26)]],
  '1': [.35, [[[.05, .22], [.28, 0], [.28, 1]]]],
  '2': [.62, [[...arc(.3, .3, .3, .3, -160, 20, 12), [0, 1], [.62, 1]]]],
  '5': [.62, [[[.58, 0], [.08, 0], [.04, .46], ...arc(.3, .7, .31, .3, -125, 150, 14)]]],
  '7': [.6, [[[0, 0], [.6, 0], [.2, 1]]]],
  '%': [.75, [[[.72, 0], [.03, 1]], arc(.14, .16, .13, .16, -90, 270, 14), arc(.6, .84, .13, .16, -90, 270, 14)]],
  '?': [.6, [[...arc(.3, .27, .29, .27, -165, 90, 14), [.3, .72]], [[.3, .93], [.31, 1]]]],
  ' ': [.35, []],
};
// strokes of a word, laid out at (x, y) with cap height s, centred on x when align = 'center'
function lettering(str, x, y, s, align = 'center', track = .28) {
  const chars = [...str.toUpperCase()];
  const width = chars.reduce((w, c) => w + (G[c] ? G[c][0] : .5) + track, -track) * s;
  let cx = align === 'center' ? x - width / 2 : x;
  const strokes = [];
  for (const c of chars) {
    const g = G[c]; if (!g) { cx += .5 * s; continue; }
    for (const st of g[1]) strokes.push(st.map(([px, py]) => [cx + px * s, y + py * s]));
    cx += (g[0] + track) * s;
  }
  return strokes;
}

// ---------------------------------------------------------------- geometry helpers
const len = (pts) => typeof pts === 'function' ? 0 : pts.slice(1).reduce((L, p, i) => L + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
function partial(pts, frac) {           // the first frac of a polyline, by length
  if (frac >= 1) return pts;
  const total = len(pts) * frac; let acc = 0; const out = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (acc + d >= total) { const k = (total - acc) / d; out.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k]); return out; }
    acc += d; out.push(pts[i]);
  }
  return out;
}
const clamp = (v) => Math.max(0, Math.min(1, v));
const ease = (p) => 1 - Math.pow(1 - p, 3);
const circlePts = (cx, cy, r, n = 40, a0 = -90) => arc(cx, cy, r, r, a0, a0 + 360, n);
const rectPts = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]];
const wobble = (pts, amt, seed) => pts.map(([x, y], i) => [x + Math.sin(i * 1.7 + seed) * amt, y + Math.cos(i * 2.3 + seed) * amt]);

// ---------------------------------------------------------------- cues from the voice-over
const norm = (w) => w.toLowerCase().replace(/[^a-z0-9%']/g, '');
function cue(line, word, edge = 's') {
  const L = window.TIMES[line];
  if (!word) return edge === 'e' ? L.end : L.start;
  let [w, nth] = word.split('#'); nth = +(nth || 1); w = norm(w);
  const hits = L.words.filter((x) => norm(x.w) === w || norm(x.w).startsWith(w));
  const hit = hits[nth - 1] || hits[0];
  if (!hit) { console.log('cue not found', line, word); return L.start; }
  return edge === 'e' ? hit.e : hit.s;
}

// ---------------------------------------------------------------- items
// stroke: progressive pencil/marker line. letters: a word written stroke by stroke. fill: watercolour that soaks in.
const items = [];
let seq = 1;
let curGroup = 'misc';
const group = (name) => { curGroup = name; };      // every element belongs to a named graphic: one clip each in the export
const add = (o) => (items.push({seed: seq++, g: curGroup, ...o}), o);
const stroke = (pts, t0, dur, o = {}) => add({k: 'stroke', pts, t0, dur, ...o});
function write(str, x, y, s, t0, dur, o = {}) {
  const strokes = lettering(str, x, y, s, o.align, o.track);
  const total = strokes.reduce((a, st) => a + len(st), 0); let acc = 0;
  for (const st of strokes) { const l = len(st); stroke(st, t0 + dur * acc / total, Math.max(dur * l / total, .04), {b: 'marker', c: INK, w: 1.6, ...o}); acc += l; }
}
const fill = (shape, t0, dur, o = {}) => add({k: 'fill', shape, t0, dur, ...o});

function drawItem(it, t, boil) {
  const p = clamp((t - it.t0) / it.dur);
  if (p <= 0 || (it.until !== undefined && t > it.until + (it.fade || 0))) return;
  const fade = it.until !== undefined && t > it.until ? 1 - clamp((t - it.until) / (it.fade || .001)) : 1;
  brush.push();
  if (it.k === 'stroke') {
    brush.seed(it.seed * 7 + boil); brush.noiseSeed(it.seed);
    const thin = {HB: 1.7, '2B': 1.5, pen: 1.8, '2H': 1.7, cpencil: 1.5}[it.b || '2B'] || 1;   // pencils read thin on a phone
    brush.set(it.b || '2B', it.c || INK, (it.w || 1.4) * thin * (fade < 1 ? Math.max(fade, .05) : 1));
    brush.noFill();
    const pts = partial(typeof it.pts === 'function' ? it.pts(t) : it.pts, ease(p));
    if (pts.length >= 2) brush.spline(pts, it.curve ?? 0.15);
  } else if (it.k === 'fill') {
    brush.seed(it.seed); brush.noiseSeed(it.seed);
    brush.noStroke();
    brush.fillTexture(it.texture ?? .45, it.border ?? .35);
    brush.fillBleed(it.bleed ?? .12, 'out');
    brush.fill(it.c || OCHRE, (it.o || 140) * ease(p) * fade);
    const sh = typeof it.shape === 'function' ? it.shape(t) : it.shape;
    if (sh.circle) brush.circle(sh.circle[0], sh.circle[1], sh.circle[2]);
    else brush.polygon(sh);
  }
  brush.pop();
}

// ---------------------------------------------------------------- test-14 graphics (times are output seconds of the cut)
const scenes = [];
const SFX = [];
const sfx = (t, role, gain = 0) => SFX.push([+t.toFixed(3), role, gain]);
window.sfxList = () => { ensure(); return SFX; };
const END = 40.6; window.END = END; const FADE_FROM = 1e9;
let DRIFT = null;
const lerp = (a, b, k) => a + (b - a) * k;
const tween = (t, t0, d) => ease(clamp((t - t0) / d));
const W14 = window.TIMES;                                   // words of the cut voice [{w, s, e}]
const at = (word, n = 1) => { const hits = W14.filter((x) => x.w.toLowerCase().replace(/[^a-z0-9]/g, '') === word); return (hits[n - 1] || hits[0]).s; };
window.PAPER_SCENE = [5.1, 8.64]; window.SPLIT_SCENE = [14.6, 32.8]; window.SPLIT_Y = 1060;

function build() {
  const L = .1;
  const scene = (from, to, fn) => { const start = items.length; fn(); const its = items.slice(start); its.forEach((it) => (it.sceneFrom = from, it.sceneTo = to)); scenes.push({from, to, items: its}); };

  // optional, on the real wall before the paper scene: a small inked 2020
  scene(0, 5.1, () => {
    group('01-2020-on-wall-optional');
    write('2020', 122, 640, 60, at('2020') - L, .5, {b: 'marker', c: CORAL, w: 2.2});
  });

  // hero 1: the room turns to paper; Riz (full size, moved down) stands in front of a big 2027; 2020 struck above it
  scene(5.1, 8.64, () => {
    sfx(5.1, 'arrive');
    group('02-paper-2027');
    write('2020', 540, 262, 58, 5.1, .4, {b: 'pen', c: INK, w: 2.2});
    stroke([[400, 292], [680, 290]], at('2027') - .3, .25, {b: 'marker', c: CORAL, w: 3.4}); sfx(at('2027') - .15, 'label');
    write('2027', 540, 345, 250, at('2027') - L, .7, {b: 'marker', c: CORAL, w: 4.6});
    write('2027', 543, 347, 250, at('2027'), .7, {b: 'marker', c: CORAL, w: 3.6});
  });

  // hero 2: the split; Riz on top (line below his chin at y 1060), the drawing in y 1080-1370, captions below
  scene(14.6, 32.8, () => {
    sfx(14.6, 'arrive'); sfx(at('google'), 'turn');
    const fx = 70, fy = 1090, fw = 380, fh = 210;
    group('03-drive-folder');
    stroke([[fx, fy + 30], [fx, fy + fh], [fx + fw, fy + fh], [fx + fw, fy + 30], [fx + 170, fy + 30], [fx + 143, fy], [fx + 16, fy], [fx, fy + 30]], at('google') - L, .7, {b: 'pen', w: 3, curve: .1}); sfx(at('google') + .4, 'label');
    group('04-drive-label');
    write('google drive', fx + fw / 2, fy + fh + 14, 46, at('drive') + .1, .7, {b: 'pen', c: INK, w: 2.4, until: at('github', 3) + .5, fade: .2});
    write('google drive', fx + fw / 2 + 2, fy + fh + 15, 46, at('drive') + .15, .7, {b: 'pen', c: INK, w: 1.8, until: at('github', 3) + .5, fade: .2});
    group('05-files-go-in');
    for (let i = 0; i < 3; i++) {
      const t = at('upload') - L + i * .25, x = fx + 55 + i * 100, y = fy + 62;
      stroke([[x, y + 20], [x, y + 120], [x + 68, y + 120], [x + 68, y + 20], [x + 46, y], [x, y], [x, y + 20]], t, .35, {b: 'pen', w: 2, curve: 0});
      stroke([[x + 14, y + 52], [x + 54, y + 52]], t + .3, .15, {b: 'HB', w: 1.4}); stroke([[x + 14, y + 80], [x + 50, y + 80]], t + .35, .15, {b: 'HB', w: 1.4});
    }
    sfx(at('files') + .1, 'label');
    group('06-subfolders');
    const sub = [[560, 1085], [560, 1185], [560, 1285]];
    sub.forEach(([x, y], i) => { const t = at('folder') - L + i * .3;
      stroke([[fx + fw, fy + fh / 2], [x - 18, y + 40]], t, .3, {b: 'HB', w: 1.5, curve: .4});
      stroke([[x, y + 14], [x, y + 78], [x + 150, y + 78], [x + 150, y + 14], [x + 68, y + 14], [x + 55, y], [x + 6, y], [x, y + 14]], t + .2, .4, {b: 'pen', w: 2.6, curve: .1}); });
    sfx(at('subfolders') + .2, 'label');
    group('07-shared-with-people');
    sub.forEach(([sx, sy], i) => { const x = 880 + (i === 1 ? 80 : 0), y = sy + 16, t = at('share') - L + i * .2;
      stroke([[sx + 155, sy + 40], [x - 34, y + 26]], t, .25, {b: 'HB', w: 1.4, curve: .3});
      stroke(arc(x, y, 19, 19, -90, 270, 14), t + .15, .25, {b: 'pen', w: 2.6, curve: .5});
      stroke(arc(x, y + 56, 33, 28, 180, 360, 12), t + .3, .25, {b: 'pen', w: 2.6, curve: .5}); });
    sfx(at('people') + .1, 'label');
    group('08-becomes-a-repository');
    const tg = at('github', 3) - L, ly = fy + fh + 14;           // "what GitHub is": the label is struck and rewritten
    stroke([[fx + 10, ly + 25], [fx + fw - 10, ly + 22]], tg, .3, {b: 'marker', c: CORAL, w: 3.4}); sfx(tg + .2, 'label');
    write('repository', fx + fw / 2, ly, 46, at('repository') - L, .7, {b: 'pen', c: CORAL, w: 2.6});
    write('repository', fx + fw / 2 + 2, ly + 1, 46, at('repository') - .05, .7, {b: 'pen', c: CORAL, w: 2.0});
    for (let i = 0; i < 5; i++) fill({circle: [fx + 50 + i * 70, fy + fh - 22, 13]}, at('version') - L + i * .1, .25, {c: CORAL, o: 240});
    sfx(at('version') + .2, 'label');
  });

  // optional overlays on the split's paper (separate clips), in the same spot one after the other
  scene(14.6, 32.8, () => {
    group('09-but-for-code-optional');
    write('but for code', 800, 1395, 40, at('code') - L, .6, {b: 'pen', c: CORAL, w: 2.4, until: at('upload') + 1.5, fade: .3});
    group('10-for-beginners-optional');
    write('for beginners', 800, 1395, 40, at('beginners') - L, .6, {b: 'pen', c: INK, w: 2.4, until: at('repository') - .3, fade: .3});
  });

  // optional on the kicker: a struck </> on "a line of code" (over the shirt, clear of the face)
  scene(32.8, 36.0, () => {
    group('11-line-of-code-struck-optional');
    const x = 860, y = 1240;
    stroke([[x - 70, y - 50], [x - 120, y], [x - 70, y + 50]], at('touch') - L, .25, {b: 'marker', c: INK, w: 3});
    stroke([[x - 20, y + 60], [x + 20, y - 60]], at('touch') + .1, .2, {b: 'marker', c: INK, w: 3});
    stroke([[x + 70, y - 50], [x + 120, y], [x + 70, y + 50]], at('touch') + .2, .25, {b: 'marker', c: INK, w: 3});
    stroke([[x - 150, y + 70], [x + 150, y - 70]], at('line') - L, .25, {b: 'marker', c: CORAL, w: 3.6}); sfx(at('line') + .1, 'label');
  });
}

let built = false;
const ensure = () => { if (!built) { build(); built = true; } };
// drawAt(t)               the whole film on paper
// drawAt(t, {group, alpha}) one graphic only; alpha lifts the paper out so the clip composites back exactly
window.drawAt = (t, opts = {}) => {
  ensure();
  const boil = Math.floor(t * 6) % 3;            // gentle line boil, like hand-drawn animation
  const ex = opts.exclude ? new RegExp(opts.exclude) : null;          // e.g. '-optional$' for the base of a segment
  const its = items.filter((it) => t >= it.sceneFrom && t < it.sceneTo && (!opts.group || it.g === opts.group) && !(ex && ex.test(it.g)));
  brush.clear(PAPER);
  brush.push(); brush.translate(-W / 2, -H / 2);
  if (DRIFT && t > DRIFT.from) { const z = 1 + .045 * clamp((t - DRIFT.from) / (END - DRIFT.from)); brush.translate(DRIFT.cx, DRIFT.cy); brush.scale(z); brush.translate(-DRIFT.cx, -DRIFT.cy); }
  for (const it of its) drawItem(it, t, boil);
  if (t > FADE_FROM) { brush.noStroke(); brush.wash(PAPER, 255 * clamp((t - FADE_FROM) / (END - FADE_FROM))); brush.rect(-200, -200, W + 400, H + 400); brush.noWash(); }
  brush.pop(); brush.render();
  return opts.alpha ? paperToAlpha() : canvas.toDataURL('image/png');
};
// colour-to-alpha against the paper: ink and paint are darker than paper, so each pixel becomes the paint colour
// with the opacity that, laid over paper, gives back exactly what was drawn
const c2 = document.createElement('canvas'); c2.width = W; c2.height = H;
const x2 = c2.getContext('2d', {willReadFrequently: true});
const P = [0xF5, 0xF0, 0xE8];
function paperToAlpha() {
  x2.clearRect(0, 0, W, H); x2.drawImage(canvas, 0, 0);
  const img = x2.getImageData(0, 0, W, H), d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    let a = 0;
    for (let k = 0; k < 3; k++) { const p = d[i + k], b = P[k]; const ak = p < b ? (b - p) / b : p > b ? (p - b) / (255 - b) : 0; if (ak > a) a = ak; }
    if (a < 0.004) { d[i + 3] = 0; continue; }
    for (let k = 0; k < 3; k++) d[i + k] = Math.max(0, Math.min(255, Math.round((d[i + k] - P[k]) / a + P[k])));
    d[i + 3] = Math.round(a * 255);
  }
  x2.putImageData(img, 0, 0);
  return c2.toDataURL('image/png');
}
window.groupList = () => { ensure(); const m = {};
  for (const it of items) { const g = m[it.g] || (m[it.g] = {name: it.g, from: 1e9, to: 0});
    g.from = Math.min(g.from, Math.max(it.t0, it.sceneFrom)); g.to = Math.max(g.to, Math.min(it.sceneTo, it.until !== undefined ? it.until + (it.fade || 0) : 1e9)); }
  return Object.values(m).sort((a, b) => a.from - b.from); };
window.snap = () => canvas.toDataURL('image/png');
window.ready = true;
