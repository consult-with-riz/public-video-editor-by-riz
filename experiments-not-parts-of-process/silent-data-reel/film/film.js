// test-15 "Your €10,000 is now €6,473": GSAP kinetic type + one three.js hero (100 plain €100 notes), frame by frame.
// window.film.drawAt(t, {group, alpha}) seeks everything to t seconds; capture.mjs screenshots it.
// Every number comes from numbers.json (Eurostat HICP, Estonia, Jan 2021 - Oct 2026). Copy lives in COPY (critic v1 applied).
import * as THREE from 'three';
gsap.registerPlugin(SplitText);
const DATA = await (await fetch('/film/numbers.json')).json();
const CREAM = '#F1EBDE', CORAL = '#EA6A47';
const eur = (v) => '€' + v.toLocaleString('en-US');
const LAST = DATA.last_month;
const months = Object.keys(DATA.real_value).filter((k) => k >= '2021-01' && k <= LAST).sort();
const NM = months.length;                                   // 70 months, Jan 2021 - Oct 2026
const VAL = months.map((m) => DATA.real_value[m]);
const COUNT = VAL.map((v) => Math.round(v / 100));          // notes left; it goes back up in some months (real data)
const MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const lastLabel = (() => { const [y, m] = LAST.split('-'); return ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][+m - 1] + ' ' + y; })();

// ------------------------------------------------------------------ timing (seconds) and copy
const BEAT = window.BEAT = JSON.parse(new URLSearchParams(location.search).get('t') || 'null');   // optional overrides from beats
const T = window.T = Object.assign({
  hook: [0, 3.0], still: [3.0, 6.0], turn: [6.0, 8.6], run: [6.0, 20.0], hero: [0, 21.5],
  payoff: [21.5, 25.6], why: [25.6, 29.6], close: [29.6, 33.0], END: 33.0,
}, BEAT || {});
const COPY = window.COPY = {
  hook: eur(10000), hookMeta: 'January 2021, Estonia. Current account, 0% interest.',
  still: ['Today your bank app', 'still says €10,000.'], stillWord: 'still',
  turn: ['Nobody took a cent.', 'It still got smaller.'],
  heroUnit: '100 notes × €100, in 2021 money',
  aside: '2022: prices up ' + DATA.dec_to_dec_2022_pct + '% in one year.',
  payoff: eur(DATA.real_value[LAST]), payoffSub: ['Today your €10,000 buys', 'what ' + eur(DATA.real_value[LAST]) + ' did in 2021.'],
  why: ['Prices in Estonia', '+' + DATA.prices_rise_pct + '%', 'since January 2021'],
  close: ['Your bank app will never', 'show you this number.'],
  source: 'Source: Eurostat HICP, Estonia, Jan 2021 – ' + lastLabel,
};

// ------------------------------------------------------------------ DOM
const stage = document.getElementById('stage');
const groups = [];
function group(name, from, to) { const el = document.createElement('div'); el.className = 'g'; el.dataset.group = name; stage.appendChild(el); groups.push({name, from, to, el}); return el; }
function text(parent, cls, html, y, size, extra = '') {
  const d = document.createElement('div'); d.className = 't ' + cls; d.innerHTML = html;
  d.style.cssText = `top:${y}px;font-size:${size}px;line-height:1.12;${extra}`; parent.appendChild(d); return d;
}
const tl = gsap.timeline({paused: true});
const rise = (els, at, stagger = .07) => tl.from(els, {yPercent: 70, opacity: 0, duration: .55, ease: 'power3.out', stagger}, at);
const out = (els, at) => tl.to(els, {y: -40, opacity: 0, duration: .3, ease: 'power2.in'}, at);
const mono = 'font-family:"Geist Mono";letter-spacing:.02em;color:#A9A395';

// hero first (it sits behind the text): the notes, then the clock + live value once the run starts
const gHero = group('02-banknotes-3d', ...T.hero);
const canvas = document.createElement('canvas'); canvas.id = 'three'; canvas.width = 1080; canvas.height = 1920; gHero.appendChild(canvas);
const clock = text(gHero, 'mont', 'JAN 2021', 450, 104, 'font-weight:900;letter-spacing:-.01em');
const live = text(gHero, 'mont', eur(10000), 580, 72, 'font-weight:800');
const unit = text(gHero, '', COPY.heroUnit, 1420, 30, mono);
tl.from([clock, live], {opacity: 0, y: 24, duration: .45, ease: 'power3.out', stagger: .08}, T.run[0]);
tl.from(unit, {opacity: 0, duration: .6}, .4);
out([clock, live], T.payoff[0] - .3);
tl.to([canvas, unit], {opacity: .4, duration: .4, ease: 'power2.out'}, T.payoff[0] - .2);
tl.to([canvas, unit], {opacity: 0, duration: .35, ease: 'power2.in'}, T.why[0] - .3);
tl.to([canvas, unit], {opacity: 1, duration: .5, ease: 'power2.out'}, T.close[0]);

