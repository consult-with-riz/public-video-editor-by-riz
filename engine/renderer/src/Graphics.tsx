// Designed motion-graphic scenes. Each scene shows what is being said, lands on the word that says it, and owns
// its own sound (the planner places the sounds). Times inside a scene come from `cues`: seconds from the scene's
// start, computed by the planner from word timings, so the graphic follows the speech even across cuts.
import {AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {SANS, SERIF, expoOut, inP, outP} from './motion';
import type {Graphic, Plan} from './types';

const ACCENT = '#FFD400';
const clamp01 = (t: number) => Math.min(1, Math.max(0, t));
const cue = (g: Graphic, name: string, fallback = 0) => g.cues?.[name] ?? fallback;

// Full-screen scenes sit on the footage, darkened and blurred, so the walk never disappears.
const Backdrop: React.FC<{p: number; amount?: number}> = ({p, amount = 0.62}) => (
  <AbsoluteFill style={{backdropFilter: `blur(${14 * p}px)`, backgroundColor: `rgba(8,8,10,${amount * p})`}} />
);

const Counter: React.FC<{to: number; p: number; size: number; suffix?: string}> = ({to, p, size, suffix = ''}) => (
  <div style={{fontFamily: SANS, fontWeight: 800, fontSize: size, letterSpacing: '-0.05em', color: '#fff', lineHeight: 0.9,
    fontVariantNumeric: 'tabular-nums'}}>
    {Math.round(to * expoOut(p)).toLocaleString('en-US')}{suffix}
  </div>
);

// ---------------------------------------------------------------- friend request (the running gag)
type FRState = 'add' | 'declined' | 'pending';
const Spinner: React.FC<{size: number; t: number}> = ({size, t}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{transform: `rotate(${t * 360 * 1.4}deg)`}}>
    <circle cx="12" cy="12" r="9" stroke="rgba(255,255,255,0.25)" strokeWidth="3" fill="none" />
    <path d="M12 3 a9 9 0 0 1 9 9" stroke="#fff" strokeWidth="3" fill="none" strokeLinecap="round" />
  </svg>
);
const FriendCard: React.FC<{state: FRState; t: number; scale: number; line: string; shake: number}> = ({state, t, scale, line, shake}) => {
  const btn = {
    add: {bg: '#0095F6', fg: '#fff', label: 'Add best friend'},
    declined: {bg: '#ED4956', fg: '#fff', label: 'Declined'},
    pending: {bg: 'rgba(255,255,255,0.14)', fg: '#fff', label: 'Pending'},
  }[state];
  const avatar = (letter: string, x: number) => (
    <div style={{width: 118, height: 118, borderRadius: 59, background: 'linear-gradient(135deg,#f9ce34,#ee2a7b 55%,#6228d7)', padding: 4,
      marginLeft: x}}>
      <div style={{width: '100%', height: '100%', borderRadius: 59, background: '#1c1c1e', border: '4px solid #000', display: 'flex',
        alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 50, color: '#fff'}}>{letter}</div>
    </div>
  );
  return (
    <div style={{width: 940, transform: `scale(${scale}) translateX(${shake}px)`, background: 'rgba(22,22,24,0.94)', borderRadius: 34,
      padding: '38px 42px', boxShadow: '0 30px 80px rgba(0,0,0,0.45)', border: '1px solid rgba(255,255,255,0.08)'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
        <div style={{display: 'flex'}}>{avatar('I', 0)}{avatar('E', -26)}</div>
        <div style={{flex: 1}}>
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 50, color: '#fff', letterSpacing: '-0.015em'}}>ida & elizabeth</div>
          <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 36, color: 'rgba(255,255,255,0.65)', marginTop: 6}}>{line}</div>
        </div>
      </div>
      <div style={{marginTop: 30, height: 100, borderRadius: 22, background: btn.bg, display: 'flex', alignItems: 'center', justifyContent: 'center',
        gap: 16, fontFamily: SANS, fontWeight: 800, fontSize: 42, color: btn.fg}}>
        {state === 'pending' ? <Spinner size={44} t={t} /> : null}{btn.label}
      </div>
    </div>
  );
};

