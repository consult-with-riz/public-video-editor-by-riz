// Explainer templates (talking-head/explainer): keycaps for actions, a shape-built schematic of the app being
// explained (never faux app chrome), and Vox-style scenes for the prompt and the folder. Brand colours and type,
// cues in seconds from the graphic's start. 'split' graphics share the frame with Riz, who sits in a window below.
import {AbsoluteFill, Img, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DISPLAY, SERIF, ease, easeOutIn} from './Brand';
import {Highlight, Paper, useSheet} from './Vox';
import type {Graphic, Plan} from './types';

const cue = (g: Graphic, n: string, d = 99) => g.cues?.[n] ?? d;
const useT = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};
// overshoot pop, 0 → 1.15 → 1
const pop = (t: number, at: number) => {
  const d = t - at;
  return d < 0 ? 0 : d < 0.09 ? (d / 0.09) * 1.15 : d < 0.2 ? 1.15 - 0.15 * ((d - 0.09) / 0.11) : 1;
};

// ------------------------------------------------------------------ split layout: Riz in a window, paper above
export const SPLIT = {scale: 0.78, faceY: 1010, top: 745, bottom: 400, side: 60};
// 4:5 (LinkedIn, 1350 tall): the graphic takes the top ~680px, Riz's window sits above the caption band
export const SPLIT_45 = {scale: 0.64, faceY: 905, top: 680, bottom: 270, side: 200};
// 16:9 (landscape): the graphic takes a panel on the left, Riz sits in a portrait window on the right, clear of
// the caption band. Insets are per side; faceX/faceY place his face in the window.
export const SPLIT_169 = {scale: 0.82, faceX: 1530, faceY: 430, top: 120, bottom: 230, left: 1190, right: 70,
  panel: {x: 40, y: 150, w: 1120, h: 700}};
export const isLandscape = (p: Plan) => p.format.width > p.format.height;
export const splitGeom = (p: Plan) => (p.format.height < 1500 ? SPLIT_45 : SPLIT);
export const splitAt = (p: Plan, T: number) => {
  let k = 0;
  for (const g of p.graphics ?? []) {
    if (!g.props?.split) continue;
    const t = T - g.at;
    if (t < 0 || t > g.dur) continue;
    k = Math.max(k, Math.min(ease(t, 0, 0.45), easeOutIn(t, g.dur, 0.35)));
  }
  return k;
};
export const SplitBackdrop: React.FC<{p: Plan}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const k = splitAt(p, frame / fps);
  return k > 0 ? <AbsoluteFill style={{opacity: Math.min(1, k * 2)}}><Paper /></AbsoluteFill> : null;
};

// ------------------------------------------------------------------ a keycap: cream top, ink side, pressed down
const Key: React.FC<{label: string; size: number; down: number; scale?: number; rot?: number}> = ({label, size, down, scale = 1, rot = 0}) => {
  const depth = size * 0.09;
  return (
    <div style={{position: 'relative', width: size, height: size + depth, transform: `scale(${scale}) rotate(${rot}deg)`}}>
      <div style={{position: 'absolute', left: 0, top: depth, width: size, height: size, borderRadius: size * 0.16, background: C.ink}} />
      <div style={{position: 'absolute', left: 0, top: depth * down, width: size, height: size, borderRadius: size * 0.16, background: C.cream,
        border: `${size * 0.03}px solid ${C.ink}`, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: DISPLAY, fontWeight: 900, fontSize: size * 0.4, color: C.ink, letterSpacing: '-0.04em'}}>{label}</div>
    </div>
  );
};

