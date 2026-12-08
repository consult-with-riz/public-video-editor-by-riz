// Vox-style motion graphics: paper, ink, one accent, shapes that build an idea. Used only where a graphic shows
// something the footage can't (scale, geography, comparison). Brand colours and type from Brand.tsx.
import {AbsoluteFill, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {geoOrthographic, geoPath, geoInterpolate, geoDistance} from 'd3-geo';
import {feature} from 'topojson-client';
import {C, DISPLAY, SERIF, ease, easeOutIn} from './Brand';
import type {Graphic, Plan} from './types';
import landTopo from './land-110m.json';

const cue = (g: Graphic, n: string, d = 0) => g.cues?.[n] ?? d;

// paper: cream with a little grain, the Vox explainer surface
export const Paper: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: C.paper}}>
    <svg width="100%" height="100%" style={{position: 'absolute', opacity: 0.18, mixBlendMode: 'multiply'}}>
      <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" /></filter>
      <rect width="100%" height="100%" filter="url(#grain)" />
    </svg>
  </AbsoluteFill>
);

// entrance / exit for full-screen scenes: a paper sheet wipes up, and down again
export const useSheet = (g: Graphic) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const inP = ease(t, 0, 0.45);
  const out = 1 - easeOutIn(t, g.dur, 0.35);
  return {t, clip: `inset(${(1 - inP) * 100}% 0 ${out * 100}% 0)`};
};

export const Highlight: React.FC<{text: string; p: number; size: number; serif?: boolean}> = ({text, p, size, serif}) => (
  <span style={{position: 'relative', display: 'inline-block', padding: '0 10px'}}>
    <span style={{position: 'absolute', left: 0, right: 0, top: '55%', height: '40%', background: C.coral, opacity: 0.85,
      transformOrigin: 'left', transform: `scaleX(${p}) skewX(-8deg)`}} />
    <span style={{position: 'relative', fontFamily: serif ? SERIF : DISPLAY, fontStyle: serif ? 'italic' : 'normal', fontWeight: serif ? 600 : 900,
      fontSize: size, color: C.ink, letterSpacing: serif ? 0 : '-0.03em'}}>{text}</span>
  </span>
);

// ------------------------------------------------------------------ map: from Tallinn to the world
const CITIES: Record<string, [number, number]> = {
  tallinn: [24.75, 59.44], paris: [2.35, 48.86], london: [-0.13, 51.51], states: [-74.0, 40.71], japan: [139.69, 35.69],
};
const LABEL: Record<string, string> = {paris: 'paris', london: 'london', states: 'the states', japan: 'japan'};