// 1. hook: readable in frame 1
const gHook = group('01-hook-10000', ...T.hook);
const hook = text(gHook, 'mont', COPY.hook, 270, 215, 'font-weight:900;letter-spacing:-.02em');
const hookMeta = text(gHook, 'mont muted', COPY.hookMeta, 535, 30, 'font-weight:600');
tl.fromTo(hook, {scale: 1.1}, {scale: 1, duration: .45, ease: 'expo.out'}, 0); tl.to(hook, {scale: .97, duration: 2.5, ease: 'none'}, .45);
tl.from(hookMeta, {opacity: 0, y: 16, duration: .4, ease: 'power3.out'}, .25);
out([hook, hookMeta], T.hook[1] - .3);

// 3. "still says €10,000"
const gStill = group('03-bank-app-still-says', ...T.still);
const still = text(gStill, 'mont', COPY.still.join('<br>'), 230, 74, 'font-weight:800');
const sw = new SplitText(still, {type: 'words'}).words;
sw.forEach((w) => { if (w.textContent.replace(/\W/g, '') === COPY.stillWord) w.classList.add('coral'); });
rise(sw, T.still[0]); out(still, T.still[1] - .3);

// 4. the turn (Fraunces, the human line); the run starts under it
const gTurn = group('04-nobody-took-a-cent', ...T.turn);
const turn = text(gTurn, 'fr', COPY.turn.join('<br>'), 230, 76, 'font-weight:400');
rise(new SplitText(turn, {type: 'words'}).words, T.turn[0] + .05, .09); out(turn, T.turn[1] - .3);

// ------------------------------------------------------------------ month clock: 2022 gets the most time, hold before the payoff
const W = months.map((m) => m.startsWith('2022') ? 1.9 : .7);
const cum = [0]; W.forEach((w) => cum.push(cum[cum.length - 1] + w));
const monthTime = (i) => T.run[0] + (cum[i] / cum[NM]) * (T.run[1] - T.run[0]);
function monthAt(t) { if (t < T.run[0]) return 0; const u = Math.min(1, (t - T.run[0]) / (T.run[1] - T.run[0])) * cum[NM];
  let i = 0; while (i < NM - 1 && cum[i + 1] <= u) i++; return i; }
window.YEAR_TICKS = [12, 24, 36, 48, 60].map(monthTime);
T.aside = [Math.max(monthTime(12), T.turn[1] + .1), monthTime(24) + .6];

const gAside = group('05-2022-aside-optional', ...T.aside);
const asideT = text(gAside, 'fr', COPY.aside, 300, 58, 'font-weight:600;color:' + CORAL);
rise(new SplitText(asideT, {type: 'words'}).words, T.aside[0], .06); out(asideT, T.aside[1] - .3);

// 6. payoff
const gPay = group('06-payoff-' + DATA.real_value[LAST], ...T.payoff);
const pay = text(gPay, 'mont coral', COPY.payoff, 190, 270, 'font-weight:900;letter-spacing:-.02em');
const paySub = text(gPay, 'mont', COPY.payoffSub.join('<br>'), 495, 50, 'font-weight:700');
tl.fromTo(pay, {scale: 1.18, opacity: 0}, {scale: 1, opacity: 1, duration: .35, ease: 'expo.out'}, T.payoff[0]);
rise(paySub, T.payoff[0] + .35); out([pay, paySub], T.payoff[1] - .3);

