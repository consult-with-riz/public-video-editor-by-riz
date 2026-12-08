// "Timing problem": a personal-finance short drawn entirely with p5.brush (standalone build, no p5.js).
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

// ---------------------------------------------------------------- the film (test-12 treatment v2, after the critic)
// Drawings stay between y 250 and 1300: the lower third is for captions. Every element sits in a named graphic
// (group); names ending in -optional are the ones the critic marked doubtful (taste 39).
const scenes = [];
const SFX = [];                                       // [time, role] for the sound plan
const sfx = (t, role) => SFX.push([+t.toFixed(3), role]);
window.sfxList = () => { ensure(); return SFX; };
const END = 47.08;                                     // hard cut on a music beat (Lo-Fi 01, 99.4 bpm), 1.2 s after the voice
window.END = END;

// shared drawings, reused across sheets so the picture carries over (critic: no fresh sheet when the subject stays)
const CAL = {x: 120, y: 300, cw: 120, ch: 96};          // calendar: 7 x 5 days, header row above
const cell = (d) => [CAL.x + ((d - 1) % 7) * CAL.cw, CAL.y + Math.floor((d - 1) / 7) * CAL.ch];
function calendar(t0, o = {}) {
  const {x, y, cw, ch} = CAL;
  stroke(rectPts(x, y - 70, cw * 7, ch * 5 + 70), t0, .5, {b: '2B', w: 1.7, curve: 0});
  stroke([[x, y], [x + cw * 7, y]], t0 + .3, .25, {b: '2B', w: 1.4, curve: 0});
  for (let i = 1; i < 7; i++) stroke([[x + cw * i, y], [x + cw * i, y + ch * 5]], t0 + .35 + i * .03, .2, {b: 'HB', w: 1, curve: 0});
  for (let j = 1; j < 5; j++) stroke([[x, y + ch * j], [x + cw * 7, y + ch * j]], t0 + .5 + j * .03, .2, {b: 'HB', w: 1, curve: 0});
}
const BAR = {x: 120, y: 760, w: 840, h: 160};           // the salary bar (biz → move → no)
const jarPts = (x, y, w, h) => [[x + 26, y], [x, y + 60], [x, y + h], [x + w, y + h], [x + w, y + 60], [x + w - 26, y]];
const jarFill = (x, y, w, h, lvl) => [[x + 10, y + h - (h - 70) * lvl], [x + w - 10, y + h - (h - 70) * lvl], [x + w - 10, y + h - 8], [x + 10, y + h - 8]];
const lerp = (a, b, k) => a + (b - a) * k;
const tween = (t, t0, d) => ease(clamp((t - t0) / d));