// keys pressed in turn (copy, paste, copy, paste…); optional coral strike-through at the 'strike' cue
export const KeyCaps: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useT();
  const keys: string[] = g.props?.keys ?? ['⌘C', '⌘V'];
  const size = g.props?.size ?? 190;
  const every = g.props?.every ?? 0.32;
  const presses = g.props?.presses ?? 8;
  const out = easeOutIn(t, g.dur, 0.2);
  const strike = ease(t, cue(g, 'strike'), 0.3);
  const y = g.props?.y ?? p.format.height * 0.53;
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', top: y, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div style={{position: 'relative', display: 'flex', gap: size * 0.25}}>
          {keys.map((k, i) => {
            // which press is happening now: presses alternate between keys
            let down = 0;
            for (let n = 0; n < presses; n++) {
              if (n % keys.length !== i) continue;
              const d = t - (0.05 + n * every);
              if (d >= 0 && d < every * 0.8) down = d < 0.05 ? d / 0.05 : Math.max(0, 1 - (d - 0.05) / 0.12);
            }
            return <Key key={k} label={k} size={size} down={down} scale={pop(t, 0.06 * i)} rot={(i ? 4 : -4)} />;
          })}
          {strike > 0 ? (
            <svg style={{position: 'absolute', left: -30, top: 0, overflow: 'visible'}} width={keys.length * size * 1.25 + 60} height={size}>
              <path d={`M0 ${size * 0.62} C ${size} ${size * 0.5}, ${size * 1.6} ${size * 0.45}, ${keys.length * size * 1.25 + 40} ${size * 0.3}`}
                fill="none" stroke={C.coral} strokeWidth={22} strokeLinecap="round" strokeDasharray={1200} strokeDashoffset={1200 * (1 - strike)} />
            </svg>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ a file chip: icon + name, for docs/sheets/folders
const FileIcon: React.FC<{type: string; s: number}> = ({type, s}) => {
  const fill = type === 'sheet' ? C.amber : type === 'folder' ? C.cream : C.coral;
  if (type === 'folder') {
    return (
      <svg width={s * 1.2} height={s} viewBox="0 0 48 40">
        <path d="M3 8 h14 l4 5 h24 v24 h-42 z" fill={C.amber} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
      </svg>
    );
  }
  return (
    <svg width={s * 0.8} height={s} viewBox="0 0 32 40">
      <path d="M3 3 h18 l8 8 v26 h-26 z" fill={fill} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
      <path d="M8 20 h16 M8 27 h12" stroke={C.ink} strokeWidth={3} strokeLinecap="round" />
    </svg>
  );
};
export const Chip: React.FC<{type: string; label: string; size: number; at?: boolean; ring?: number}> = ({type, label, size, at, ring = 0}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.3, background: C.paper, border: `${size * 0.08}px solid ${C.ink}`,
    borderRadius: size * 0.5, padding: `${size * 0.18}px ${size * 0.5}px ${size * 0.18}px ${size * 0.3}px`, boxShadow: `${size * 0.1}px ${size * 0.12}px 0 ${C.ink}`,
    outline: ring > 0 ? `${size * 0.12}px solid rgba(234,106,71,${ring})` : undefined, outlineOffset: size * 0.08}}>
    <FileIcon type={type} s={size} />
    <span style={{fontFamily: DISPLAY, fontWeight: 800, fontSize: size * 0.72, color: C.ink, letterSpacing: '-0.02em', whiteSpace: 'nowrap'}}>
      {at ? <span style={{color: C.coral}}>@</span> : null}{label}
    </span>
  </div>
);

const FILES = [
  {type: 'doc', label: 'Q3 sales report'},
  {type: 'doc', label: 'client feedback doc'},
  {type: 'sheet', label: '2026 roadmap'},
  {type: 'folder', label: 'meeting notes'},
];

