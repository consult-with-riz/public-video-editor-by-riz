// "The money never had a job" (test-13): a personal-finance short drawn entirely with p5.brush (standalone build, no p5.js).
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
  U: [.62, [[[0, 0], [0, .68], ...arc(.31, .68, .31, .32, 180, 0, 12).slice(1), [.62, 0]]]],
  C: [.7, [arc(.4, .5, .4, .5, -45, -315, 22)]],
  L: [.55, [[[0, 0], [0, 1], [.55, 1]]]],
  V: [.7, [[[0, 0], [.35, 1], [.7, 0]]]],
  Y: [.7, [[[0, 0], [.35, .5], [.7, 0]], [[.35, .5], [.35, 1]]]],
  '0': [.6, [arc(.3, .5, .3, .5, -90, 270, 26)]],
  '1': [.35, [[[.05, .22], [.28, 0], [.28, 1]]]],
  '2': [.62, [[...arc(.3, .3, .3, .3, -160, 20, 12), [0, 1], [.62, 1]]]],
  '5': [.62, [[[.58, 0], [.08, 0], [.04, .46], ...arc(.3, .7, .31, .3, -125, 150, 14)]]],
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

// ---------------------------------------------------------------- the film: test-13 "The money never had a job" (v2, after the critic)
// Amber = money, coral = the part that has a job. Drawings sit between y 280 and 1320 (captions below).
const scenes = [];
const SFX = [];
const sfx = (t, role, gain = 0) => SFX.push([+t.toFixed(3), role, gain]);
window.sfxList = () => { ensure(); return SFX; };
const T0 = window.TIMES;
const END = 29.0;                                           // critic: hold the straight figure, drift in, fade 1.2 s with the music
const FADE_FROM = 27.8;
window.END = END;
const CAL = {x: 102, y: 390, cw: 125, ch: 108};
const cell = (d) => [CAL.x + ((d - 1) % 7) * CAL.cw, CAL.y + Math.floor((d - 1) / 7) * CAL.ch];
function calendar(t0) {
  const {x, y, cw, ch} = CAL;
  stroke(rectPts(x, y - 75, cw * 7, ch * 5 + 75), t0, .5, {b: '2B', w: 1.8, curve: 0});
  stroke([[x, y], [x + cw * 7, y]], t0 + .3, .25, {b: '2B', w: 1.4, curve: 0});
  for (let i = 1; i < 7; i++) stroke([[x + cw * i, y], [x + cw * i, y + ch * 5]], t0 + .35 + i * .03, .2, {b: 'HB', w: 1, curve: 0});
  for (let j = 1; j < 5; j++) stroke([[x, y + ch * j], [x + cw * 7, y + ch * j]], t0 + .5 + j * .03, .2, {b: 'HB', w: 1, curve: 0});
}
const jarPts = (x, y, w, h) => [[x + 22, y], [x, y + 50], [x, y + h], [x + w, y + h], [x + w, y + 50], [x + w - 22, y]];
const jarFill = (x, y, w, h, lvl) => [[x + 10, y + h - (h - 60) * lvl], [x + w - 10, y + h - (h - 60) * lvl], [x + w - 10, y + h - 8], [x + 10, y + h - 8]];
const lerp = (a, b, k) => a + (b - a) * k;
const tween = (t, t0, d) => ease(clamp((t - t0) / d));
const rnd = (i, k) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
const COIN = [540, 400];
let DRIFT = null;                                             // the slow drift-in on the held figure (set in build)