const FriendRequest: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const finale = g.props?.finale === true;
  const declinedAt = cue(g, 'declined', 99), pendingAt = cue(g, 'pending', finale ? 0 : 99), tuckAt = cue(g, 'tuck', 99);
  const state: FRState = t >= pendingAt ? 'pending' : t >= declinedAt ? 'declined' : 'add';
  const enter = inP(frame, fps, 0, 0.45);
  const tuck = finale ? 0 : expoOut(clamp01((t - tuckAt) / 0.45));
  const out = outP(frame, fps, g.dur, finale ? 0.01 : 0.25);
  const d = t - declinedAt;
  const shake = d > 0 && d < 0.35 ? Math.sin(d * 70) * 16 * (1 - d / 0.35) : 0;
  const line = finale ? (t >= cue(g, 'think', 99) ? 'still thinking about it' : 'are we best friends now?') : state === 'pending' ? 'request sent' : state === 'declined' ? 'not your best friends' : 'wants to be your best friend';
  const top = 290 + (1 - enter) * -80;
  // tucked: shrinks into the top-right corner and stays as a reminder
  const scale = finale ? 1.08 * (0.85 + 0.15 * enter) : (0.92 + 0.08 * enter) * (1 - 0.6 * tuck);
  const x = tuck * 330, y = tuck * -90;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: finale ? 'center' : 'flex-start', paddingTop: finale ? 0 : top, opacity: enter * out}}>
      {finale ? <Backdrop p={enter} amount={0.5} /> : null}
      <div style={{transform: `translate(${x}px, ${y}px)`}}>
        <FriendCard state={state} t={t} scale={scale} line={line} shake={shake} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- converge: three needs become one product