// 7. why + the price index line
const gWhy = group('07-prices-up-' + String(DATA.prices_rise_pct).replace('.', '-'), ...T.why);
const why1 = text(gWhy, 'mont muted', COPY.why[0], 400, 54, 'font-weight:700');
const why2 = text(gWhy, 'mont', COPY.why[1], 470, 210, 'font-weight:900;letter-spacing:-.02em');
const why3 = text(gWhy, 'mont muted', COPY.why[2], 710, 54, 'font-weight:700');
rise([why1, why2, why3], T.why[0], .1); out([why1, why2, why3], T.why[1] - .3);
const gLine = group('08-price-index-line', ...T.why);
const idx = months.map((m) => DATA.index[m]); const lo = Math.min(...idx), hi = Math.max(...idx);
const X0 = 140, X1 = 940, Y0 = 1300, Y1 = 900;
const pts = idx.map((v, i) => [X0 + (X1 - X0) * i / (NM - 1), Y0 - (Y0 - Y1) * (v - lo) / (hi - lo)]);
const svgNS = 'http://www.w3.org/2000/svg'; const svg = document.createElementNS(svgNS, 'svg'); svg.setAttribute('viewBox', '0 0 1080 1920'); svg.setAttribute('width', 1080); svg.setAttribute('height', 1920);
const attrs = (el, o) => { Object.entries(o).forEach(([k, v]) => el.setAttribute(k, v)); return el; };
const base = attrs(document.createElementNS(svgNS, 'line'), {x1: X0, x2: X1, y1: Y0 + 30, y2: Y0 + 30, stroke: '#5E6B64', 'stroke-width': 2});
const path = attrs(document.createElementNS(svgNS, 'polyline'), {points: pts.map((p) => p.join(',')).join(' '), fill: 'none', stroke: CREAM, 'stroke-width': 6, 'stroke-linejoin': 'round', 'stroke-linecap': 'round'});
const dot = attrs(document.createElementNS(svgNS, 'circle'), {r: 13, fill: CORAL});
const yrs = [2021, 2022, 2023, 2024, 2025, 2026].map((y, i) => { const tx = attrs(document.createElementNS(svgNS, 'text'), {x: X0 + (X1 - X0) * (i * 12) / (NM - 1), y: Y0 + 80, fill: '#A9A395', 'font-family': 'Geist Mono', 'font-size': 30, 'text-anchor': 'middle'}); tx.textContent = y; return tx; });
svg.append(base, path, dot, ...yrs); gLine.appendChild(svg);
const L = path.getTotalLength(); path.style.strokeDasharray = L;
const draw = {p: 0}; tl.fromTo(draw, {p: 0}, {p: 1, duration: 2.6, ease: 'power2.inOut', onUpdate: () => {
  path.style.strokeDashoffset = L * (1 - draw.p); const q = path.getPointAtLength(L * draw.p); dot.setAttribute('cx', q.x); dot.setAttribute('cy', q.y); }}, T.why[0] + .3);
tl.from([base, ...yrs], {opacity: 0, duration: .4}, T.why[0] + .2); out(svg, T.why[1] - .3);

// 9. close: hard cut at END (no exit); "this number" hands back to €10,000 in frame 1
const gClose = group('09-close-bank-app', ...T.close);
const close = text(gClose, 'mont', COPY.close.join('<br>'), 200, 64, 'font-weight:800');
const closeNum = text(gClose, 'mont coral', COPY.payoff, 400, 170, 'font-weight:900;letter-spacing:-.02em');
tl.from(closeNum, {opacity: 0, scale: 1.1, duration: .4, ease: 'expo.out'}, T.close[0] + .55);
const cw = new SplitText(close, {type: 'words'}).words; cw.slice(-2).forEach((w) => w.classList.add('coral'));
rise(cw, T.close[0], .08);

// 10. source line, from when the data starts moving to the end (above Instagram's buttons)
const gSrc = group('10-source-line', T.run[0], T.END);
const src = text(gSrc, '', COPY.source, 1500, 28, mono);
tl.from(src, {opacity: 0, duration: .5}, T.run[0] + .3);
tl.set({}, {}, T.END);