// ------------------------------------------------------------------ the app, as a schematic: where to click
// cues: ask (the top-right button), panel (the side panel opens), at (the @ key), dropdown, docs/sheets/folders, tag
export const DrivePanel: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useT();
  const W = p.format.width;
  const x0 = 80, y0 = 290, w = W - 160, h = 410;
  const inP = ease(t, 0.1, 0.45), out = easeOutIn(t, g.dur, 0.3);
  const ask = pop(t, cue(g, 'ask'));
  const ring = t > cue(g, 'ask') ? ((t - cue(g, 'ask')) * 1.3) % 1 : 0;
  const panel = ease(t, cue(g, 'panel'), 0.45);
  const atQ = pop(t, cue(g, 'at'));
  const drop = (i: number) => ease(t, cue(g, 'dropdown') + i * 0.08, 0.3);
  const lit = (type: string) => {
    const c = type === 'doc' ? cue(g, 'docs') : type === 'sheet' ? cue(g, 'sheets') : cue(g, 'folders');
    return t >= c && t < c + 0.7 ? 1 - (t - c) / 0.7 : 0;
  };
  const px = x0 + w - 430;                       // side panel's left edge
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', left: x0, top: y0, width: w, height: h, transform: `translateY(${(1 - inP) * -40}px)`, opacity: inP,
        background: C.cream, border: `5px solid ${C.ink}`, borderRadius: 26, boxShadow: `9px 10px 0 ${C.ink}`, overflow: 'hidden'}}>
        {/* the files, as rows */}
        {[0, 1, 2, 3, 4].map((i) => (
          <div key={i} style={{position: 'absolute', left: 40, top: 90 + i * 60, display: 'flex', alignItems: 'center', gap: 18, opacity: ease(t, 0.2 + i * 0.05, 0.3)}}>
            <FileIcon type={i === 2 ? 'sheet' : i === 4 ? 'folder' : 'doc'} s={40} />
            <div style={{width: 160 + random(`row${i}`) * 200, height: 16, borderRadius: 8, background: C.ink, opacity: 0.18}} />
          </div>
        ))}
        {/* the top-right button */}
        {ask > 0 ? (
          <div style={{position: 'absolute', right: 26, top: 20, transform: `scale(${ask})`, transformOrigin: 'right center'}}>
            <div style={{position: 'absolute', inset: -6, borderRadius: 40, border: `5px solid ${C.coral}`, transform: `scale(${1 + ring * 0.35})`, opacity: (1 - ring) * (t < cue(g, 'panel') + 0.6 ? 1 : 0)}} />
            <div style={{background: C.coral, border: `4px solid ${C.ink}`, borderRadius: 40, padding: '4px 22px 8px', fontFamily: DISPLAY, fontWeight: 900,
              fontSize: 34, color: C.ink, letterSpacing: '-0.02em'}}>✦ ask gemini</div>
          </div>
        ) : null}
        {/* the side panel, with the prompt bar and the dropdown */}
        {panel > 0 ? (
          <div style={{position: 'absolute', left: px - 20, top: 86, width: 430, bottom: 0, transform: `translateX(${(1 - panel) * 460}px)`,
            background: C.paper, borderLeft: `5px solid ${C.ink}`, borderTop: `5px solid ${C.ink}`, borderTopLeftRadius: 22}}>
            {FILES.map((f, i) => (
              <div key={f.label} style={{position: 'absolute', left: 18, top: 16 + i * 58, opacity: drop(i), transform: `translateY(${(1 - drop(i)) * 30}px) scale(0.62)`, transformOrigin: 'left top'}}>
                <Chip type={f.type} label={f.label} size={56} ring={lit(f.type)} />
              </div>
            ))}
            <div style={{position: 'absolute', left: 18, right: 18, bottom: 18, height: 58, borderRadius: 29, border: `4px solid ${C.ink}`, background: C.cream,
              display: 'flex', alignItems: 'center', paddingLeft: 22, fontFamily: DISPLAY, fontWeight: 900, fontSize: 36, color: C.coral}}>
              <span style={{transform: `scale(${atQ})`, display: 'inline-block'}}>{atQ > 0 ? '@' : ''}</span>
              <span style={{width: 4, height: 34, background: C.ink, marginLeft: 6, opacity: Math.floor(t * 2.5) % 2 ? 1 : 0.15}} />
            </div>
          </div>
        ) : null}
      </div>
      {/* the @ key, pressed */}
      {atQ > 0 && t < cue(g, 'at') + 1.6 ? (
        <div style={{position: 'absolute', left: x0 + 70, top: y0 + 160, opacity: easeOutIn(t, cue(g, 'at') + 1.6, 0.2)}}>
          <Key label="@" size={170} scale={atQ} rot={-6} down={t - cue(g, 'at') < 0.2 ? 1 : 0} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ hero: three files, one prompt, one answer
// cues: c1, c2, c3 (each @ lands), ask/asked (the question types), read (the files converge into the answer)
export const VoxPrompt: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const {t, clip} = useSheet(g);
  const W = p.format.width;
  const q: string = g.props?.question ?? '';
  const typed = Math.round(q.length * Math.min(1, Math.max(0, (t - cue(g, 'ask')) / Math.max(0.3, cue(g, 'asked') - cue(g, 'ask')))));
  const read = ease(t, cue(g, 'read'), 0.55);
  const up = ease(t, cue(g, 'read'), 0.6) * 200;
  const cardTop = 470 - up;
  const chipY = (i: number) => cardTop + 50 + i * 104;
  const hx = W / 2, hy = 1040;                    // where the files meet: the answer
  return (
    <AbsoluteFill style={{clipPath: clip}}>
      <Paper />
      <div style={{position: 'absolute', left: 70, right: 70, top: cardTop, height: 640, background: C.cream, border: `6px solid ${C.ink}`, borderRadius: 34,
        boxShadow: `10px 12px 0 ${C.ink}`}}>
        <div style={{position: 'absolute', left: 50, right: 50, top: 370, fontFamily: DISPLAY, fontWeight: 700, fontSize: 46, lineHeight: 1.2, color: C.ink}}>
          {q.slice(0, typed)}
          {t > cue(g, 'ask') && t < cue(g, 'read') ? <span style={{display: 'inline-block', width: 5, height: 46, background: C.ink, marginLeft: 4, verticalAlign: 'middle', opacity: Math.floor(t * 2.5) % 2 ? 1 : 0.2}} /> : null}
        </div>
      </div>
      <svg width={W} height={p.format.height} style={{position: 'absolute'}}>
        {[0, 1, 2].map((i) => {
          const sx = 116, sy = chipY(i) + 36;          // out of the card's left edge and down the margin, clear of the text
          const d = `M${sx} ${sy} L ${38} ${sy} L ${38} ${hy + 10} L ${hx - 330} ${hy + 10}`;
          return <path key={i} d={d} fill="none" stroke={C.ink} strokeWidth={6} strokeLinecap="round" strokeDasharray={1400} strokeDashoffset={1400 * (1 - read)} opacity={read > 0 ? 1 : 0} />;
        })}
      </svg>
      {FILES.slice(0, 3).map((f, i) => {
        const s = pop(t, cue(g, `c${i + 1}`));
        return s > 0 ? (
          <div key={f.label} style={{position: 'absolute', left: 120, top: chipY(i), transform: `scale(${s}) rotate(${[-2, 1.5, -1][i]}deg)`, transformOrigin: 'left center'}}>
            <Chip type={f.type} label={f.label} size={62} at />
          </div>
        ) : null;
      })}
      {read > 0 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: hy - 40, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
          <div style={{transform: `scale(${pop(t, cue(g, 'read') + 0.45)}) rotate(-2deg)`}}>
            <Highlight text="3 biggest disconnects" p={ease(t, cue(g, 'read') + 0.55, 0.4)} size={66} serif />
          </div>
          {[520, 430, 580].map((bw, i) => {
            const s = ease(t, cue(g, 'read') + 0.75 + i * 0.16, 0.3);
            return (
              <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, opacity: s, transform: `translateX(${(1 - s) * -40}px)`}}>
                <span style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: 56, color: C.ink, width: 40}}>{i + 1}</span>
                <div style={{width: bw, height: 38, borderRadius: 19, background: C.amber, border: `4px solid ${C.ink}`}} />
              </div>
            );
          })}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ the folder: one file, then a whole folder