const Icon: React.FC<{kind: string}> = ({kind}) => {
  const s = {stroke: '#111', strokeWidth: 2.2, fill: 'none', strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  if (kind === 'inventory') return <svg width="110" height="110" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2" {...s} /><path d="M3 9h18M8 4v16" {...s} /></svg>;
  if (kind === 'documents') return <svg width="110" height="110" viewBox="0 0 24 24"><path d="M7 3h7l5 5v13H7z" {...s} /><path d="M14 3v5h5M10 13h6M10 17h6" {...s} /></svg>;
  return <svg width="110" height="110" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5" {...s} /><rect x="14" y="3" width="7" height="7" rx="1.5" {...s} /><rect x="3" y="14" width="7" height="7" rx="1.5" {...s} /><rect x="14" y="14" width="7" height="7" rx="1.5" {...s} /></svg>;
};
const Converge: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const bg = inP(frame, fps, 0, 0.3) * outP(frame, fps, g.dur, 0.3);
  const snapAt = cue(g, 'snap', 2.5);
  const snap = expoOut(clamp01((t - snapAt) / 0.4));
  const items = [
    {k: 'inventory', label: 'Inventory', at: cue(g, 'inventory', 0.2), from: [-900, -380], rest: [-20, -420]},
    {k: 'documents', label: 'Documents', at: cue(g, 'documents', 0.9), from: [900, 0], rest: [20, -60]},
    {k: 'everything', label: 'Everything', at: cue(g, 'everything', 1.6), from: [-900, 380], rest: [-20, 300]},
  ];
  const product = expoOut(clamp01((t - snapAt - 0.12) / 0.45));
  return (
    <AbsoluteFill style={{opacity: bg}}>
      <Backdrop p={1} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 120}}>
        {items.map((it) => {
          const q = expoOut(clamp01((t - it.at) / 0.42));
          const x = interpolate(q, [0, 1], [it.from[0], it.rest[0]]) * (1 - snap);
          const y = interpolate(q, [0, 1], [it.from[1], it.rest[1]]) * (1 - snap);
          return (
            <div key={it.k} style={{position: 'absolute', transform: `translate(${x}px, ${y}px) scale(${1 - 0.5 * snap}) rotate(${(1 - q) * (it.from[0] < 0 ? -8 : 8)}deg)`,
              opacity: q * (1 - snap), display: 'flex', alignItems: 'center', gap: 34, background: '#fff', borderRadius: 40, padding: '44px 64px',
              width: 860, boxShadow: '0 40px 90px rgba(0,0,0,0.45)'}}>
              <Icon kind={it.k} />
              <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 96, color: '#111', letterSpacing: '-0.04em'}}>{it.label}</div>
            </div>
          );
        })}
        <div style={{position: 'absolute', textAlign: 'center', transform: `scale(${0.7 + 0.3 * product})`, opacity: product}}>
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 210, color: '#fff', letterSpacing: '-0.06em', lineHeight: 0.9}}>Artopia</div>
          <div style={{height: 8, width: 360 * product, background: ACCENT, margin: '20px auto 18px'}} />
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 84, color: '#fff'}}>everything in one place</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- six weeks
const Weeks: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const bg = inP(frame, fps, 0, 0.25) * outP(frame, fps, g.dur, 0.25);
  return (
    <AbsoluteFill style={{opacity: bg}}>
      <Backdrop p={1} amount={0.55} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 140}}>
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 280, color: '#fff', letterSpacing: '-0.07em', lineHeight: 0.85,
          transform: `translateY(${(1 - inP(frame, fps, 0, 0.4)) * 60}px)`}}>6 weeks</div>
        <div style={{display: 'flex', gap: 14, marginTop: 48}}>
          {Array.from({length: 6}).map((_, i) => {
            const q = expoOut(clamp01((t - 0.15 - i * 0.12) / 0.25));
            return (
              <div key={i} style={{width: 140, textAlign: 'center'}}>
                <div style={{height: 40, borderRadius: 20, background: 'rgba(255,255,255,0.18)', overflow: 'hidden'}}>
                  <div style={{height: '100%', width: `${q * 100}%`, background: ACCENT}} />
                </div>
                <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 40, color: `rgba(255,255,255,${0.4 + 0.6 * q})`, marginTop: 16}}>W{i + 1}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 300 collectors: a crowd fills the screen
const People: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const bg = inP(frame, fps, 0, 0.25) * outP(frame, fps, g.dur, 0.25);
  const cols = 15, rows = 20, n = cols * rows, run = 1.0;
  const count = clamp01(t / run);
  return (
    <AbsoluteFill style={{opacity: bg}}>
      <Backdrop p={1} amount={0.7} />
      <div style={{position: 'absolute', left: 90, right: 90, top: 520, display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, rowGap: 14}}>
        {Array.from({length: n}).map((_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          const order = (r + Math.abs(c - cols / 2) * 0.6) / (rows + cols * 0.3);
          const q = clamp01((t - order * run) / 0.18);
          return (
            <svg key={i} width="40" height="46" viewBox="0 0 20 23" style={{justifySelf: 'center', opacity: q, transform: `scale(${0.4 + 0.6 * expoOut(q)})`}}>
              <circle cx="10" cy="6" r="5" fill={i % 23 === 0 ? ACCENT : '#fff'} />
              <path d="M1 22c0-6 4-9 9-9s9 3 9 9z" fill={i % 23 === 0 ? ACCENT : '#fff'} />
            </svg>
          );
        })}
      </div>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 280}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 22}}>
          <Counter to={300} p={count} size={200} suffix="+" />
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 72, color: '#fff'}}>collectors</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 1,500 artworks: a gallery wall, then fly through it
const Gallery: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const cols = 30, rows = 50, run = 1.1;
  const flyAt = g.dur - 0.55;
  const fly = expoOut(clamp01((t - flyAt) / 0.55));
  const bg = inP(frame, fps, 0, 0.2) * (1 - fly);
  const cw = 1080 / cols, ch = 1920 / rows;
  const palette = ['#fff', '#fff', '#fff', '#e9e4d8', '#d9d2c3', ACCENT];
  return (
    <AbsoluteFill style={{opacity: bg}}>
      <AbsoluteFill style={{backgroundColor: '#0b0b0c'}} />
      <AbsoluteFill style={{transform: `scale(${1 + fly * 5})`, transformOrigin: '50% 45%'}}>
        <svg width={1080} height={1920}>
          {Array.from({length: cols * rows}).map((_, i) => {
            const r = Math.floor(i / cols), c = i % cols;
            const dist = Math.hypot((c - cols / 2) / cols, (r - rows * 0.45) / rows);
            const q = clamp01((t - dist * run * 1.4) / 0.15);
            if (q <= 0) return null;
            const w = cw * (0.62 + 0.25 * random(`w${i}`)), h = ch * (0.6 + 0.3 * random(`h${i}`));
            const col = palette[Math.floor(random(`c${i}`) * palette.length)];
            return <rect key={i} x={c * cw + (cw - w) / 2} y={r * ch + (ch - h) / 2} width={w} height={h} rx={1.5}
              fill="none" stroke={col} strokeWidth={1.6} opacity={q * (0.55 + 0.45 * random(`o${i}`))} />;
          })}
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 260, opacity: 1 - fly}}>
        <div style={{background: 'rgba(11,11,12,0.86)', padding: '24px 46px 30px', borderRadius: 30, textAlign: 'center'}}>
          <Counter to={1500} p={clamp01(t / run)} size={240} />
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 80, color: '#fff', marginTop: 6}}>artworks</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stamp: first institutional partner
const Stamp: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const bg = inP(frame, fps, 0, 0.25) * outP(frame, fps, g.dur, 0.25);
  const hit = cue(g, 'stamp', 0.3);
  const d = t - hit;
  const s = d < 0 ? 0 : d < 0.08 ? 2.2 - 1.25 * (d / 0.08) : d < 0.16 ? 0.95 + 0.05 * ((d - 0.08) / 0.08) : 1;
  const shake = d > 0 && d < 0.2 ? Math.sin(d * 90) * 10 * (1 - d / 0.2) : 0;
  const name = expoOut(clamp01((t - cue(g, 'name', hit + 0.8)) / 0.4));
  return (
    <AbsoluteFill style={{opacity: bg}}>
      <Backdrop p={1} amount={0.5} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 160, transform: `translateX(${shake}px)`}}>
        <div style={{transform: `scale(${s}) rotate(-7deg)`, opacity: d < 0 ? 0 : 1, border: `10px solid ${ACCENT}`, borderRadius: 18,
          padding: '22px 40px', outline: `3px solid ${ACCENT}`, outlineOffset: 10, textAlign: 'center'}}>
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 64, color: ACCENT, letterSpacing: '0.04em', lineHeight: 1.05}}>FIRST<br />INSTITUTIONAL<br />PARTNER</div>
        </div>
        <div style={{marginTop: 70, fontFamily: SERIF, fontStyle: 'italic', fontSize: 90, color: '#fff', opacity: name,
          transform: `translateY(${(1 - name) * 30}px)`}}>{g.props?.name ?? ''}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- confetti
