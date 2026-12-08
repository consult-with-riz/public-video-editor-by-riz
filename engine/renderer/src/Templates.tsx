// The template library for Walk with the Founder, built to the style bible: real material first, marks on the
// footage instead of cards over it, brand type and colour, the site's easing, one move per element.
// Each template takes a Graphic from the plan; times inside come from `cues` (seconds from the graphic's start),
// people positions from `track` (face boxes over time, in output pixels).
import {AbsoluteFill, Img, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DISPLAY, MONO, SERIF, ease, easeOutIn, textShadow} from './Brand';
import type {Graphic, Plan} from './types';

type Box = {x: number; y: number; w: number; h: number};
const cue = (g: Graphic, n: string, d = 0) => g.cues?.[n] ?? d;

// where the people are at time t (seconds into the graphic), interpolated from the planner's track
const peopleAt = (g: Graphic, t: number): Box | null => {
  const tr = (g.props?.track ?? []) as number[][];
  if (!tr.length) return null;
  let i = 0;
  while (i < tr.length - 1 && tr[i + 1][0] <= t) i++;
  const a = tr[i], b = tr[Math.min(i + 1, tr.length - 1)];
  const k = b[0] > a[0] ? Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))) : 0;
  const m = (j: number) => a[j] + (b[j] - a[j]) * k;
  return {x: m(1), y: m(2), w: m(3), h: m(4)};
};

// A hand-drawn stroke: slightly irregular path, drawn on, coral.
const Stroke: React.FC<{d: string; p: number; width?: number; len?: number; colour?: string}> = ({d, p, width = 9, len = 2400, colour = C.coral}) => (
  <path d={d} fill="none" stroke={colour} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
    strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
);

