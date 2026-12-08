import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {MaskRise, SANS, SERIF, inP, lerp, outP, shadow} from './motion';
import type {Plan, Popup} from './types';

// Name tag: a thin vertical rule draws down, the name rises from behind a mask, the role follows in italic serif.
const NameTag: React.FC<{p: Plan; u: Popup}> = ({p, u}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rule = inP(frame, fps, 0, 0.35);
  const name = inP(frame, fps, 0.12, 0.5);
  const role = inP(frame, fps, 0.26, 0.5);
  const out = outP(frame, fps, u.hold_s, 0.3);
  const top = p.platform === 'instagram' ? 470 : 230;
  return (
    <AbsoluteFill style={{paddingTop: top, paddingLeft: 64, opacity: out}}>
      <div style={{display: 'flex', alignItems: 'stretch', gap: 18, transform: `translateY(${(1 - out) * -10}px)`}}>
        <div style={{width: 5, background: p.style.colours.accent, transformOrigin: 'top', transform: `scaleY(${rule})`, borderRadius: 3}} />
        <div style={{textShadow: shadow}}>
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 54, letterSpacing: '-0.02em', color: '#fff', lineHeight: 1.05}}>
            <MaskRise p={name}>{u.title}</MaskRise>
          </div>
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 40, color: 'rgba(255,255,255,0.92)', lineHeight: 1.1, marginTop: 2}}>
            <MaskRise p={role}>{u.subtitle}</MaskRise>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Stat: the number counts up in a big serif, the label rises underneath, a short rule wipes in between.
const Stat: React.FC<{p: Plan; u: Popup}> = ({p, u}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const count = inP(frame, fps, 0, 0.7);
  const rise = inP(frame, fps, 0, 0.4);
  const rule = inP(frame, fps, 0.2, 0.45);
  const label = inP(frame, fps, 0.3, 0.5);
  const out = outP(frame, fps, u.hold_s, 0.3);
  const raw = u.title ?? '';
  const target = Number(raw.replace(/[^\d.]/g, ''));
  const suffix = raw.replace(/[\d.,]/g, '');
  const shown = target ? Math.round(target * count).toLocaleString('en-US') + suffix : raw;
  const top = p.platform === 'instagram' ? 420 : 150;
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: top, opacity: out, textShadow: shadow}}>
      <div style={{fontFamily: SERIF, fontSize: 190, lineHeight: 0.95, color: '#fff', letterSpacing: '-0.02em',
        transform: `translateY(${lerp(rise, 40, 0)}px) scale(${lerp(rise, 0.94, 1)})`, opacity: rise}}>{shown}</div>
      <div style={{width: 120, height: 3, background: p.style.colours.accent, margin: '10px 0 14px', transform: `scaleX(${rule})`}} />
      <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 32, letterSpacing: '0.14em', textTransform: 'uppercase', color: '#fff'}}>
        <MaskRise p={label}>{u.subtitle}</MaskRise>
      </div>
    </AbsoluteFill>
  );
};

// Emoji as a die-cut sticker: white outline, overshoot then settle, a quick tilt, a fast exit.
const Sticker: React.FC<{p: Plan; u: Popup; index: number}> = ({p, u, index}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = t < 0.12 ? lerp(t / 0.12, 0, 1.18) : t < 0.26 ? lerp((t - 0.12) / 0.14, 1.18, 0.96) : t < 0.36 ? lerp((t - 0.26) / 0.1, 0.96, 1) : 1;
  const out = outP(frame, fps, u.hold_s, 0.18);
  const pos = u.pos ?? {x: index % 2 === 0 ? 220 : p.format.width - 220, y: 700};
  const dir = pos.x < p.format.width / 2 ? -1 : 1;
  const tilt = dir * (8 + 10 * Math.max(0, 1 - t / 0.3));
  const outline = 'drop-shadow(3px 0 0 #fff) drop-shadow(-3px 0 0 #fff) drop-shadow(0 3px 0 #fff) drop-shadow(0 -3px 0 #fff) drop-shadow(0 10px 16px rgba(0,0,0,0.35))';
  return (
    <div style={{position: 'absolute', left: pos.x - 90, top: pos.y - 90, width: 180, height: 180, fontSize: 140, lineHeight: '180px',
      textAlign: 'center', filter: outline, transform: `scale(${s * (0.6 + 0.4 * out)}) rotate(${tilt}deg)`, opacity: out}}>
      {u.content}
    </div>
  );
};

// Slam: a short word or two punched onto the screen big, tilted, and gone.
const Slam: React.FC<{p: Plan; u: Popup; index: number}> = ({p, u, index}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = t < 0.06 ? 1.6 - 0.65 * (t / 0.06) : t < 0.13 ? 0.95 + 0.05 * ((t - 0.06) / 0.07) : 1 + 0.03 * (t - 0.13);
  const out = outP(frame, fps, u.hold_s, 0.15);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', paddingBottom: p.format.height * 0.12, opacity: out}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 132, letterSpacing: '-0.035em', color: '#fff', lineHeight: 0.9,
        textShadow: '0 0 3px rgba(0,0,0,0.7), 0 10px 34px rgba(0,0,0,0.5)', transform: `scale(${s}) rotate(${index % 2 ? 3 : -3}deg)`}}>
        {u.title}
      </div>
      <div style={{height: 10, width: 220 * Math.min(1, t / 0.18), background: p.style.colours.accent, marginTop: 14, transform: `rotate(${index % 2 ? 3 : -3}deg)`}} />
    </AbsoluteFill>
  );
};

export const PopupView: React.FC<{p: Plan; u: Popup; index: number}> = ({p, u, index}) =>
  u.kind === 'name' ? <NameTag p={p} u={u} /> : u.kind === 'stat' ? <Stat p={p} u={u} /> : u.kind === 'slam' ? <Slam p={p} u={u} index={index} /> : <AbsoluteFill><Sticker p={p} u={u} index={index} /></AbsoluteFill>;