const Confetti: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const colours = [ACCENT, '#fff', '#ff5a7a', '#5ac8fa'];
  return (
    <AbsoluteFill style={{opacity: outP(frame, fps, g.dur, 0.3)}}>
      {Array.from({length: 90}).map((_, i) => {
        const a = -Math.PI / 2 + (random(`a${i}`) - 0.5) * 2.2;
        const v = 1500 + random(`v${i}`) * 1400;
        const x = 540 + Math.cos(a) * v * t;
        const y = 1500 + Math.sin(a) * v * t + 0.5 * 2600 * t * t;
        const rot = t * 720 * (random(`r${i}`) - 0.5) * 3;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 16, height: 26, background: colours[i % 4],
          transform: `rotate(${rot}deg)`, borderRadius: 3}} />;
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- the ask
const Ask: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const out = outP(frame, fps, g.dur, 0.25);
  const q1 = inP(frame, fps, 0, 0.4);
  const arrowAt = cue(g, 'arrow', 0.8);
  const arrow = expoOut(clamp01((t - arrowAt) / 0.4));
  const brand = expoOut(clamp01((t - arrowAt - 0.25) / 0.4));
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 420, opacity: out}}>
      <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 120, color: '#fff', textShadow: '0 6px 30px rgba(0,0,0,0.5)',
        transform: `translateY(${(1 - q1) * 40}px)`, opacity: q1}}>have art?</div>
      <svg width="120" height="150" viewBox="0 0 60 75" style={{marginTop: 10}}>
        <path d="M30 4 C 30 30, 30 45, 30 66 M14 52 L30 68 L46 52" stroke={ACCENT} strokeWidth="6" fill="none" strokeLinecap="round"
          strokeLinejoin="round" strokeDasharray="120" strokeDashoffset={120 * (1 - arrow)} />
      </svg>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 130, color: '#111', background: '#fff', padding: '6px 36px 14px', borderRadius: 18,
        letterSpacing: '-0.04em', transform: `scale(${0.6 + 0.4 * brand}) rotate(${(1 - brand) * -6}deg)`, opacity: brand}}>Artopia</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- cold-open number flash
const HookNumber: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const to = Number(g.props?.value ?? 0);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 200}}>
      <Backdrop p={1} amount={0.35} />
      <div style={{textAlign: 'center', transform: `scale(${1.15 - 0.15 * expoOut(clamp01(t / 0.3))})`}}>
        {to ? <Counter to={to} p={clamp01(t / 0.4)} size={230} suffix={g.props?.suffix ?? ''} /> :
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 150, color: '#fff', letterSpacing: '-0.05em', lineHeight: 0.9}}>{g.props?.text}</div>}
        <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 76, color: '#fff', marginTop: 6}}>{g.props?.label}</div>
      </div>
    </AbsoluteFill>
  );
};

// Hook line across the whole cold open: types on, word by word.
const HookLine: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = String(g.props?.text ?? '').split(' ');
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 560}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 70, color: '#fff', letterSpacing: '-0.03em', textShadow: '0 4px 24px rgba(0,0,0,0.6)'}}>
        {words.map((w, i) => {
          const q = inP(frame, fps, i * 0.32, 0.25);
          return <span key={i} style={{display: 'inline-block', marginRight: 18, opacity: q, transform: `translateY(${(1 - q) * 30}px)`,
            color: i % 2 ? ACCENT : '#fff'}}>{w}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};

export const GraphicView: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  switch (g.kind) {
    case 'friend-request': return <FriendRequest p={p} g={g} />;
    case 'converge': return <Converge p={p} g={g} />;
    case 'weeks': return <Weeks p={p} g={g} />;
    case 'people': return <People p={p} g={g} />;
    case 'gallery': return <Gallery p={p} g={g} />;
    case 'stamp': return <Stamp p={p} g={g} />;
    case 'confetti': return <Confetti p={p} g={g} />;
    case 'ask': return <Ask p={p} g={g} />;
    case 'hook-number': return <HookNumber p={p} g={g} />;
    case 'hook-line': return <HookLine p={p} g={g} />;
    default: return null;
  }
};