export const VoxMap: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, clip} = useSheet(g);
  const W = p.format.width, H = p.format.height;
  const order = ['paris', 'london', 'states', 'japan'];
  // the globe turns to follow the conversation: Europe, then west to the States, then east to Japan
  const keys: [number, number, number][] = [[0, -18, -48], [cue(g, 'states', 99) - 0.1, 30, -42], [cue(g, 'japan', 99) - 0.1, -80, -42]];
  let rot: [number, number] = [keys[0][1], keys[0][2]];
  for (let i = 1; i < keys.length; i++) {
    const q = ease(t, keys[i][0], 0.7);
    if (q > 0) rot = [rot[0] + (keys[i][1] - rot[0]) * q, rot[1] + (keys[i][2] - rot[1]) * q];
  }
  const R = W * 0.44, cx = W / 2, cy = H * 0.47;
  const zoomIn = 1.35 - 0.35 * ease(t, cue(g, 'states', 99) - 0.1, 0.8);
  const proj = geoOrthographic().rotate([rot[0], rot[1]]).translate([cx, cy]).scale(R * zoomIn).clipAngle(90);
  const path = geoPath(proj);
  const land = feature(landTopo as any, (landTopo as any).objects.land) as any;
  const centre: [number, number] = [-rot[0], -rot[1]];
  const visible = (ll: [number, number]) => geoDistance(ll, centre) < Math.PI / 2 - 0.05;
  const pulse = 1 + 0.6 * ((t * 1.2) % 1);
  const home = proj(CITIES.tallinn)!;
  return (
    <AbsoluteFill style={{clipPath: clip}}>
      <Paper />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <circle cx={cx} cy={cy} r={R * zoomIn} fill={C.cream} stroke={C.ink} strokeWidth={4} />
        <path d={path(land) ?? ''} fill={C.ink} opacity={0.9} />
        {order.map((k) => {
          const at = cue(g, k, 99);
          const q = ease(t, at - 0.05, 0.6);
          if (q <= 0) return null;
          const interp = geoInterpolate(CITIES.tallinn, CITIES[k]);
          const line = {type: 'LineString', coordinates: Array.from({length: 30}, (_, i) => interp((i / 29) * q))} as any;
          const end = proj(CITIES[k]);
          return (
            <g key={k}>
              <path d={path(line) ?? ''} fill="none" stroke={C.coral} strokeWidth={7} strokeLinecap="round" />
              {end && visible(CITIES[k]) && q > 0.95 ? <circle cx={end[0]} cy={end[1]} r={11} fill={C.coral} stroke={C.ink} strokeWidth={3} /> : null}
            </g>
          );
        })}
        {visible(CITIES.tallinn) ? (
          <>
            <circle cx={home[0]} cy={home[1]} r={14 * pulse} fill="none" stroke={C.coral} strokeWidth={4} opacity={2 - pulse} />
            <circle cx={home[0]} cy={home[1]} r={13} fill={C.coral} stroke={C.ink} strokeWidth={3} />
          </>
        ) : null}
      </svg>
      {['tallinn', ...order].map((k) => {
        const at = k === 'tallinn' ? 0.25 : cue(g, k, 99) + 0.4;
        const q = ease(t, at, 0.35);
        const pt = proj(CITIES[k]);
        const latest = order.filter((o) => t >= cue(g, o, 99) + 0.4).pop();
        const show = k === latest || (k === 'tallinn' && (!latest || latest === 'paris'));   // one label at a time, no pile-ups
        if (q <= 0 || !pt || !visible(CITIES[k]) || !show) return null;
        const left = pt[0] > cx;
        return (
          <div key={k} style={{position: 'absolute', top: pt[1] - (k === 'tallinn' ? 110 : -20), left: left ? undefined : pt[0] - 40, right: left ? W - pt[0] - 40 : undefined,
            transform: `scale(${0.6 + 0.4 * q}) rotate(${left ? 3 : -3}deg)`, opacity: q}}>
            <div style={{background: k === 'tallinn' ? C.cream : C.coral, border: `4px solid ${C.ink}`, borderRadius: 12, boxShadow: `5px 6px 0 ${C.ink}`,
              padding: '0 18px 6px', fontFamily: k === 'tallinn' ? DISPLAY : SERIF, fontStyle: k === 'tallinn' ? 'normal' : 'italic',
              fontWeight: k === 'tallinn' ? 900 : 600, fontSize: k === 'tallinn' ? 56 : 54, color: C.ink, letterSpacing: k === 'tallinn' ? '-0.03em' : 0}}>
              {k === 'tallinn' ? 'tallinn' : LABEL[k]}
            </div>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 0, right: 0, top: cy + R * zoomIn + 40, textAlign: 'center', opacity: ease(t, 0.3, 0.4)}}>
        <span style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 60, color: C.ink}}>where art changes hands</span>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ dots: collectors, then one institution
// mode 'collectors': 300 dots fill a grid in a wave, the count lands. mode 'institution': the dots compress into a
// corner and one big block lands beside them: a single institution holds what many collectors do.
export const VoxDots: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, clip} = useSheet(g);
  const W = p.format.width, H = p.format.height;
  const inst = g.props?.mode === 'institution';
  const cols = 15, rows = 20, n = cols * rows, gap = 58;
  const gx = (W - (cols - 1) * gap) / 2, gy = 560;
  const fill = ease(t, 0.15, 1.1);
  const squeeze = inst ? ease(t, 0.1, 0.5) : 0;
  const block = inst ? ease(t, cue(g, 'block', 0.55), 0.35) : 0;
  const slam = inst ? Math.max(0, 1 - (t - cue(g, 'block', 0.55)) / 0.25) : 0;
  const head = inst ? 'first institution' : `${Math.round(300 * (inst ? 1 : fill))}+`;
  return (
    <AbsoluteFill style={{clipPath: clip}}>
      <Paper />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        {Array.from({length: n}).map((_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          const order = (r * 0.9 + Math.abs(c - cols / 2)) / (rows + cols / 2);
          const q = inst ? 1 : ease(t, 0.15 + order * 0.9, 0.18);
          if (q <= 0) return null;
          const x0 = gx + c * gap, y0 = gy + r * gap;
          const lx = 70 + c * 30, ly = gy + 60 + r * 30;           // the left-half grid
          const x = x0 + (lx - x0) * squeeze, y = y0 + (ly - y0) * squeeze;
          return <circle key={i} cx={x} cy={y} r={(inst ? 15 - 6 * squeeze : 15) * (0.4 + 0.6 * q)} fill={(i % 37 === 0 && !inst) ? C.coral : C.ink} opacity={inst ? 0.55 : 0.9} />;
        })}
        {inst ? (
          <g transform={`translate(${W * 0.76} ${gy + 345}) scale(${(1 + slam * 0.25) * block})`}>
            <rect x={-190} y={-300} width={380} height={600} fill={C.coral} />
            <rect x={-190} y={-300} width={380} height={600} fill="none" stroke={C.ink} strokeWidth={6} />
          </g>
        ) : null}
      </svg>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: p.platform === 'instagram' ? 290 : 90}}>
        {inst ? (
          <div style={{transform: `rotate(-2deg) scale(${0.8 + 0.2 * block})`, opacity: block}}><Highlight text={head} p={block} size={96} serif /></div>
        ) : (
          <>
            <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 200, color: C.ink, letterSpacing: '-0.05em', lineHeight: 0.9}}>{head}</div>
            <div style={{transform: 'rotate(-2deg)', marginTop: 4}}><Highlight text="collectors" p={ease(t, 0.5, 0.4)} size={74} serif /></div>
          </>
        )}
      </AbsoluteFill>
      {inst ? (
        <>
          <div style={{position: 'absolute', left: 70, top: gy + 680, fontFamily: DISPLAY, fontWeight: 900, fontSize: 52, color: C.ink, opacity: squeeze}}>300+ collectors</div>
          <div style={{position: 'absolute', left: W * 0.76 - 190, width: 380, textAlign: 'center', top: gy + 680, fontFamily: DISPLAY, fontWeight: 900, fontSize: 52, color: C.ink, opacity: block}}>+ 1 institution</div>
        </>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ Gen Z sticker title: chunky words, each its own
// sticker with an ink drop-shadow, popping in on a slight overshoot at its own angle
// Plain Instagram text: white, no box, no brand colour, on instantly, so attention stays on the footage.
const PlainText: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const lines: {text: string}[] = g.props?.words ?? [];
  const top = g.props?.y ?? (p.platform === 'instagram' ? 330 : 120);
  return (
    <AbsoluteFill style={{opacity: easeOutIn(t, g.dur, 0.08)}}>
      <div style={{position: 'absolute', top, left: 70, right: 70, textAlign: 'center', fontFamily: '-apple-system, "SF Pro Display", "Helvetica Neue", Arial, sans-serif',
        fontWeight: 700, fontSize: g.props?.size ?? 62, lineHeight: 1.18, color: '#fff', letterSpacing: '-0.01em',
        textShadow: '0 0 1px rgba(0,0,0,0.9), 0 0 3px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.45)'}}>
        {lines.map((l, i) => <div key={i}>{l.text}</div>)}
      </div>
    </AbsoluteFill>
  );
};

// The cover title, to Riz's thumbnail guide: big bold uppercase sans, one colour per word, on from frame 0 (it is
// the cover), off with a quick fade.
const CoverTitle: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const lines: {text: string; colour?: string}[][] = g.props?.lines ?? [];
  return (
    <AbsoluteFill style={{opacity: easeOutIn(t, g.dur, 0.15)}}>
      <div style={{position: 'absolute', top: g.props?.y ?? 250, left: 40, right: 40, textAlign: 'center', fontFamily: DISPLAY, fontWeight: 900,
        fontSize: g.props?.size ?? 132, lineHeight: 1.3, letterSpacing: '-0.01em', textTransform: 'uppercase',
        textShadow: '0 2px 6px rgba(0,0,0,0.35)'}}>
        {lines.map((l, i) => <div key={i}>{l.map((w, j) => <span key={j} style={{color: w.colour ?? '#fff'}}>{(j ? ' ' : '') + w.text}</span>)}</div>)}
      </div>
    </AbsoluteFill>
  );
};