function build() {
  const T = window.TIMES, cx = W / 2, c = cue, L = 0.1;          // L: lead a word by 3 frames
  const scene = (from, to, fn) => { const start = items.length; fn(); const its = items.slice(start); its.forEach((it) => (it.sceneFrom = from, it.sceneTo = to)); scenes.push({from, to, items: its}); };

  // 1. claim: MONEY on screen from frame 0, struck through on "money"; TIMING on "timing"
  scene(0, T.month.start - .05, () => {
    group('01-money-struck');
    write('money', cx, 330, 160, -.8, .6, {b: 'HB', w: 2.2});
    stroke([[170, 420], [910, 395]], c('hook', 'money') - L, .3, {b: 'marker', c: CORAL, w: 3.2}); sfx(c('hook', 'money') + .15, 'label');
    group('02-timing');
    write('timing', cx, 620, 160, c('hook', 'timing') - L, .8, {b: '2B', c: INK, w: 3.6}); sfx(c('hook', 'timing') + .5, 'label');
    group('03-clock-optional');
    const k = [cx, 1080, 160];
    stroke(wobble(circlePts(...k, 44), 4, 3), .3, 1.1, {b: '2B', w: 1.6, curve: .5});
    for (let h = 0; h < 12; h++) { const a = h * Math.PI / 6; stroke([[k[0] + 130 * Math.cos(a), k[1] + 130 * Math.sin(a)], [k[0] + 148 * Math.cos(a), k[1] + 148 * Math.sin(a)]], .6 + h * .04, .12, {b: 'HB', w: 1.2}); }
    stroke([[k[0], k[1]], [k[0], k[1] - 110]], 1.1, .3, {b: 'pen', w: 1.8});
    stroke([[k[0], k[1]], [k[0] + 80, k[1] + 30]], 1.3, .3, {b: 'pen', w: 1.8});
    fill({circle: k}, c('hook', 'timing'), 1, {c: AMBER, o: 70});
  });

  // 2. the month (salary lands on the 1st, gone by the 20th) + the leak row; "backwards" reorders the row
  scene(T.month.start - .05, T.biz.start - .05, () => {
    const t0 = T.month.start - .05; sfx(t0, 'jump'); sfx(t0 + .02, 'arrive');
    group('04-calendar'); calendar(t0 - .15);           // already under way on the cut
    group('05-month-drains');
    const [ax, ay] = cell(1);
    fill(rectPts(ax + 6, ay + 6, CAL.cw - 12, CAL.ch - 12), c('month', 'first') - L, .4, {c: AMBER, o: 230});
    for (let d = 2; d <= 19; d++) { const [x, y] = cell(d); fill(rectPts(x + 8, y + 8, CAL.cw - 16, CAL.ch - 16), c('month', 'first') + .35 + d * .055, .25, {c: AMBER, o: Math.max(30, 210 - d * 10), texture: .3}); }
    group('06-twentieth-circled');
    const [bx, by] = cell(20);
    stroke(wobble(circlePts(bx + CAL.cw / 2, by + CAL.ch / 2, 58, 36), 3, 2), c('month', 'twentieth') - L, .45, {b: 'marker', c: CORAL, w: 2.6, curve: .5}); sfx(c('month', 'twentieth') + .3, 'label');
    stroke([[bx + 18, by + 14], [bx + CAL.cw - 18, by + CAL.ch - 14]], c('month', 'gone') - L, .2, {b: 'marker', c: CORAL, w: 2.8});
    stroke([[bx + CAL.cw - 18, by + 14], [bx + 18, by + CAL.ch - 14]], c('month', 'gone') + .1, .2, {b: 'marker', c: CORAL, w: 2.8});
    // the leak row: rent, food, the unplanned, and last a single drop called savings
    group('07-spending-order');
    const slotX = [210, 420, 630, 860], Y = 1090;
    const tb = c('back', 'backwards') - L;                               // the reorder: savings moves to the front
    const at = (slot, t) => { if (t < tb) return slotX[slot]; const k = tween(t, tb, .6); return lerp(slotX[slot], slotX[slot === 3 ? 0 : slot + 1], k); };
    const shift = (fn, slot) => (t) => fn(at(slot, t));
    stroke([[120, Y + 120], [960, Y + 120]], c('leak', 'rent') - .3, .4, {b: 'HB', w: 1.2, curve: 0});
    const house = (x) => [[x - 60, Y + 80], [x - 60, Y + 10], [x, Y - 45], [x + 60, Y + 10], [x + 60, Y + 80], [x - 60, Y + 80]];
    const door = (x) => [[x - 15, Y + 80], [x - 15, Y + 40], [x + 15, Y + 40], [x + 15, Y + 80]];
    const bowl = (x) => arc(x, Y + 20, 75, 55, 0, 180, 16).concat([[x - 75, Y + 20], [x + 75, Y + 20]]);
    const steam = (x) => [[x - 15, Y - 50], [x - 5, Y - 10]];
    const q = (x) => lettering('?', x, Y - 50, 130)[0], qd = (x) => lettering('?', x, Y - 50, 130)[1];
    stroke(shift(house, 0), c('leak', 'rent') - L, .45, {b: 'pen', w: 1.8, curve: .1}); stroke(shift(door, 0), c('leak', 'rent') + .2, .2, {b: 'pen', w: 1.6});
    stroke(shift(bowl, 1), c('leak', 'food') - L, .4, {b: 'pen', w: 1.8, curve: .3}); stroke(shift(steam, 1), c('leak', 'food') + .2, .2, {b: 'pen', w: 1.4});
    stroke(shift(q, 2), c('leak', 'things') - L, .45, {b: 'pen', w: 1.8, curve: .3}); stroke(shift(qd, 2), c('leak', 'plan'), .1, {b: 'pen', w: 2});
    fill((t) => ({circle: [at(3, t), Y + 30, 26]}), c('leak', 'savings') - L, .4, {c: AMBER, o: 240}); sfx(c('leak', 'savings') + .2, 'label');
    group('08-savings-label');
    write('savings', 860, Y + 150, 44, c('leak', 'savings'), .6, {b: 'pen', c: INK, w: 1.3});
    // "That's backwards": the drop slides to the front; an arrow shows the move
    sfx(c('back', 'backwards'), 'turn');
    group('09-uturn-optional');
    stroke(arc(535, Y - 40, 330, 120, -10, -170, 24), tb, .6, {b: 'marker', c: CORAL, w: 2.6, curve: .6});
    stroke([[205, Y - 50], [200, Y - 115], [255, Y - 95]].reverse(), tb + .55, .2, {b: 'marker', c: CORAL, w: 2.6});
  });

  // 3. business: costs fill the bar, profit is what's left at the end; then the same bar is your salary
  scene(T.biz.start - .05, T.move.start - .05, () => {
    const t0 = T.biz.start - .05; sfx(t0, 'jump'); sfx(t0 + .02, 'arrive');
    group('10-business-bar');
    const y1 = 400, {x, w, h} = BAR;
    stroke(rectPts(x, y1, w, h), t0 - .15, .45, {b: '2B', w: 1.8, curve: 0});
    const segs = [[0, .38, AMBER_D], [.38, .62, MUTED], [.62, .86, '#A9A091'], [.86, .955, '#C4BBAA']];
    segs.forEach(([a, b, col], i) => fill(rectPts(x + w * a + 6, y1 + 6, w * (b - a) - 12, h - 12), c('biz', 'treats') + i * .3, .4, {c: col, o: 170}));
    group('11-profit-sliver');
    fill(rectPts(x + w * .955 + 4, y1 + 6, w * .045 - 8, h - 12), c('biz', 'end') - L, .35, {c: CORAL, o: 240}); sfx(c('biz', 'end') + .2, 'label');
    stroke([[x + w * .98, y1 + h + 15], [x + w * .9, y1 + h + 90]], c('biz', 'end'), .25, {b: 'pen', c: CORAL, w: 1.6});
    write('profit?', x + w * .66, y1 + h + 100, 70, c('biz', 'end') + .15, .8, {b: 'marker', c: CORAL, w: 1.8});
    group('12-salary-bar');
    stroke(rectPts(x, BAR.y + 300, w, h), c('biz', 'salary') - L, .45, {b: '2B', w: 1.8, curve: 0});
    segs.forEach(([a, b, col], i) => fill(rectPts(x + w * a + 6, BAR.y + 306, w * (b - a) - 12, h - 12), c('biz', 'works') + i * .18, .35, {c: col, o: 150}));
    fill(rectPts(x + w * .955 + 4, BAR.y + 306, w * .045 - 8, h - 12), c('biz', 'way'), .35, {c: CORAL, o: 240});
  });

  // 4. the fix: on payday the slice goes first, into the jar; 15% widens it; the lid goes on
  scene(T.move.start - .05, T.rest.start - .05, () => {
    const t0 = T.move.start - .05; sfx(t0, 'jump');
    const {x, w, h} = BAR, y = 370;                               // the salary bar moves up to the top of the sheet
    group('13-payday-bar');
    stroke(rectPts(x, y, w, h), t0, .35, {b: '2B', w: 1.8, curve: 0});
    const tOut = c('move', 'out') - L, tFif = c('move', 'fifteen') - L;
    const sliceW = (t) => w * lerp(.10, .15, tween(t, tFif, .5));
    fill((t) => rectPts(x + 6 + (t > tOut ? sliceW(t) : 0), y + 6, w - 12 - (t > tOut ? sliceW(t) : 0), h - 12), c('move', 'lands') - L, .45, {c: AMBER, o: 220, bleed: .03}); sfx(c('move', 'lands') - .5, 'arrive');
    group('14-day1-optional');
    write('day 1', x + 10, y - 90, 60, c('move', 'day') - L, .6, {b: 'pen', c: INK, w: 1.4, align: 'left'});
    group('15-slice-into-jar');
    const J = {x: 140, y: 700, w: 300, h: 400};
    stroke(jarPts(J.x, J.y, J.w, J.h), c('move', 'move') - L, .5, {b: '2B', w: 2, curve: .3});
    // the slice falls from the bar into the jar, then becomes its contents
    fill((t) => { const k = tween(t, tOut, .55), sw = sliceW(t), yy = lerp(y + 6, J.y + 40, k), xx = lerp(x + 6, J.x + J.w / 2 - sw / 2, k);
      return t < tOut + .55 ? rectPts(xx, yy, sw, h - 12) : jarFill(J.x, J.y, J.w, J.h, lerp(.42, .6, tween(t, tFif, .5))); }, tOut, .2, {c: AMBER, o: 230});
    stroke([[x + 40, y + h + 15], [J.x + J.w / 2, J.y - 20]], tOut, .45, {b: 'pen', c: CORAL, w: 1.6, curve: .3});
    group('16-ten-percent');
    write('10%', 730, 690, 140, c('move', 'ten') - L, .6, {b: 'marker', c: CORAL, w: 2.6}); sfx(c('move', 'ten') + .35, 'label');
    group('17-fifteen-percent-optional');
    write('15%', 730, 890, 90, c('move', 'fifteen'), .5, {b: 'pen', c: INK, w: 1.5});
    group('18-jar-lid');
    stroke(rectPts(J.x - 15, J.y - 55, J.w + 30, 45), c('move', 'account') - L, .45, {b: 'marker', c: INK, w: 2.6, curve: 0}); sfx(c('move', 'account') + .3, 'label');
    group('19-closed-eye-optional');
    const ex = 730, ey = 1150;
    stroke(arc(ex, ey, 120, 70, 200, 340, 18), c('move', 'look') - L, .4, {b: 'pen', w: 2, curve: .4});
    for (let i = 0; i < 5; i++) stroke([[ex - 90 + i * 45, ey + 50], [ex - 100 + i * 50, ey + 85]], c('move', 'look') + .25 + i * .04, .1, {b: 'pen', w: 1.6});
  });

  // 5. callback: the same calendar, the slice goes first on the 1st, and the money now lasts the month
  scene(T.rest.start - .05, T.year.start - .05, () => {
    const t0 = T.rest.start - .05; sfx(t0, 'jump');
    group('20-calendar-again'); calendar(t0 - 1.2);           // already drawn when the sheet appears
    group('21-month-lasts');
    const [ax, ay] = cell(1);
    fill(rectPts(ax + 6, ay + 6, CAL.cw - 12, CAL.ch - 12), t0, .3, {c: CORAL, o: 200});          // the 1st: the slice, first
    for (let d = 2; d <= 35; d++) { const [x, y] = cell(d); fill(rectPts(x + 8, y + 8, CAL.cw - 16, CAL.ch - 16), c('rest', 'spend') + d * .04, .3, {c: AMBER, o: 150, texture: .3}); }
    sfx(c('rest', 'spend') + 1.4, 'label');
    group('22-save-spend-optional');
    write('save', 300, 900, 80, c('rest', 'spend') - L, .5, {b: 'marker', c: CORAL, w: 2});
    write('spend', 720, 900, 80, c('rest', 'rest'), .5, {b: 'marker', c: AMBER_D, w: 2});
    const sc = []; for (let i = 0; i < 18; i++) sc.push([560 + (i % 2 ? 330 : 0) + Math.sin(i) * 16, 1030 + i * 13]);
    stroke(sc, c('rest', 'guilt') - .2, .6, {b: 'HB', w: 1.3, curve: .5});
    stroke([[150, 1270], [930, 1270]], c('rest', 'whole') - L, .4, {b: 'marker', c: INK, w: 2.2, curve: 0});
  });

  // 6. a year: twelve paydays, twelve jars fill; options grow out of them
  scene(T.year.start - .05, T.no.start - .05, () => {
    const t0 = T.year.start - .05; sfx(t0, 'jump'); sfx(t0 + .02, 'arrive');
    group('23-twelve-jars');
    const tO = c('year', 'options');
    const J = [];
    for (let m = 0; m < 12; m++) {
      const x = 150 + (m % 4) * 210, y = 280 + Math.floor(m / 4) * 220, w = 150, h = 170; J.push([x, y, w, h]);
      const t = t0 - .2 + m * ((c('year', 'fortune') - t0) / 12);            // first jar on the cut: no blank sheet
      stroke(jarPts(x, y, w, h), t, .3, {b: 'HB', w: 1.5, curve: .3});
      fill(jarFill(x, y, w, h, .6), t + .15, .35, {c: AMBER, o: 200});
    }
    group('24-options');
    for (const [k, [x, y, w, h]] of J.slice(8).entries())
      stroke([[x + w / 2, y + h + 8], [x + w / 2 + (k - 1.5) * 30, y + h + 60], [x + w / 2 + (k - 1.5) * 90, y + h + 130]], tO - L + k * .06, .5, {b: 'pen', w: 1.7, curve: .5});
    write('options', cx, 1060, 100, tO - L, .7, {b: '2B', c: INK, w: 3.2}); sfx(tO + .4, 'label');
    sfx(T.year.end + .5, 'payoff');
  });

  // 7. the stake: the salary stops, the jar stays full, the offer, and the NO you can afford
  scene(T.no.start - .05, 1e9, () => {
    const t0 = T.no.start - .05; sfx(t0, 'jump');
    group('25-salary-stops');
    const {x, w, h} = BAR, y = 290;
    stroke(rectPts(x, y, w, h), t0, .35, {b: '2B', w: 1.8, curve: 0});
    fill(rectPts(x + 6, y + 6, w - 12, h - 12), t0, .3, {c: AMBER, o: 220, bleed: .03, until: c('no', 'gone') - L, fade: .5});
    stroke([[x - 10, y + h / 2], [x + w + 10, y + h / 2]], c('no', 'gone'), .35, {b: 'marker', c: CORAL, w: 2.6}); sfx(c('no', 'gone') + .2, 'label');
    group('26-jar-stays-full');
    const J = {x: 80, y: 620, w: 250, h: 400};
    stroke(jarPts(J.x, J.y, J.w, J.h), t0 + .2, .45, {b: '2B', w: 2, curve: .3});
    stroke(rectPts(J.x - 14, J.y - 52, J.w + 28, 42), t0 + .5, .3, {b: 'marker', c: INK, w: 2.6, curve: 0});
    fill(jarFill(J.x, J.y, J.w, J.h, .75), c('no', 'account') - L, .5, {c: AMBER, o: 240}); sfx(c('no', 'account') + .3, 'label');
    group('27-offer-letter');
    const lx = 400, ly = 560, lw = 580, lh = 680;
    stroke(rectPts(lx, ly, lw, lh), c('no', 'taking') - L, .45, {b: '2B', w: 1.8, curve: 0}); sfx(c('no', 'taking') - .4, 'arrive');
    for (let i = 0; i < 4; i++) stroke([[lx + 50, ly + 80 + i * 55], [lx + lw - 50 - (i % 3) * 70, ly + 80 + i * 55]], c('no', 'whatever#2') + i * .08, .18, {b: 'HB', w: 1.1, curve: 0});
    stroke([[lx + 330, ly + lh - 60], [lx + 370, ly + lh - 90], [lx + 410, ly + lh - 50], [lx + 480, ly + lh - 80]], c('no', 'offer'), .4, {b: 'pen', w: 1.6, curve: .6});
    group('28-no');
    const tN = c('no', 'no') - L;
    write('no', lx + lw / 2, ly + 300, 250, tN, .45, {b: 'marker', c: CORAL, w: 4.4}); sfx(tN + .1, 'label');
    write('no', lx + lw / 2 + 3, ly + 302, 250, tN + .05, .45, {b: 'marker', c: CORAL, w: 3.6});     // second pass: full strength, like the 10%
    sfx(END - .3, 'ending');               // the hit lands just before the cut and is cut with it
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
  for (const it of its) drawItem(it, t, boil);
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