// ------------------------------------------------------------------ three.js: 100 plain €100 notes (no ECB design), 5 x 20
const renderer = new THREE.WebGLRenderer({canvas, antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false); renderer.setClearColor(0x000000, 0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(32, 1080 / 1920, .1, 300);
scene.add(new THREE.HemisphereLight(0xfff1dc, 0x22332c, 1.2));
const key = new THREE.DirectionalLight(0xffe6c4, 2.2); key.position.set(-8, 18, 6); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, {left: -12, right: 12, top: 12, bottom: -12}); key.shadow.radius = 5; scene.add(key);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({opacity: .32}));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
function noteTexture() {                                   // plain green paper, a lighter frame, "100" in two corners
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#6F9471'; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = '#A9C3A2'; g.lineWidth = 8; g.strokeRect(18, 18, 476, 220);
  g.fillStyle = '#58795A'; g.beginPath(); g.ellipse(330, 128, 70, 70, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#E8F0E2'; g.font = '900 64px Montserrat'; g.fillText('100', 40, 92); g.font = '900 44px Montserrat'; g.fillText('100', 380, 222);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
}
await document.fonts.load('900 64px Montserrat');
const TEX = noteTexture();
const NW = 1.32, ND = .66, COLS = 5, ROWS = 20, GX = .1, GZ = .08;
const noteGeo = new THREE.BoxGeometry(NW, .012, ND);
const coralC = new THREE.Color(CORAL), white = new THREE.Color(0xffffff);
const notes = [];                                          // rank r: 0 = back-left ... 99 = front-right; front notes go first
for (let r = 0; r < 100; r++) {
  const row = Math.floor(r / COLS), col = r % COLS;
  const top = new THREE.MeshStandardMaterial({map: TEX, roughness: .85, metalness: 0, transparent: true, color: white.clone()});
  const side = new THREE.MeshStandardMaterial({color: 0x5d7f5f, roughness: .9, transparent: true});
  const n = new THREE.Mesh(noteGeo, [side, side, top, side, side, side]); n.castShadow = true; n.receiveShadow = true;
  const x = (col - (COLS - 1) / 2) * (NW + GX), z = (row - (ROWS - 1) / 2) * (ND + GZ);
  n.position.set(x + Math.sin(r * 12.9) * .03, .01 + (r % 3) * .002, z + Math.cos(r * 7.1) * .025);
  n.rotation.y = Math.sin(r * 3.7) * .035;
  // the empty place it leaves: a faint coral outline on the table, so the loss reads as missing notes, not a smaller grid
  const gm = new THREE.LineBasicMaterial({color: CORAL, transparent: true, opacity: 0});
  const gp = [[-NW / 2, -ND / 2], [NW / 2, -ND / 2], [NW / 2, ND / 2], [-NW / 2, ND / 2]].map(([a, b]) => new THREE.Vector3(a, 0, b));
  const ghost = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(gp), gm);
  ghost.position.set(n.position.x, .004, n.position.z); ghost.rotation.y = n.rotation.y; scene.add(ghost);
  const fm = new THREE.MeshBasicMaterial({color: CORAL, transparent: true, opacity: 0, depthWrite: false});
  const fill = new THREE.Mesh(new THREE.PlaneGeometry(NW * .96, ND * .92), fm); fill.rotation.x = -Math.PI / 2;
  fill.position.set(n.position.x, .003, n.position.z); fill.rotation.z = -n.rotation.y; scene.add(fill);
  n.userData = {home: n.position.clone(), rot: n.rotation.y, mats: [top, side], ghost: gm, fill: fm}; scene.add(n); notes.push(n);
}
const present = (r, i) => r < COUNT[i];
function noteState(r, t, mi) {                             // [present?, progress of its last change 0..1]
  let j = mi; while (j > 0 && present(r, j) === present(r, j - 1)) j--;
  if (j === 0) return [present(r, 0), 1];
  return [present(r, mi), Math.min(1, Math.max(0, (t - monthTime(j)) / .55))];
}
function three(t) {
  const u = Math.min(1, t / T.run[1]);
  const push = Math.min(1, t / 3.2), ep = 1 - Math.pow(1 - push, 3); const ang = -.12 + .24 * u, dist = 44 - 8 * ep, h = 25.7 - 4.7 * ep;
  cam.position.set(Math.sin(ang) * dist, h, Math.cos(ang) * dist); cam.lookAt(0, 0, -.5); cam.setViewOffset(1080, 1920, 0, 20, 1080, 1920);
  const mi = monthAt(t);
  for (let r = 0; r < 100; r++) {
    const n = notes[r], {home, rot, mats, ghost} = n.userData; const [on, p] = noteState(r, t, mi);
    const g = on ? (p < 1 ? 1 - p : 0) : Math.min(1, p * 1.5); ghost.opacity = .8 * g; n.userData.fill.opacity = .16 * g;
    if (on) {                                              // present (and, if it just came back, fading in)
      n.visible = true; n.position.copy(home); n.rotation.set(0, rot, 0);
      mats.forEach((m) => m.opacity = p); mats[0].color.copy(white);
    } else {                                               // leaving: lift, tint coral, fade
      n.visible = p < 1; const e = p * p;
      n.position.set(home.x, home.y + 1.6 * Math.sin(p * Math.PI * .5), home.z + .8 * e); n.rotation.set(-.6 * e, rot, .25 * e);
      mats.forEach((m) => m.opacity = 1 - e); mats[0].color.copy(white).lerp(coralC, Math.min(1, p * 2.5));
    }
  }
  renderer.render(scene, cam);
  const [y, mo] = months[mi].split('-');
  clock.textContent = MON[+mo - 1] + ' ' + y; live.textContent = eur(t < T.run[0] ? 10000 : VAL[mi]);
}

// ------------------------------------------------------------------ the frame API
window.film = {
  END: T.END, T, groups: groups.map(({name, from, to}) => ({name, from, to})),
  drawAt(t, opt = {}) {
    document.documentElement.classList.toggle('alpha', !!opt.alpha);
    tl.seek(Math.min(t, T.END - .001), false);
    for (const g of groups) g.el.style.visibility = (t >= g.from && t < g.to && (!opt.group || opt.group === g.name)) ? 'visible' : 'hidden';
    if (t >= T.hero[0] && t < T.hero[1] && (!opt.group || opt.group === '02-banknotes-3d')) three(t);
    return true;
  },
};
await document.fonts.ready; TEX.needsUpdate = true;
window.film.ready = true; console.log('film: ready', groups.length, 'groups');