// mode 'folder' cues: folder (it appears and swallows the files), name, flag (the answer: a few files light up).
// mode 'limits': the folder sits right, smaller; cue skip greys out the files it may not read.
export const VoxFolder: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useT();
  const W = p.format.width;
  const limits = g.props?.mode === 'limits';
  const out = easeOutIn(t, g.dur, 0.3);
  const cx = limits ? W * 0.81 : W / 2, top = limits ? 320 : 300, sc = limits ? 0.5 : 1;
  const fw = 520, fh = 360;
  const folderIn = limits ? ease(t, 0.1, 0.4) : ease(t, cue(g, 'folder'), 0.35);
  const cols = 8, rows = 4, n = cols * rows, tw = 44, th = 56, gx = 14, gy = 18;
  const gridX = -((cols * tw + (cols - 1) * gx) / 2), gridY = 70;
  const flagged = [5, 12, 19, 26];
  const skipped = [2, 9, 15, 22, 29, 31];
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', left: cx, top, transform: `scale(${sc})`, transformOrigin: 'center top'}}>
        {/* the lone file, before the folder */}
        {!limits && t < cue(g, 'folder') + 0.4 ? (
          <div style={{position: 'absolute', left: -60, top: 120, transform: `scale(${pop(t, 0.1) * 3 * (1 - ease(t, cue(g, 'folder'), 0.4))})`}}>
            <FileIcon type="doc" s={60} />
          </div>
        ) : null}
        {folderIn > 0 ? (
          <div style={{position: 'absolute', left: -fw / 2, top: 0, width: fw, height: fh, transform: `scale(${0.6 + 0.4 * folderIn})`, opacity: folderIn}}>
            <div style={{position: 'absolute', left: 0, top: -34, width: 230, height: 50, background: C.amber, border: `5px solid ${C.ink}`, borderRadius: '16px 16px 0 0',
              fontFamily: DISPLAY, fontWeight: 900, fontSize: 30, color: C.ink, padding: '2px 18px', boxSizing: 'border-box', whiteSpace: 'nowrap',
              letterSpacing: '-0.02em'}}>{limits || t > cue(g, 'name') ? 'meeting notes' : ''}</div>
            <div style={{position: 'absolute', inset: 0, background: C.amber, border: `5px solid ${C.ink}`, borderRadius: '0 18px 18px 18px', boxShadow: `9px 10px 0 ${C.ink}`}} />
            {Array.from({length: n}).map((_, i) => {
              const r = Math.floor(i / cols), c = i % cols;
              const land = limits ? 1 : ease(t, cue(g, 'folder') + 0.15 + (i / n) * 1.1, 0.28);
              if (land <= 0) return null;
              const fx = (random(`fx${i}`) - 0.5) * 1400, fy = -300 - random(`fy${i}`) * 500;
              const x = fw / 2 + gridX + c * (tw + gx), y = gridY + r * (th + gy) - 30;
              const flag = !limits && flagged.includes(i) ? ease(t, cue(g, 'flag') + flagged.indexOf(i) * 0.08, 0.2) : 0;
              const skip = limits && skipped.includes(i) ? ease(t, cue(g, 'skip') + skipped.indexOf(i) * 0.06, 0.25) : 0;
              return (
                <div key={i} style={{position: 'absolute', left: x + fx * (1 - land), top: y + fy * (1 - land), width: tw, height: th,
                  background: flag > 0 ? C.coral : C.cream, border: `4px ${skip > 0.5 ? 'dashed' : 'solid'} ${C.ink}`, borderRadius: 6,
                  opacity: 1 - skip * 0.7, transform: `scale(${1 + flag * 0.25 * (1 - ease(t, cue(g, 'flag') + 0.4, 0.3))})`}} />
              );
            })}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

export const ExplainerView: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  switch (g.kind) {
    case 'keycaps': return <KeyCaps p={p} g={g} />;
    case 'drive-panel': return <DrivePanel p={p} g={g} />;
    case 'vox-prompt': return <VoxPrompt p={p} g={g} />;
    case 'vox-folder': return <VoxFolder p={p} g={g} />;
    case 'call-end': return <CallEnd p={p} g={g} />;
    case 'doc': return <Doc p={p} g={g} />;
    default: return null;
  }
};

// ------------------------------------------------------------------ the call ends (storytime): Riz's frame collapses
// into a video-call tile on a dark meeting background, "You left the meeting", then black. Cues: end (the label).
export const TILE = {w: 620, h: 820, top: 420};
export const tileAt = (p: Plan, T: number) => {
  for (const g of p.graphics ?? []) {
    if (g.kind !== 'call-end') continue;
    const t = T - g.at;
    if (t >= 0 && t <= g.dur) return ease(t, 0, 0.45);
  }
  return 0;
};
export const CallBackdrop: React.FC<{p: Plan}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return tileAt(p, frame / fps) > 0 ? <AbsoluteFill style={{backgroundColor: '#202124'}} /> : null;
};
export const CallEnd: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useT();
  const end = cue(g, 'end', 0.9);
  const label = ease(t, end, 0.2);
  const black = Math.min(1, Math.max(0, (t - end - 0.55) / 0.15));
  return (
    <AbsoluteFill>
      {label > 0 ? (
        <AbsoluteFill style={{backgroundColor: `rgba(32,33,36,${label})`, alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: '-apple-system, "SF Pro Display", "Helvetica Neue", Arial, sans-serif', fontSize: 64, fontWeight: 500,
            color: '#e8eaed', opacity: label}}>You left the meeting</div>
        </AbsoluteFill>
      ) : null}
      {black > 0 ? <AbsoluteFill style={{backgroundColor: 'black', opacity: black}} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ a real document, as it is (with Riz's own marks)
// mode 'full': the page fills the frame on a dark ground, a slow push into the crop. mode 'top': the page sits in the
// top half (props.split moves Riz below). crop: [x, y, w, h] as shares of the image, the part that must be read.
export const Doc: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const t = useT();
  const W = p.format.width, H = p.format.height;
  const full = g.props?.mode === 'full';
  const [cx, cy, cw, ch] = g.props?.crop ?? [0, 0, 1, 1];
  const iw = g.props?.w ?? 1000, ih = g.props?.h ?? 1000;
  const flush = !!g.props?.flush;              // Riz's way: full width, square, flush to the top edge
  const boxW = flush ? W : W - 100, boxTop = g.props?.top ?? (full ? H * 0.26 : 260);
  const boxH = Math.min(full ? H * 0.5 : 460, boxW * (ch * ih) / (cw * iw));   // the box hugs the part that must be read
  const k0 = Math.min(boxW / (cw * iw), boxH / (ch * ih));
  const push = 1 + (g.props?.push ?? 0.06) * Math.min(1, t / Math.max(0.5, g.dur));
  const k = k0 * push;
  const inP = ease(t, 0, 0.35), out = easeOutIn(t, g.dur, 0.25);
  const left = W / 2 - (cx + cw / 2) * iw * k, top = boxTop + boxH / 2 - (cy + ch / 2) * ih * k;
  return (
    <AbsoluteFill style={{opacity: Math.min(inP, out)}}>
      {full ? <AbsoluteFill style={{backgroundColor: '#111'}} /> : null}
      <div style={{position: 'absolute', left: flush ? 0 : 50, top: boxTop, width: boxW, height: boxH, overflow: 'hidden', borderRadius: flush ? 0 : 18,
        background: '#fff', boxShadow: flush ? 'none' : '0 20px 60px rgba(0,0,0,0.45)', transform: `translateY(${(1 - inP) * (flush ? 0 : 40)}px)`}}>
        <Img src={staticFile(g.props?.src)} style={{position: 'absolute', left: left - (flush ? 0 : 50), top: top - boxTop, width: iw * k, height: ih * k}} />
      </div>
    </AbsoluteFill>
  );
};