export const Sticker: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  if (g.props?.style === 'plain') return <PlainText p={p} g={g} />;
  if (g.props?.style === 'cover') return <CoverTitle p={p} g={g} />;
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const words: {text: string; serif?: boolean; colour?: string}[] = g.props?.words ?? [];
  const out = easeOutIn(t, g.dur, 0.2);
  const pos = g.props?.position ?? 'upper';
  const top = g.props?.y ?? (pos === 'top' ? (p.platform === 'instagram' ? 280 : 90) : pos === 'mid' ? p.format.height * 0.52 : p.format.height * 0.22);
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', top, left: g.props?.align === 'left' ? 60 : 0, right: g.props?.align === 'left' ? undefined : 0,
        display: 'flex', flexWrap: 'wrap', justifyContent: g.props?.align === 'left' ? 'flex-start' : 'center', gap: 14, maxWidth: p.format.width - 120,
        margin: g.props?.align === 'left' ? 0 : '0 auto'}}>
        {words.map((w, i) => {
          const at = 0.06 * i;
          const d = t - at;
          const s = d < 0 ? 0 : d < 0.09 ? (d / 0.09) * 1.18 : d < 0.18 ? 1.18 - 0.2 * ((d - 0.09) / 0.09) : d < 0.24 ? 0.98 + 0.02 * ((d - 0.18) / 0.06) : 1;
          const rot = (random(`r${g.at}${i}`) - 0.5) * 9;
          const bg = w.colour === 'cream' ? C.cream : w.colour === 'ink' ? C.ink : C.coral;
          const fg = w.colour === 'ink' ? C.cream : C.ink;
          return (
            <div key={i} style={{transform: `scale(${s}) rotate(${rot}deg)`, background: bg, color: fg, padding: w.serif ? '2px 22px 10px' : '4px 22px 8px',
              borderRadius: 14, boxShadow: `6px 7px 0 ${C.ink}`, border: `4px solid ${C.ink}`,
              fontFamily: w.serif ? SERIF : DISPLAY, fontStyle: w.serif ? 'italic' : 'normal', fontWeight: w.serif ? 600 : 900,
              fontSize: g.props?.size ?? 76, letterSpacing: w.serif ? 0 : '-0.035em', lineHeight: 1.05}}>{w.text}</div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ curve: a framework drawn as it is said
// The Dunning-Kruger shape (confidence against knowledge): the whole curve sits faint once the axes draw, then a
// bright line and its dot travel it on the speaker's words: up to the peak, down into the valley. Labels land on
// their words. Lives in the lower part of the frame on an ink fade, so the face above stays clear.
// cues (s, relative): axes, up, peak, stupid, down, valley, despair, sit, you. props: y (top of the plot),
// label ('experts'), flip ('you': the dot's label flips on cue 'you'), recall (true: everything already drawn).
const conf = (u: number) => 0.95 * Math.exp(-(((u - 0.13) / 0.075) ** 2)) + 0.22 - 0.16 * Math.exp(-(((u - 0.42) / 0.1) ** 2)) + 0.7 / (1 + Math.exp(-(u - 0.75) / 0.08));
// ------------------------------------------------------------------ the gap: productivity climbs, pay stays flat
// A full-frame paper cutaway (sibling of the curve). Two lines draw left to right on cue 'draw'; the space between
// them fills and is labelled on cue 'delta' with the speaker's own word. props: {top, bottom, delta, source}.
export const Gap: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, clip} = useSheet(g);
  const W = p.format.width, H = p.format.height;
  const draw = ease(t, cue(g, 'draw', 0.4), 2.2);
  const delta = ease(t, cue(g, 'delta', 2.6), 0.6);
  const x0 = W * 0.12, x1 = W * 0.66, yb = H * 0.74, yt = H * 0.24;      // labels sit right of x1: room for 'productivity' (test-7)
  const prod = (u: number) => yb - (yb - yt) * (0.08 + 0.92 * Math.pow(u, 1.6));      // accelerating climb
  const pay = (u: number) => yb - (yb - yt) * (0.08 + 0.10 * u);                     // barely moves
  const N = 60;
  const pts = (f: (u: number) => number, upto: number) =>
    Array.from({length: Math.max(2, Math.round(N * upto))}, (_, i) => { const u = (i / (N - 1)); return `${x0 + (x1 - x0) * u},${f(u)}`; }).join(' ');
  const nDraw = Math.max(2, Math.round(N * draw));
  const back = Array.from({length: nDraw}, (_, i) => { const u = (nDraw - 1 - i) / (N - 1); return `${x0 + (x1 - x0) * u},${pay(u)}`; }).join(' ');
  const area = `${pts(prod, draw)} ${back}`;
  const fs = H * 0.045;
  const ux = x1, lab = (y: number, txt: string, col: string, o: number) => (
    <text x={ux + W * 0.012} y={y + fs * 0.35} fill={col} opacity={o} style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: fs, letterSpacing: '0.02em'}}>{txt}</text>);
  return (
    <AbsoluteFill style={{clipPath: clip}}>
      <Paper />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <line x1={x0} y1={yb + H * 0.02} x2={x1} y2={yb + H * 0.02} stroke={C.ink} strokeOpacity={0.25} strokeWidth={3} />
        <polygon points={area} fill={C.coral} opacity={0.16 * delta} />
        <polyline points={pts(pay, draw)} fill="none" stroke={C.ink} strokeWidth={H * 0.008} strokeLinecap="round" strokeLinejoin="round" />
        <polyline points={pts(prod, draw)} fill="none" stroke={C.coral} strokeWidth={H * 0.01} strokeLinecap="round" strokeLinejoin="round" />
        {lab(prod(1), g.props?.top ?? 'productivity', C.coral, ease(t, cue(g, 'draw', 0.4) + 2.0, 0.4))}
        {lab(pay(1), g.props?.bottom ?? 'pay', C.ink, ease(t, cue(g, 'draw', 0.4) + 2.0, 0.4))}
        <text x={x0 + (x1 - x0) * 0.62} y={(prod(0.8) + pay(0.8)) / 2 + fs * 0.6} fill={C.ink} opacity={delta}
          style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: fs * 1.5}}>{g.props?.delta ?? 'the delta'}</text>
        {g.props?.source ? <text x={x0} y={H * 0.86} fill={C.ink} opacity={0.55 * draw}
          style={{fontFamily: DISPLAY, fontWeight: 700, fontSize: fs * 0.42, letterSpacing: '0.06em'}}>{g.props.source}</text> : null}
      </svg>
    </AbsoluteFill>
  );
};

