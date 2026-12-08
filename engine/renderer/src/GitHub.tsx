// GitHub explainer graphics (test-10): Riz's real contribution calendar as a Vox-style grid, the "Google Drive, but
// for code" schematic that builds with his words and flips to GitHub, and the clone → change → push → live loop
// that ships his website. Brand paper / ink / coral, GitHub's own greens for the real squares. All three are 'split'
// graphics: Riz stays in his window below. Cues are seconds from the graphic's start.
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DISPLAY, MONO, SERIF, ease, easeOutIn} from './Brand';
import type {Graphic, Plan} from './types';

const cue = (g: Graphic, n: string, d = 99) => g.cues?.[n] ?? d;
const useT = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};
// masked rise for a word or line (After Effects style: up from behind a line, eased, no bounce)
const Rise: React.FC<{p: number; children: React.ReactNode; style?: React.CSSProperties}> = ({p, children, style}) => (
  <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: '0.12em', marginBottom: '-0.12em', ...style}}>
    <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 110}%)`}}>{children}</span>
  </span>
);
// the graphic's own fade: in with the split, out a little before it closes
const useFade = (g: Graphic) => {
  const t = useT();
  return {t, o: Math.min(ease(t, 0.15, 0.4), easeOutIn(t, g.dur - 0.1, 0.3))};
};

// ------------------------------------------------------------------ hero: the green squares
const GREENS = ['#E3DCCD', '#9BE9A8', '#40C463', '#30A14E', '#216E39'];
const level = (n: number, max: number) => (n <= 0 ? 0 : n >= max * 0.5 ? 4 : n >= max * 0.25 ? 3 : n >= max * 0.08 ? 2 : 1);

export const GhGrid: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, o} = useFade(g);
  const W = p.format.width;
  const weeks: number[][] = g.props?.weeks ?? [];
  const months: [number, string][] = g.props?.months ?? [];        // [week index, label]
  const startWeek: number = g.props?.start_week ?? 0;             // the first week with any activity (his account opens)
  const total: number = g.props?.total ?? 0;
  const max = Math.max(1, ...weeks.flat());
  const n = weeks.length;
  const cell = 17.2, gap = 2.6, step = cell + gap;
  const gw = n * step - gap, gh = 7 * step - gap;
  const gx = (W - gw) / 2, gy = 400;
  // camera: starts close on the empty months, pulls back to the whole year on "earlier in 2026"
  const pull = ease(t, cue(g, 'mark', 9.7) - 0.2, 1.1);
  const focusX = gx + startWeek * step * 0.5;
  const zoom = 2.1 - 1.1 * pull;
  const ox = (W / 2 - focusX) * (1 - pull);
  const fill = (w: number) => ease(t, cue(g, 'fill', 12.4) + ((w - startWeek) / Math.max(1, n - startWeek)) * 2.3, 0.22);
  const mark = ease(t, cue(g, 'mark', 9.7), 0.35);
  const land = ease(t, cue(g, 'land', 15.0), 0.45);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', top: 92, left: 0, right: 0, textAlign: 'center', fontFamily: MONO, fontWeight: 500, fontSize: 26,
        letterSpacing: '0.08em', color: C.ink, opacity: 0.7}}>
        <Rise p={ease(t, 0.3, 0.5)}>github.com/consult-with-riz</Rise>
      </div>
      <div style={{position: 'absolute', top: 150, left: 0, right: 0, textAlign: 'center', color: C.ink, lineHeight: 1}}>
        <Rise p={land}>
          <span style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 132, letterSpacing: '-0.05em'}}>{total}</span>
        </Rise>
        <div style={{marginTop: 6}}>
          <Rise p={ease(t, cue(g, 'land', 15.0) + 0.12, 0.45)}>
            <span style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 56, color: C.coral}}>{g.props?.land_label ?? 'contributions since March'}</span>
          </Rise>
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 700, transform: `translateX(${ox}px) scale(${zoom})`, transformOrigin: `${W / 2}px ${gy + gh / 2}px`}}>
        <svg width={W} height={700} style={{position: 'absolute', overflow: 'visible'}}>
          {months.map(([w, label]) => (
            <text key={label + w} x={gx + w * step} y={gy - 12} fontFamily={MONO} fontSize={13} fill={C.ink} opacity={0.6}>{label}</text>
          ))}
          {weeks.map((days, w) => days.map((c, d) => {
            const lv = level(c, max);
            const q = lv ? fill(w) : 0;
            const x = gx + w * step, y = gy + d * step;
            return (
              <g key={`${w}-${d}`}>
                <rect x={x} y={y} width={cell} height={cell} rx={3} fill={GREENS[0]} />
                {lv ? <rect x={x + (cell / 2) * (1 - q)} y={y + (cell / 2) * (1 - q)} width={cell * q} height={cell * q} rx={3} fill={GREENS[lv]} /> : null}
              </g>
            );
          }))}
          {/* March: where the account opens */}
          <g opacity={mark}>
            <line x1={gx + startWeek * step - gap / 2} x2={gx + startWeek * step - gap / 2} y1={gy - 30} y2={gy - 30 + (gh + 46) * mark}
              stroke={C.coral} strokeWidth={3} />
          </g>
        </svg>
      </div>
      <div style={{position: 'absolute', top: gy + gh + 34, left: gx + startWeek * step - 10, fontFamily: MONO, fontWeight: 700, fontSize: 22,
        color: C.coral, opacity: mark * (1 - ease(t, cue(g, 'land', 15.0), 0.3)), transform: `translateY(${(1 - mark) * 10}px)`}}>
        {g.props?.mark_label ?? '16 Mar 2026 · first repo'}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hero: Google Drive, but for code
const FolderIcon: React.FC<{size: number; fill?: string}> = ({size, fill = C.cream}) => (
  <svg width={size} height={size * 0.78} viewBox="0 0 100 78">
    <path d="M4 14 Q4 6 12 6 H38 L46 15 H88 Q96 15 96 23 V68 Q96 74 88 74 H12 Q4 74 4 68 Z" fill={fill} stroke={C.ink} strokeWidth={5} />
    <path d="M4 26 H96" stroke={C.ink} strokeWidth={5} />
  </svg>
);
const FileIcon: React.FC<{size: number; tag: string; colour: string}> = ({size, tag, colour}) => (
  <svg width={size * 0.8} height={size} viewBox="0 0 80 100">
    <path d="M6 6 H52 L74 28 V94 H6 Z" fill={C.cream} stroke={C.ink} strokeWidth={5} />
    <path d="M52 6 V28 H74" fill="none" stroke={C.ink} strokeWidth={5} />
    <rect x={14} y={58} width={52} height={24} rx={4} fill={colour} />
    <text x={40} y={76} textAnchor="middle" fontFamily={MONO} fontWeight={700} fontSize={17} fill={C.cream}>{tag}</text>
  </svg>
);
const Cursor: React.FC<{colour: string; name: string}> = ({colour, name}) => (
  <div style={{display: 'flex', alignItems: 'flex-start'}}>
    <svg width={30} height={36} viewBox="0 0 30 36"><path d="M2 2 L26 20 L15 21 L9 33 Z" fill={colour} stroke={C.ink} strokeWidth={2.5} /></svg>
    <span style={{fontFamily: MONO, fontWeight: 700, fontSize: 18, color: C.cream, background: colour, padding: '2px 8px', marginTop: 22, marginLeft: -6}}>{name}</span>
  </div>
);
// one row of the tree: icon + name, the name flips (masked) at `flip`
const Row: React.FC<{x: number; y: number; p: number; icon: React.ReactNode; a: string; b?: string; flip: number}> = ({x, y, p, icon, a, b, flip}) => (
  <div style={{position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'center', gap: 16, opacity: Math.min(1, p * 1.5),
    transform: `translateY(${(1 - p) * -24}px)`}}>
    {icon}
    <span style={{position: 'relative', fontFamily: DISPLAY, fontWeight: 800, fontSize: 38, color: C.ink, letterSpacing: '-0.02em', display: 'inline-block', minWidth: 260}}>
      <span style={{position: 'absolute', left: 0, top: 0}}><Rise p={1 - flip}>{a}</Rise></span>
      <span style={{opacity: b ? 1 : 0}}><Rise p={b ? flip : 0}>{b ?? a}</Rise></span>
    </span>
  </div>
);

export const DriveRepo: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, o} = useFade(g);
  const W = p.format.width;
  const callback = g.props?.mode === 'callback';
  if (callback) return <DriveRepoCallback p={p} g={g} t={t} o={o} />;
  const flip = ease(t, cue(g, 'flip'), 0.5);
  const files = ease(t, cue(g, 'files'), 0.4);
  const sub = ease(t, cue(g, 'sub'), 0.4);
  const share = ease(t, cue(g, 'share'), 0.4);
  const live = ease(t, cue(g, 'live'), 0.4);
  const sync = ease(t, cue(g, 'sync'), 0.4);
  const head = ease(t, 0.2, 0.5);
  const x0 = 120, y0 = 230;
  const cur = (k: number) => (t - cue(g, 'live')) * k;
  return (
    <AbsoluteFill style={{opacity: o}}>
      {/* header: GOOGLE DRIVE flips to GITHUB on "that is exactly what GitHub is" */}
      <div style={{position: 'absolute', top: 70, left: x0, fontFamily: DISPLAY, fontWeight: 900, fontSize: 84, letterSpacing: '-0.04em', color: C.ink, lineHeight: 1, whiteSpace: 'nowrap'}}>
        <span style={{position: 'relative', display: 'inline-block'}}>
          <span style={{position: 'absolute', left: 0}}><Rise p={head * (1 - flip)}>Google Drive</Rise></span>
          <Rise p={flip}><span style={{color: C.ink}}>GitHub</span></Rise>
        </span>
      </div>
      <div style={{position: 'absolute', top: 168, left: x0 + 4, fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 40, color: C.coral, opacity: ease(t, cue(g, 'code', 4.2), 0.4) * (1 - flip)}}>
        <Rise p={ease(t, cue(g, 'code', 4.2), 0.45)}>but for code</Rise>
      </div>
      {/* the tree */}
      <svg width={W} height={700} style={{position: 'absolute', left: 0, top: 0}}>
        {[files, files, sub, sub].map((q, i) => (
          <path key={i} d={`M${x0 + 38} ${y0 + 78} V${y0 + 132 + i * 92 - 20} Q${x0 + 38} ${y0 + 132 + i * 92} ${x0 + 58} ${y0 + 132 + i * 92} H${x0 + 88}`}
            fill="none" stroke={C.ink} strokeWidth={4} opacity={0.6} strokeDasharray={400} strokeDashoffset={400 * (1 - q)} />
        ))}
      </svg>
      <Row x={x0} y={y0} p={head} icon={<FolderIcon size={78} fill={C.coral} />} a="My folder" b="repository" flip={flip} />
      <Row x={x0 + 100} y={y0 + 100} p={files} icon={<FileIcon size={64} tag={flip > 0.5 ? '.ts' : 'DOC'} colour={flip > 0.5 ? C.ink : '#4285F4'} />} a="plan.doc" b="workflow.ts" flip={flip} />
      <Row x={x0 + 100} y={y0 + 192} p={ease(t, cue(g, 'files') + 0.25, 0.4)} icon={<FileIcon size={64} tag={flip > 0.5 ? '.md' : 'XLS'} colour={flip > 0.5 ? C.ink : '#0F9D58'} />} a="budget.sheet" b="CLAUDE.md" flip={flip} />
      <Row x={x0 + 100} y={y0 + 284} p={sub} icon={<FolderIcon size={60} />} a="ops/" flip={0} />
      <Row x={x0 + 100} y={y0 + 376} p={ease(t, cue(g, 'sub') + 0.2, 0.4)} icon={<FolderIcon size={60} />} a="reports/" flip={0} />
      {/* shared with people */}
      <div style={{position: 'absolute', left: 760, top: 250, display: 'flex', gap: -12}}>
        {['A', 'M', 'U'].map((l, i) => {
          const q = ease(t, cue(g, 'share') + i * 0.12, 0.35);
          return (
            <div key={l} style={{width: 74, height: 74, borderRadius: 37, marginLeft: i ? -16 : 0, background: [C.amber, C.ink, C.coral][i], border: `5px solid ${C.paper}`,
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontWeight: 900, fontSize: 32, color: C.cream,
              transform: `scale(${q})`}}>{l}</div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 762, top: 340, fontFamily: MONO, fontWeight: 700, fontSize: 22, color: C.ink, opacity: share * 0.75}}>shared</div>
      {/* live cursors */}
      <div style={{position: 'absolute', left: 560 + Math.sin(cur(1.6)) * 30, top: y0 + 120 + Math.cos(cur(1.3)) * 14, opacity: live}}><Cursor colour={C.coral} name="you" /></div>
      <div style={{position: 'absolute', left: 600 + Math.cos(cur(1.2)) * 30, top: y0 + 212 + Math.sin(cur(1.7)) * 12, opacity: ease(t, cue(g, 'live') + 0.25, 0.4)}}><Cursor colour={C.amber} name="team" /></div>
      {/* synced */}
      <div style={{position: 'absolute', left: 762, top: 410, display: 'flex', alignItems: 'center', gap: 12, opacity: sync}}>
        <svg width={50} height={50} viewBox="0 0 50 50" style={{transform: `rotate(${Math.min(1, Math.max(0, (t - cue(g, 'sync')) / 0.8)) * 360}deg)`}}>
          <path d="M40 18 A17 17 0 1 0 42 30" fill="none" stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
          <path d="M33 16 L41 18 L43 9" fill="none" stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
        </svg>
        <span style={{fontFamily: MONO, fontWeight: 700, fontSize: 22, color: C.ink, opacity: 0.75}}>latest version</span>
      </div>
    </AbsoluteFill>
  );
};

// the callback: GitHub and Google Drive side by side, each pair lighting as he names it
const DriveRepoCallback: React.FC<{p: Plan; g: Graphic; t: number; o: number}> = ({p, g, t, o}) => {
  const W = p.format.width;
  const repo = ease(t, cue(g, 'repo'), 0.4);
  const files = ease(t, cue(g, 'files'), 0.4);
  const head = ease(t, 0.2, 0.5);
  const colL = 110, colR = W / 2 + 70;
  const pair = (y: number, q: number, left: React.ReactNode, right: React.ReactNode, a: string, b: string) => (
    <>
      <div style={{position: 'absolute', left: colL, top: y, display: 'flex', alignItems: 'center', gap: 14, opacity: 0.35 + 0.65 * q}}>{left}
        <span style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 36, color: C.ink}}>{a}</span></div>
      <div style={{position: 'absolute', left: W / 2 - 22, top: y + 12, fontFamily: DISPLAY, fontWeight: 900, fontSize: 52, color: C.coral, transform: `scale(${q})`}}>=</div>
      <div style={{position: 'absolute', left: colR, top: y, display: 'flex', alignItems: 'center', gap: 14, opacity: 0.35 + 0.65 * q}}>{right}
        <span style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: 36, color: C.ink}}>{b}</span></div>
    </>
  );
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', top: 80, left: colL, fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, letterSpacing: '-0.04em', color: C.ink}}><Rise p={head}>GitHub</Rise></div>
      <div style={{position: 'absolute', top: 80, left: colR, fontFamily: DISPLAY, fontWeight: 900, fontSize: 64, letterSpacing: '-0.04em', color: C.ink, opacity: 0.85}}><Rise p={ease(t, 0.35, 0.5)}>Google Drive</Rise></div>
      <div style={{position: 'absolute', top: 178, left: colL, right: 110, height: 4, background: C.ink, opacity: 0.15}} />
      {pair(250, repo, <FolderIcon size={70} fill={C.coral} />, <FolderIcon size={70} fill={C.coral} />, 'repository', 'folder')}
      {pair(400, files, <FileIcon size={64} tag=".ts" colour={C.ink} />, <FileIcon size={64} tag="DOC" colour="#4285F4" />, 'files', 'files')}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hero: clone → change → push → live
export const PushLoop: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, o} = useFade(g);
  const W = p.format.width;
  const cy = 330;
  const A = {x: 170, y: cy}, B = {x: W / 2, y: cy}, Cn = {x: W - 190, y: cy};
  const clone = ease(t, cue(g, 'clone'), 0.6);
  const change = ease(t, cue(g, 'change'), 0.4);
  const push = ease(t, cue(g, 'push'), 0.6);
  const live = ease(t, cue(g, 'live'), 0.6);
  const nodes = ease(t, 0.2, 0.5);
  const arc = (a: {x: number; y: number}, b: {x: number; y: number}, up: number) => `M${a.x} ${a.y + up * 20} Q${(a.x + b.x) / 2} ${a.y + up * 150} ${b.x} ${b.y + up * 20}`;
  const dash = (q: number) => ({strokeDasharray: 600, strokeDashoffset: 600 * (1 - q)});
  const packet = (q: number, a: {x: number; y: number}, b: {x: number; y: number}, up: number) => {
    const mx = (a.x + b.x) / 2, my = a.y + up * 150;
    const u = q, x = (1 - u) * (1 - u) * a.x + 2 * (1 - u) * u * mx + u * u * b.x, y = (1 - u) * (1 - u) * (a.y + up * 20) + 2 * (1 - u) * u * my + u * u * (b.y + up * 20);
    return q > 0 && q < 1 ? <circle cx={x} cy={y} r={12} fill={C.coral} /> : null;
  };
  const label = (x: number, y: number, text: string, q: number) => (
    <div style={{position: 'absolute', left: x - 120, width: 240, top: y, textAlign: 'center', fontFamily: MONO, fontWeight: 700, fontSize: 26, color: C.coral, opacity: q}}>{text}</div>
  );
  const nodeLabel = (x: number, text: string, sub?: string) => (
    <div style={{position: 'absolute', left: x - 180, width: 360, top: cy + 96, textAlign: 'center', opacity: nodes}}>
      <div style={{fontFamily: DISPLAY, fontWeight: 900, fontSize: 36, color: C.ink, letterSpacing: '-0.02em'}}>{text}</div>
      {sub ? <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 18, color: C.ink, opacity: 0.65, marginTop: 4}}>{sub}</div> : null}
    </div>
  );
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', top: 70, left: 0, right: 0, textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 50, color: C.ink}}>
        <Rise p={ease(t, 0.2, 0.5)}>how my website updates</Rise>
      </div>
      <svg width={W} height={700} style={{position: 'absolute'}}>
        <path d={arc(B, A, -1)} fill="none" stroke={C.ink} strokeWidth={5} {...dash(clone)} />
        <path d={arc(A, B, 1)} fill="none" stroke={C.ink} strokeWidth={5} {...dash(push)} />
        <path d={`M${B.x + 80} ${cy} H${Cn.x - 110}`} fill="none" stroke={C.ink} strokeWidth={5} {...dash(live)} />
        {packet(Math.min(1, (t - cue(g, 'clone')) / 0.6), B, A, -1)}
        {packet(Math.min(1, (t - cue(g, 'push')) / 0.6), A, B, 1)}
        {/* Claude Code: a coral disc, with diff lines ticking on "I make changes" */}
        <circle cx={A.x} cy={A.y} r={80 * nodes} fill={C.coral} />
        {[0, 1, 2].map((i) => {
          const q = ease(t, cue(g, 'change') + i * 0.18, 0.3);
          return <rect key={i} x={A.x - 46} y={A.y - 34 + i * 26} width={92 * q * [1, 0.7, 0.85][i]} height={14} rx={4} fill={i === 1 ? C.ink : C.cream} opacity={change} />;
        })}
        {/* GitHub: the repo */}
        <circle cx={B.x} cy={B.y} r={80 * nodes} fill={C.ink} />
        <g opacity={nodes}>
          <path d={`M${B.x - 30} ${B.y - 38} H${B.x + 30} V${B.y + 38} H${B.x - 22} Q${B.x - 30} ${B.y + 38} ${B.x - 30} ${B.y + 30} Z`} fill="none" stroke={C.cream} strokeWidth={6} />
          <path d={`M${B.x - 30} ${B.y + 22} H${B.x + 30}`} stroke={C.cream} strokeWidth={6} />
        </g>
      </svg>
      {/* the live site: the real page */}
      <div style={{position: 'absolute', left: Cn.x - 110, top: cy - 80, width: 230, height: 160, border: `5px solid ${C.ink}`, borderRadius: 10, overflow: 'hidden', background: C.cream,
        transform: `scale(${nodes})`}}>
        <Img src={staticFile(g.props?.site ?? 'assets/gh-site-live.png')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'left top'}} />
      </div>
      <div style={{position: 'absolute', left: Cn.x - 30, top: cy - 124, display: 'flex', alignItems: 'center', gap: 8, opacity: live}}>
        <div style={{width: 22, height: 22, borderRadius: 11, background: '#2DA44E', boxShadow: `0 0 0 ${6 + 6 * Math.abs(Math.sin((t - cue(g, 'live')) * 4))}px rgba(45,164,78,0.25)`}} />
        <span style={{fontFamily: MONO, fontWeight: 700, fontSize: 24, color: '#2DA44E'}}>live</span>
      </div>
      {nodeLabel(A.x, 'Claude Code')}
      {nodeLabel(B.x, 'GitHub', 'consult-with-riz-website')}
      {nodeLabel(Cn.x, 'the website', 'consultwithriz.com')}
      {label((A.x + B.x) / 2, cy - 182, 'clone', clone)}
      {label((A.x + B.x) / 2, cy + 168, 'push', push)}
      {label((B.x + Cn.x) / 2 + 10, cy - 56, 'deploy', live)}
    </AbsoluteFill>
  );
};

export const GitHubView: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  switch (g.kind) {
    case 'gh-grid': return <GhGrid p={p} g={g} />;
    case 'drive-repo': return <DriveRepo p={p} g={g} />;
    case 'push-loop': return <PushLoop p={p} g={g} />;
    default: return null;
  }
};