function build() {
  const T = window.TIMES, c = cue, L = 0.1, cx = W / 2;
  const scene = (from, to, fn) => { const start = items.length; fn(); const its = items.slice(start); its.forEach((it) => (it.sceneFrom = from, it.sceneTo = to)); scenes.push({from, to, items: its}); };

  // 1-2. payday, then the money leaves: the coins fly up into one coin (the next sheet's salary)
  scene(0, T.where.start - .05, () => {
    group('01-calendar'); calendar(-1.1);                // complete on frame 0
    group('02-payday');
    const [ax, ay] = cell(1);
    fill(rectPts(ax + 6, ay + 6, CAL.cw - 12, CAL.ch - 12), c('first', 'first') - L, .4, {c: AMBER, o: 230}); sfx(c('first', 'first') + .2, 'label');
    write('1', ax + CAL.cw / 2, ay + 26, 56, c('first', 'first'), .25, {b: 'pen', c: INK, w: 1.5});
    group('03-coins-come-and-go');
    const tIn = c('first', 'money') - L, tOut = c('twenty', 'somewhere') - .2; sfx(tIn + .4, 'arrive');
    for (let i = 0; i < 26; i++) {
      const d = 2 + Math.floor(rnd(i, 1) * 33), [x, y] = cell(d), tx = x + CAL.cw / 2 + (rnd(i, 2) - .5) * 44, ty = y + CAL.ch / 2 + (rnd(i, 3) - .5) * 34;
      const ti = tIn + rnd(i, 4) * .9, to = tOut + rnd(i, 5) * .45;
      fill((t) => { const k = tween(t, ti, .45), o = tween(t, to, .7);
        return {circle: [lerp(tx, COIN[0], o), lerp(lerp(200, ty, k), COIN[1], o), lerp(16, 10, o)]}; }, ti, .15, {c: AMBER, o: 230, texture: .2, until: T.where.start - .2, fade: .15});
    }
    fill({circle: [...COIN, 60]}, tOut + .55, .4, {c: AMBER, o: 220});
    group('04-twentieth');
    const [bx, by] = cell(20);
    write('20', bx + CAL.cw / 2, by + 26, 50, c('twenty', 'twentieth') - L, .3, {b: 'pen', c: INK, w: 1.5});
    stroke(wobble(circlePts(bx + CAL.cw / 2, by + CAL.ch / 2, 60, 36), 3, 2), c('twenty', 'twentieth'), .45, {b: 'marker', c: CORAL, w: 2.8, curve: .5}); sfx(c('twenty', 'twentieth') + .35, 'label');
  });

  // 3. where it went: rent and groceries quiet in pencil; the gift for mum is the hero, drawn last, big and slow
  scene(T.where.start - .05, T.nojob.start - .05, () => {
    const t0 = T.where.start - .05; sfx(t0, 'jump');
    group('05-salary-coin');
    fill({circle: [...COIN, 60]}, t0 - .3, .3, {c: AMBER, o: 220});
    const Y = 900;
    group('06-rent');
    stroke([[COIN[0], 460], [300, 600], [210, Y - 140]], c('where', 'rent') - .35, .4, {b: 'HB', w: 1.3, c: MUTED, curve: .5});
    stroke([[140, Y + 110], [140, Y + 10], [210, Y - 55], [280, Y + 10], [280, Y + 110], [140, Y + 110]], c('where', 'rent') - L, .45, {b: 'HB', c: MUTED, w: 2, curve: .05}); sfx(c('where', 'rent') + .3, 'label');
    stroke([[195, Y + 110], [195, Y + 62], [225, Y + 62], [225, Y + 110]], c('where', 'rent') + .3, .2, {b: 'HB', c: MUTED, w: 1.8});
    group('07-groceries');
    stroke([[COIN[0], 460], [470, 620], [440, Y - 110]], c('where', 'groceries') - .35, .4, {b: 'HB', w: 1.3, c: MUTED, curve: .5});
    stroke([[380, Y - 20], [500, Y - 20], [488, Y + 110], [392, Y + 110], [380, Y - 20]], c('where', 'groceries') - L, .4, {b: 'HB', c: MUTED, w: 2, curve: .05}); sfx(c('where', 'groceries') + .3, 'label');
    stroke(arc(440, Y - 20, 34, 40, 180, 360, 12), c('where', 'groceries') + .3, .25, {b: 'HB', c: MUTED, w: 1.8, curve: .4});
    group('08-gift-for-mum');
    const tg = c('where', 'gift') - L, gx = 640, gy = Y - 60, gw = 260, gh = 220;
    stroke([[COIN[0], 460], [680, 560], [gx + 40, gy - 70]], tg - .3, .5, {b: 'HB', w: 1.5, curve: .5});
    stroke(rectPts(gx, gy, gw, gh), tg, 1.1, {b: 'pen', w: 2.6, curve: 0});
    stroke(rectPts(gx - 15, gy - 55, gw + 30, 55), tg + .7, .8, {b: 'pen', w: 2.6, curve: 0});
    fill(rectPts(gx + gw / 2 - 18, gy - 55, 36, gh + 55), c('where', 'mum') - .15, .8, {c: CORAL, o: 230}); sfx(c('where', 'mum'), 'label', -4);
    stroke(arc(gx + gw / 2 - 30, gy - 85, 36, 28, 0, 360, 16), c('where', 'mum') + .1, .6, {b: 'marker', c: CORAL, w: 2.6, curve: .5});
    stroke(arc(gx + gw / 2 + 30, gy - 85, 36, 28, 180, 540, 16), c('where', 'mum') + .35, .6, {b: 'marker', c: CORAL, w: 2.6, curve: .5});
    group('10-heart-optional');
    const hx = gx + gw / 2, hy = gy - 165;
    const heart = Array.from({length: 41}, (_, i) => { const u = i / 40 * Math.PI * 2; return [hx + 2.4 * 16 * Math.sin(u) ** 3, hy - 2.4 * (13 * Math.cos(u) - 5 * Math.cos(2 * u) - 2 * Math.cos(3 * u) - Math.cos(4 * u))]; });
    fill(heart, c('where', 'never') - L, .5, {c: CORAL, o: 245, texture: .25, bleed: .04});   // drawn before "skip": nothing new after it
  });

  // 4-5. the coin bursts into 100 dots with nowhere to be; empty slots appear (the jobs they never had);
  //      one row turns coral, snaps in, and walks into the jar; the other 90 settle into their slots
  scene(T.nojob.start - .05, T.cushion.start - .05, () => {
    const t0 = T.nojob.start - .05; sfx(t0, 'jump'); sfx(t0 + .25, 'arrive');
    const tJob = c('nojob', 'job') - L, tOne = c('give', 'one') - L, tWalk = c('give', 'percent'), tCalm = c('give', 'lands');
    sfx(c('nojob', 'job'), 'turn'); sfx(tOne + .25, 'label');
    const J = {x: 300, y: 1000, w: 210, h: 240};
    const slot = (i) => [228 + (i % 10) * 69, 330 + Math.floor(i / 10) * 62];
    group('12-money-with-no-job');
    fill({circle: [COIN[0], COIN[1] - 60, 60]}, t0 - .4, .2, {c: AMBER, o: 220, until: t0 + .15, fade: .25});   // the coin carries over, then bursts
    group('11-empty-slots');
    for (let i = 0; i < 100; i++) { const [x, y] = slot(i); stroke(circlePts(x, y, 15, 14), tJob + (i % 10) * .02 + Math.floor(i / 10) * .02, .25, {b: 'HB', c: INK, w: 1.2, curve: .5}); }
    group('12-money-with-no-job');
    for (let i = 0; i < 100; i++) {
      const [gx, gy] = slot(i), row = Math.floor(i / 10), picked = row === 9, k10 = i % 10;
      const amp = (t) => clamp((t - t0 - .6) / 1.2) * 42 * (1 - tween(t, picked ? tOne : tCalm, picked ? .35 : 1.2));
      const wander = (t) => { const a = amp(t); return [gx + Math.sin(t * (1.1 + rnd(i, 1) * .8) + rnd(i, 2) * 6.28) * a, gy + Math.cos(t * (.9 + rnd(i, 3) * .8) + rnd(i, 4) * 6.28) * a]; };
      const burst = (t, p) => { const k = tween(t, t0 + rnd(i, 5) * .25, .55); return [lerp(COIN[0], p[0], k), lerp(COIN[1] - 60, p[1], k)]; };
      const home = [J.x + 35 + (k10 % 5) * 35, J.y + J.h - 40 - Math.floor(k10 / 5) * 34];
      const pos = (t) => { const p = burst(t, wander(t)); if (!picked) return p; const k = tween(t, tWalk + k10 * .06, .7); return [lerp(p[0], home[0], k), lerp(p[1], home[1], k)]; };
      fill((t) => ({circle: [...pos(t), 13]}), t0, .2, {c: AMBER, o: 220, texture: .2, ...(picked ? {until: tOne, fade: .2} : {})});
      if (picked) fill((t) => ({circle: [...pos(t), 14]}), tOne, .25, {c: CORAL, o: 240, texture: .2});
    }
    group('13-careless-struck-optional');
    write('careless', cx, 990, 70, c('nojob', 'nobody') - L, .7, {b: 'HB', c: INK, w: 1.5, until: c('give', 'give') - .5, fade: .3});
    stroke([[300, 1030], [780, 1020]], c('nojob', 'careless') + .1, .3, {b: 'marker', c: CORAL, w: 2.6, until: c('give', 'give') - .5, fade: .3});
    group('14-the-jar');
    stroke(jarPts(J.x, J.y, J.w, J.h), c('give', 'give') - L, .5, {b: '2B', w: 2.2, curve: .3});
    group('15-ten-percent');
    write('10%', 760, 1050, 130, c('give', 'ten') - L, .5, {b: 'marker', c: CORAL, w: 3}); sfx(c('give', 'ten') + .35, 'label');
    write('10%', 763, 1052, 130, c('give', 'ten'), .5, {b: 'marker', c: CORAL, w: 2.4});
    group('16-day1-optional');
    write('day 1', J.x + J.w + 30, J.y + J.h - 40, 40, c('give', 'day') - L, .5, {b: 'pen', c: INK, w: 1.3, align: 'left'});
    group('17-lid-on');
    stroke(rectPts(J.x - 15, J.y - 50, J.w + 30, 40), c('give', 'touch') - L, .4, {b: 'pen', c: INK, w: 3.4, curve: 0});
    stroke(rectPts(J.x - 13, J.y - 48, J.w + 26, 36), c('give', 'touch'), .4, {b: '2B', c: INK, w: 2.4, curve: 0}); sfx(c('give', 'touch') + .25, 'label');
  });

  // 6. a year of coral jars; they pour into a cushion; the figure steps back, head down, then stands straight as the room lights up
  scene(T.cushion.start - .05, 1e9, () => {
    const t0 = T.cushion.start - .05; sfx(t0, 'jump'); sfx(t0 + .02, 'arrive');
    group('18-a-year-of-jars');
    const jars = [];
    for (let m = 0; m < 12; m++) {
      const x = 90 + (m % 6) * 152, y = 300 + Math.floor(m / 6) * 160, t = t0 - .2 + m * ((c('cushion', 'fortune') - t0) / 12); jars.push([x + 55, y + 120]);
      stroke(jarPts(x, y, 110, 125), t, .25, {b: 'HB', w: 1.4, curve: .3});
      fill(jarFill(x, y, 110, 125, .6), t + .12, .3, {c: CORAL, o: 220});
    }
    const tC = c('cushion', 'cushion') - L, fx = 400, foot = 1180;
    group('19-the-cushion');
    jars.forEach(([x, y], m) => fill((t) => { const k = tween(t, tC + m * .04, .5); return {circle: [lerp(x, fx - 120 + m * 22, k), lerp(y, foot + 20, k), 9]}; }, tC + m * .04, .1, {c: CORAL, o: 230, until: tC + .9, fade: .1}));
    fill((t) => arc(fx, foot + 22, lerp(40, 165, tween(t, tC + .3, .6)), lerp(10, 36, tween(t, tC + .3, .6)), 0, 360, 28), tC + .3, .6, {c: CORAL, o: 235}); sfx(tC + .7, 'label');
    group('20-doorway');
    const dx = 600, dy = 640, dw = 300, dh = 570;
    stroke(rectPts(dx, dy, dw, dh), c('cushion', 'later') - .1, .6, {b: '2B', w: 2.2, curve: 0});
    fill(rectPts(dx + 8, dy + 8, dw - 16, dh - 16), c('cushion', 'room') - L, 1.1, {c: AMBER, o: 140, texture: .3});
    group('21-figure-stands-tall');
    const ts = c('cushion', 'changes') - .1, te = c('cushion', 'room') + .2, k = (t) => tween(t, ts, te - ts);
    const P = (t) => { const u = k(t); return {hip: [lerp(fx - 25, fx, u), lerp(990, 965, u)], mid: [lerp(fx - 5, fx, u), lerp(900, 880, u)], neck: [lerp(fx + 20, fx, u), lerp(860, 800, u)],
      head: [lerp(fx + 42, fx, u), lerp(845, 742, u)], hand: [lerp(fx + 10, fx - 42, u), lerp(1010, 975, u)], hand2: [lerp(fx + 35, fx + 42, u), lerp(1010, 975, u)],
      knee: [lerp(fx - 45, fx - 22, u), lerp(1080, 1070, u)], knee2: [lerp(fx - 5, fx + 20, u), lerp(1080, 1070, u)]}; };
    const tf = c('cushion', 'year') - L, pen = {b: 'pen', w: 2.8, curve: .55};
    stroke((t) => { const p = P(t); return [p.hip, p.mid, p.neck]; }, tf, .5, pen);
    stroke((t) => { const p = P(t); return arc(p.head[0], p.head[1], 40, 44, -90, 270, 18); }, tf + .3, .4, {...pen, w: 2.6});
    stroke((t) => { const p = P(t); return [p.neck, [lerp(p.neck[0], p.hand[0], .5) - 6, lerp(p.neck[1], p.hand[1], .5)], p.hand]; }, tf + .5, .3, {...pen, w: 2.4});
    stroke((t) => { const p = P(t); return [p.neck, [lerp(p.neck[0], p.hand2[0], .5) + 10, lerp(p.neck[1], p.hand2[1], .5)], p.hand2]; }, tf + .6, .3, {...pen, w: 2.4});
    stroke((t) => { const p = P(t); return [p.hip, p.knee, [fx - 32, foot]]; }, tf + .7, .3, pen);
    stroke((t) => { const p = P(t); return [p.hip, p.knee2, [fx + 30, foot]]; }, tf + .75, .3, pen);
    DRIFT = {from: te, cx: 560, cy: 900};
    sfx(c('cushion', 'cushion#2') - .05, 'payoff');
  });
}

let built = false;
const ensure = () => { if (!built) { build(); built = true; } };
// drawAt(t)               the whole film on paper
// drawAt(t, {group, alpha}) one graphic only; alpha lifts the paper out so the clip composites back exactly
window.drawAt = (t, opts = {}) => {
  ensure();
  const boil = Math.floor(t * 6) % 3;            // gentle line boil, like hand-drawn animation
  const its = opts.group ? items.filter((it) => it.g === opts.group && t >= it.sceneFrom && t < it.sceneTo)
    : (scenes.find((s) => t >= s.from && t < s.to) || scenes[scenes.length - 1]).items;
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