export const Curve: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const W = p.format.width, H = p.format.height;
  const top = g.props?.y ?? 1000, x0 = 150, x1 = W - 110, y1 = top + (g.props?.h ?? 300);
  const span = g.props?.extent ?? 0.62;
  const X = (u: number) => x0 + (x1 - x0) * (u / span), Y = (c: number) => y1 - (y1 - top) * (c / 1.2);
  const recall = !!g.props?.recall;
  const k = (n: string, d: number) => (recall ? -1 : cue(g, n, d));
  const inP = recall ? ease(t, 0, 0.3) : ease(t, 0, 0.35);
  const out = easeOutIn(t, g.dur, 0.3);
  // dims while the talk moves off the curve, and comes back up for the callback
  const dim = 1 - 0.25 * ease(t, cue(g, 'dim', 999), 0.4) + 0.25 * ease(t, cue(g, 'you', 999) - 0.35, 0.3);
  const axes = ease(t, k('axes', 0), 0.5);
  const ghost = ease(t, k('axes', 0) + 0.3, 0.5);
  // how far along the curve the bright line has travelled
  // travel is paced evenly with the words (smoothstep), not front-loaded like an entrance: the dot arrives on the word
  const travel = (a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / Math.max(0.4, b - a))); return x * x * (3 - 2 * x); };
  const up = travel(k('up', 0.6), k('peak', 3));
  const down = travel(k('down', 9), k('valley', 14));
  const u = 0.005 + 0.125 * up + 0.29 * down;
  const pts = (a: number, b: number) => Array.from({length: 120}, (_, i) => {
    const v = a + (b - a) * (i / 119);
    return `${X(v).toFixed(1)},${Y(conf(v)).toFixed(1)}`;
  }).join(' ');
  const lab = (n: string) => ease(t, k(n, 99), 0.35);
  const stupid = lab('stupid'), despair = lab('despair'), sit = lab('sit');
  const flip = g.props?.flip ? ease(t, cue(g, 'you', 99), 0.3) : 0;
  const dx = X(u), dy = Y(conf(u));
  const pulse = 1 + 0.35 * Math.max(0, 1 - Math.abs(t - k(flip ? 'you' : 'sit', 99)) / 0.25);
  const word = flip > 0.5 ? (g.props?.flip as string) : (g.props?.label ?? 'experts');
  const wordP = flip > 0 ? Math.abs(flip - 0.5) * 2 : sit;
  const small = {fontFamily: DISPLAY, fontWeight: 800, fontSize: 34, letterSpacing: '0.06em', fill: C.cream, opacity: 0.75 * axes} as const;
  return (
    <AbsoluteFill style={{opacity: inP * out * dim}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: top - 180, height: y1 - top + 320,
        background: `linear-gradient(to bottom, rgba(34,51,44,0) 0%, rgba(34,51,44,0.72) 30%, rgba(34,51,44,0.78) 72%, rgba(34,51,44,0) 100%)`}} />
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <line x1={x0} y1={y1} x2={x0} y2={y1 - (y1 - top + 30) * axes} stroke={C.cream} strokeWidth={5} strokeLinecap="round" />
        <line x1={x0} y1={y1} x2={x0 + (x1 - x0) * axes} y2={y1} stroke={C.cream} strokeWidth={5} strokeLinecap="round" />
        <text x={x0 - 30} y={top + 40} transform={`rotate(-90 ${x0 - 30} ${top + 40})`} textAnchor="end" style={small}>CONFIDENCE</text>
        <text x={x0 + 16} y={y1 + 48} textAnchor="start" style={small}>KNOWLEDGE</text>
        <polyline points={pts(0.005, g.props?.ghost ?? 0.48)} fill="none" stroke={C.cream} strokeWidth={4} strokeDasharray="2 14" strokeLinecap="round" opacity={0.45 * ghost} />
        {u > 0.006 ? <polyline points={pts(0.005, u)} fill="none" stroke={C.cream} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" /> : null}
        <circle cx={dx} cy={dy} r={22 * pulse * ghost} fill={C.coral} stroke={C.ink} strokeWidth={5} />
      </svg>
      <div style={{position: 'absolute', left: X(0.13) + 70, top: Y(conf(0.13)) - 52, transform: `translateY(${(1 - stupid) * 24}px) rotate(-3deg)`,
        opacity: stupid, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 66, color: C.cream, whiteSpace: 'nowrap'}}>mount stupid</div>
      <div style={{position: 'absolute', left: X(0.42) - 250, top: Y(conf(0.42)) + 26, transform: `translateY(${(1 - despair) * 24}px) rotate(-2deg)`,
        opacity: despair, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 62, color: C.cream, whiteSpace: 'nowrap'}}>valley of despair</div>
      <div style={{position: 'absolute', left: dx + 40, top: dy - 108, transform: `scale(${0.85 + 0.15 * wordP})`, transformOrigin: 'left bottom',
        opacity: wordP, fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, color: flip > 0.5 ? C.coral : C.cream, letterSpacing: '-0.02em'}}>{word}</div>
    </AbsoluteFill>
  );
};

export const VoxView: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  switch (g.kind) {
    case 'curve': return <Curve p={p} g={g} />;
    case 'gap': return <Gap p={p} g={g} />;
    case 'vox-map': return <VoxMap p={p} g={g} />;
    case 'vox-dots': return <VoxDots p={p} g={g} />;
    case 'sticker': return <Sticker p={p} g={g} />;
    default: return null;
  }
};