// ------------------------------------------------------------------ mono label (names, places, stats, status)
export const MonoLabel: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const lines: string[] = g.props?.lines ?? [g.props?.text ?? ''];
  const pos = g.props?.position ?? 'bottom-left';
  const out = easeOutIn(t, g.dur, 0.25);
  const rule = ease(t, 0, 0.3);
  const safeTop = p.platform === 'instagram' ? 270 : 90, safeBottom = p.platform === 'instagram' ? 470 : 150;
  const style: React.CSSProperties = pos === 'top-left' ? {top: safeTop, left: 60} : pos === 'near-people' ? {} :
    pos === 'mid-left' ? {top: p.format.height * 0.6, left: 60} : {bottom: safeBottom + 170, left: 60};
  let anchorStyle: React.CSSProperties = {};
  if (pos === 'near-people') {
    const b = peopleAt(g, t);
    const side = g.props?.side ?? 'right';
    anchorStyle = b ? {top: Math.max(safeTop, b.y + b.h * 0.2), left: side === 'right' ? Math.min(p.format.width - 520, b.x + b.w + 30) : Math.max(40, b.x - 500)} : {top: 700, left: 560};
  }
  return (
    <AbsoluteFill style={{opacity: out}}>
      {g.props?.scrim ? <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.25) 30%, rgba(0,0,0,0) 50%)'}} /> : null}
      <div style={{position: 'absolute', ...style, ...anchorStyle, display: 'flex', gap: 16}}>
        <div style={{width: 5, background: C.coral, transformOrigin: 'top', transform: `scaleY(${rule})`}} />
        <div>
          {lines.map((l, i) => {
            // props.reveal: a cue name per line, so each line rises on the word that names it (test-7 layoff list)
            const rv: string[] | undefined = g.props?.reveal;
            const q = ease(t, rv && rv[i] ? cue(g, rv[i], 0.08 + i * 0.07) : 0.08 + i * 0.07, 0.4);
            return (
              <div key={i} style={{overflow: 'hidden'}}>
                <div style={{fontFamily: MONO, fontWeight: i === 0 ? 700 : 500, fontSize: i === 0 ? 34 : 28, letterSpacing: '0.1em',
                  textTransform: 'uppercase', color: i === 0 ? C.cream : 'rgba(241,235,222,0.82)', textShadow, lineHeight: 1.35,
                  transform: `translateY(${(1 - q) * 110}%)`}}>{l}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ the motif: best-friend status
export const Status: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const changeAt = cue(g, 'change', 999);
  const value: string = t >= changeAt ? (g.props?.changeTo ?? '') : (g.props?.value ?? 'pending');
  const pop = (d: number) => d < 0 ? 0 : d < 0.09 ? (d / 0.09) * 1.15 : d < 0.18 ? 1.15 - 0.15 * ((d - 0.09) / 0.09) : 1;
  const out = g.props?.hold ? 1 : easeOutIn(t, g.dur, 0.2);
  const top = p.platform === 'instagram' ? 280 : 90;
  const sticker = (bg: string, fg: string): React.CSSProperties => ({background: bg, color: fg, border: `4px solid ${C.ink}`, borderRadius: 14,
    boxShadow: `5px 6px 0 ${C.ink}`, padding: '2px 18px 6px', fontFamily: DISPLAY, fontWeight: 900, fontSize: 50, letterSpacing: '-0.03em'});
  const vs = t >= changeAt ? pop(t - changeAt) : pop(t - 0.12);
  const spin = Math.floor(t * 2.4) % 2 === 0;
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', top, left: 50, display: 'flex', gap: 12, alignItems: 'center'}}>
        <div style={{...sticker(C.cream, C.ink), transform: `scale(${pop(t)}) rotate(-4deg)`}}>bff status:</div>
        <div style={{...sticker(C.coral, C.ink), transform: `scale(${vs}) rotate(3deg)`}}>{value}{t < changeAt || !g.props?.changeTo ? (spin ? ' ⏳' : ' ⌛') : ' 👀'}</div>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ the clock: a camera-style time stamp
// One persistent stamp for a montage whose device is time (test-6: each shot carries the time it was filmed). The
// value switches on each cut with no animation per shot, like a camcorder's date stamp; only the first appearance
// eases in. Plain, no rule (critic, test-6: it should read as a camera's date stamp). cues: {k: when}, props.labels.
export const Clock: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const labels: Record<string, string> = g.props?.labels ?? {};
  const keys = Object.keys(labels).filter((k) => cue(g, k, 999) <= t + 1 / (2 * fps)).sort((a, b) => cue(g, a) - cue(g, b));
  const value = keys.length ? labels[keys[keys.length - 1]] : (Object.values(labels)[0] ?? '');
  const inQ = ease(t, 0, 0.35);
  const top = p.platform === 'instagram' ? 270 : 90;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top, left: 60, display: 'flex', gap: 14, alignItems: 'stretch', opacity: inQ}}>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 40, letterSpacing: '0.08em', color: C.cream, textShadow: '0 2px 6px rgba(0,0,0,0.75), 0 0 18px rgba(0,0,0,0.45)',
          lineHeight: 1.1, fontVariantNumeric: 'tabular-nums'}}>{value}</div>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ marks on the footage
export const Mark: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const draw = ease(t, 0, 0.4);
  const out = easeOutIn(t, g.dur, 0.25);
  const kind = g.props?.mark ?? 'circle';
  const W = p.format.width, H = p.format.height;
  let d = '';
  const anchored = peopleAt(g, t);
  if (kind === 'underline') {
    const y = anchored ? anchored.y + anchored.h + 26 : H - (p.platform === 'instagram' ? 470 : 150) - 70 + (g.props?.dy ?? 0);
    const x0 = anchored ? anchored.x - 30 : W * 0.26, x1 = anchored ? anchored.x + anchored.w + 30 : W * 0.74;
    d = `M${x0} ${y} C ${x0 + 120} ${y + 9}, ${x1 - 160} ${y - 7}, ${x1} ${y + 4} M${x0 + 40} ${y + 20} C ${x0 + 180} ${y + 26}, ${x1 - 120} ${y + 14}, ${x1 - 30} ${y + 22}`;
  } else {
    const b = peopleAt(g, t) ?? {x: W * 0.3, y: H * 0.3, w: W * 0.4, h: H * 0.15};
    const who = g.props?.who;             // 'left' | 'right': mark one person of a pair
    const box = who === 'left' ? {...b, w: b.w * 0.5} : who === 'right' ? {...b, x: b.x + b.w * 0.5, w: b.w * 0.5} : b;
    const cx = box.x + box.w / 2, cy = box.y + box.h / 2;
    if (kind === 'circle') {
      const pad = g.props?.pad ?? (g.props?.anchor === 'text' ? 70 : 60);   // pad: a tight ring on a word in a strip
      const rx = box.w / 2 + pad, ry = box.h / 2 + pad * 1.1;
      d = `M${cx - rx * 0.2} ${cy - ry} C ${cx + rx * 0.9} ${cy - ry * 1.08}, ${cx + rx * 1.12} ${cy + ry * 0.7}, ${cx + rx * 0.1} ${cy + ry} ` +
          `C ${cx - rx * 0.95} ${cy + ry * 1.05}, ${cx - rx * 1.1} ${cy - ry * 0.55}, ${cx - rx * 0.05} ${cy - ry * 0.96}`;
    } else {                               // arrow from the label side towards the person
      const fromRight = (g.props?.from ?? 'right') === 'right';
      const tx = fromRight ? box.x + box.w + 20 : box.x - 20, ty = cy;
      const sx = fromRight ? tx + 240 : tx - 240, sy = ty - 170;
      d = `M${sx} ${sy} C ${sx + (fromRight ? -40 : 40)} ${sy + 110}, ${tx + (fromRight ? 90 : -90)} ${ty - 30}, ${tx} ${ty} ` +
          `M${tx} ${ty} l ${fromRight ? 46 : -46} ${-6} M${tx} ${ty} l ${fromRight ? 18 : -18} ${-42}`;
    }
  }
  return (
    <AbsoluteFill style={{opacity: out}}>
      <svg width={W} height={H} style={{position: 'absolute', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,0.3))'}}>
        <Stroke d={d} p={draw} />
      </svg>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hero: the real product, printed and handed over
// Real material as a short full-screen cutaway: the page fills the frame's height and the camera pans across it,
// the way an editor films a screen; it rises in and drops away.
export const PageReveal: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const W = p.format.width, H = p.format.height;
  const inP = ease(t, 0, 0.5);
  const exit = 1 - easeOutIn(t, g.dur, 0.35);
  const ih = H * (g.props?.height ?? 0.62);
  const iw = ih * (g.props?.ratio ?? 2);
  const travel = Math.max(0, iw - W + 120);
  const from = g.props?.from ?? 0, to = g.props?.to ?? 1;   // where the camera starts and ends, as a share of the overflow
  const pan = ease(t, 0.1, Math.max(0.5, g.dur - 0.2));
  const x = 60 - travel * (from + (to - from) * pan);
  return (
    <AbsoluteFill style={{transform: `translateY(${(1 - inP) * H * 0.5 + exit * H}px)`}}>
      <AbsoluteFill style={{backgroundColor: C.paper}} />
      <div style={{position: 'absolute', top: (H - ih) / 2 - 40, left: x, width: iw, height: ih, boxShadow: '0 30px 80px rgba(34,51,44,0.25)'}}>
        <Img src={staticFile(g.props?.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>
      {g.props?.caption ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: (H + ih) / 2 + 10, textAlign: 'center', fontFamily: MONO, fontWeight: 700,
          fontSize: 36, letterSpacing: '0.12em', color: C.ink, opacity: ease(t, 0.3, 0.4)}}>{g.props.caption}</div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hero: the number as a wall, the founders in front
export const Wall: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const W = p.format.width, H = p.format.height;
  const tiles: string[] = g.props?.tiles ?? [];
  const cols = 9, rows = 13, cw = W / cols, ch = H / rows;
  const pull = ease(t, 0.1, cue(g, 'land', 1.3) - 0.1);   // one move: from one artwork to the whole wall
  const scale = 1 + (cols - 1.2) * (1 - pull);
  const exit = 1 - easeOutIn(t, g.dur, 0.45);
  const type = ease(t, cue(g, 'land', 1.3) - 0.25, 0.5);
  const person = ease(t, cue(g, 'land', 1.3) - 0.1, 0.6);
  const cr = Math.floor(rows / 2) - 1, cc = Math.floor(cols / 2);
  const uniq = (r: number, c: number) => {          // the tiles nearest the camera never repeat
    const ring = [[0, 0], [0, -1], [0, 1], [-1, 0], [1, 0], [-1, -1], [-1, 1], [1, -1], [1, 1], [0, -2], [0, 2], [-1, -2], [-1, 2], [1, -2], [1, 2], [2, 0]];
    const k = ring.findIndex(([dr, dc]) => dr === r - cr && dc === c - cc);
    return k >= 0 && k < tiles.length ? tiles[k] : tiles[Math.floor(random(`t${r}-${c}`) * tiles.length)];
  };
  return (
    <AbsoluteFill style={{transform: `translateY(${exit * H}px)`}}>
      <AbsoluteFill style={{backgroundColor: C.ink}} />
      <AbsoluteFill style={{transform: `scale(${scale})`, transformOrigin: `${(cc + 0.5) * cw}px ${(cr + 0.5) * ch}px`}}>
        {tiles.length ? Array.from({length: cols * rows}).map((_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          return (
            <div key={i} style={{position: 'absolute', left: c * cw + 7, top: r * ch + 7, width: cw - 14, height: ch - 14, background: C.cream, padding: 6,
              transform: `rotate(${(random(`j${i}`) - 0.5) * 5}deg)`, boxShadow: '0 4px 10px rgba(0,0,0,0.35)'}}>
              <Img src={staticFile(uniq(r, c))} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            </div>
          );
        }) : null}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(34,51,44,0.95) 0%, rgba(34,51,44,0.55) 30%, rgba(34,51,44,0) 55%, rgba(34,51,44,0.6) 100%)', opacity: type}} />
      <AbsoluteFill style={{alignItems: 'center', paddingTop: p.platform === 'instagram' ? 300 : 100}}>
        <div style={{overflow: 'hidden'}}>
          <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 260, color: C.cream, letterSpacing: '-0.05em', lineHeight: 0.95,
            transform: `translateY(${(1 - type) * 100}%)`}}>{g.props?.number}</div>
        </div>
        <div style={{overflow: 'hidden', marginTop: 6}}>
          <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 40, letterSpacing: '0.14em', color: C.cream, textShadow, transform: `translateY(${(1 - type) * 110}%)`}}>{g.props?.label}</div>
        </div>
      </AbsoluteFill>
      {g.props?.cutout ? (
        <Img src={staticFile(g.props.cutout)} style={{position: 'absolute', bottom: 0, left: '50%', width: W * 0.92,
          transform: `translate(-50%, ${(1 - person) * 70}%)`, filter: 'drop-shadow(0 20px 40px rgba(0,0,0,0.5))'}} />
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hero: the motif payoff, freeze on coral
export const StatusFinale: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const W = p.format.width;
  const bg = ease(t, 0, 0.35);
  const person = ease(t, 0.1, 0.6);
  const verdictAt = cue(g, 'verdict', 1.2);
  const v = ease(t, verdictAt, 0.5);
  const dot = Math.floor(t * 2.4) % 2 === 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{backgroundColor: C.coral, clipPath: `inset(${(1 - bg) * 100}% 0 0 0)`}} />
      {g.props?.cutout ? (
        <Img src={staticFile(g.props.cutout)} style={{position: 'absolute', bottom: 0, left: '50%', width: W * 0.95,
          transform: `translate(-50%, ${(1 - person) * 60}%)`, opacity: person}} />
      ) : null}
      <AbsoluteFill style={{paddingTop: p.platform === 'instagram' ? 300 : 110, paddingLeft: 70}}>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 40, letterSpacing: '0.1em', color: C.ink, opacity: bg}}>BEST FRIEND STATUS</div>
        <div style={{overflow: 'hidden', marginTop: 8}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22, transform: `translateY(${(1 - v) * 110}%)`}}>
            <div style={{width: 34, height: 34, borderRadius: 17, background: C.ink, opacity: dot ? 1 : 0.2}} />
            <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 132, color: C.cream, letterSpacing: '-0.04em', lineHeight: 1}}>{g.props?.verdict ?? 'still pending'}</div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const TemplateView: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  switch (g.kind) {
    case 'label': return <MonoLabel p={p} g={g} />;
    case 'status': return <Status p={p} g={g} />;
    case 'clock': return <Clock p={p} g={g} />;
    case 'mark': return <Mark p={p} g={g} />;
    case 'page-reveal': return <PageReveal p={p} g={g} />;
    case 'wall': return <Wall p={p} g={g} />;
    case 'status-finale': return <StatusFinale p={p} g={g} />;
    default: return null;
  }
};
