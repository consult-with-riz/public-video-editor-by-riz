import {AbsoluteFill, Freeze, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Caption, Plan, Segment} from './types';
import {PopupView} from './Popups';
import {GraphicView} from './Graphics';
import {TemplateView} from './Templates';
import {VoxView} from './Vox';
import {CallBackdrop, ExplainerView, SPLIT_169, SplitBackdrop, TILE, isLandscape, splitAt, splitGeom, tileAt} from './Explainer';
import {GitHubView} from './GitHub';
import {AnalogyView} from './Analogy';
import {C, DISPLAY, POPPINS, SERIF as BSERIF} from './Brand';
import {Sound} from './Sound';

import {MaskRise, SANS, SERIF, expoOut, inP, outP, shadow} from './motion';

// Safe margins (px) the platform's own interface covers; captions and titles stay inside them.
const SAFE = {
  instagram: {top: 250, bottom: 440},
  linkedin: {top: 60, bottom: 120},
  youtube: {top: 60, bottom: 140},
};

// One shot: the crop, the base framing (alternating punch-ins), a slow push-in across the shot, the section's
// entrance transition, and impact zooms (a fast punch with a little shake) on the words the cut marks.
const Shot: React.FC<{p: Plan; s: Segment}> = ({p, s}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const k = p.format.width / p.crop.w;
  const len = Math.max(1, (s.out_end - s.out_start) * fps);
  const originY = (p.face_centre_y * p.source_info.height - p.crop.y) * k;
  let scale = s.zoom * (1 + (s.push ?? 0) * Math.min(1, frame / len));
  let tx = 0, ty = 0, blur = 0, bright = 1;
  // entrance transitions (first few frames of a section)
  const tIn = frame / fps;
  if (s.transition === 'whip') {
    const q = expoOut(Math.min(1, tIn / 0.22));
    tx = (1 - q) * p.format.width * 0.12;       // overscaled while moving, so no frame edge ever shows
    scale *= 1 + (1 - q) * 0.3;
    blur = (1 - q) * 22;
  } else if (s.transition === 'zoomblur') {
    const q = expoOut(Math.min(1, tIn / 0.26));
    scale *= 1 + (1 - q) * 0.45;
    blur = (1 - q) * 16;
  } else if (s.transition === 'glow') {       // comes out of the bloom: overexposed and soft, settling
    const q = expoOut(Math.min(1, tIn / 0.4));
    bright = 1 + (1 - q) * 1.4;
    blur = (1 - q) * 14;
    scale *= 1 + (1 - q) * 0.06;
  }
  if (s.transition_out === 'glow') {          // the outgoing shot blooms up into the light before the cut
    const left = (len - frame) / fps;
    const q = Math.max(0, 1 - left / 0.22);
    bright *= 1 + q * q * 1.4;
    blur = Math.max(blur, q * q * 14);
    scale *= 1 + q * 0.04;
  }
  // impacts inside this shot
  for (const im of p.impacts ?? []) {
    const d = s.out_start + frame / fps - im.at;
    if (d >= 0 && d < 0.45) {
      const q = d < 0.06 ? d / 0.06 : 1 - expoOut((d - 0.06) / 0.39);
      scale *= 1 + (im.zoom - 1) * q;
      if (im.shake && d < 0.25) {
        const a = (1 - d / 0.25) * 14;
        tx += Math.sin(d * 140) * a;
        ty += Math.cos(d * 117) * a;
      }
    }
  }
  const video = (
    <OffthreadVideo
      src={staticFile(p.video_src)}
      startFrom={Math.round(s.src_in * fps)}
      muted={s.kind === 'freeze' || p.source_volume === 0 || p.layers?.voice === false}
      playbackRate={s.speed ?? 1}
      volume={(f: number) => (s.volume ?? p.source_volume ?? 1) * Math.min(1, f / 2, (len - f) / 2)}
      style={{position: 'absolute', width: p.source_info.width * k, height: p.source_info.height * k, left: -p.crop.x * k, top: -p.crop.y * k}}
    />
  );
  // match-cut alignment (planner): the incoming take shifted and/or flipped to line up with the outgoing one
  if (s.offset) { tx += s.offset[0]; ty += s.offset[1]; }
  scale *= s.overscale ?? 1;
  // split layout: Riz shrinks into a framed window low in the frame while a graphic takes the top
  const sk = splitAt(p, s.out_start + frame / fps);
  const shot = (
    <AbsoluteFill style={{overflow: 'hidden', transform: `translate(${tx}px, ${ty}px) scale(${scale})${s.mirror ? ' scaleX(-1)' : ''}`, transformOrigin: `50% ${originY}px`,
      filter: [blur > 0.3 ? `blur(${blur}px)` : '', bright > 1.01 ? `brightness(${bright}) saturate(${1 + (bright - 1) * 0.3})` : ''].join(' ').trim() || undefined}}>
      {s.kind === 'freeze' ? <Freeze frame={0}>{video}</Freeze> : video}
    </AbsoluteFill>
  );
  // call tile (storytime): Riz's frame collapses into a video-call tile
  const tk = tileAt(p, s.out_start + frame / fps);
  if (tk > 0) {
    const W = p.format.width, H = p.format.height;
    const x0 = (W - TILE.w) / 2, x1 = x0 + TILE.w, y0 = TILE.top, y1 = y0 + TILE.h;
    const ins = (a: number, b: number) => a * tk + b * (1 - tk);
    const k2 = ins(TILE.h / H * 1.15, 1);
    return (
      <AbsoluteFill style={{clipPath: `inset(${ins(y0, 0)}px ${ins(W - x1, 0)}px ${ins(H - y1, 0)}px ${ins(x0, 0)}px round ${24 * tk}px)`}}>
        <AbsoluteFill style={{transform: `scale(${k2})`, transformOrigin: `50% ${(y0 + y1) / 2}px`}}>{shot}</AbsoluteFill>
      </AbsoluteFill>
    );
  }
  if (p.band) {               // band layout: the whole landscape shot across a taller frame, clipped to its band
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, top: p.band.y, width: p.format.width, height: p.band.h, overflow: 'hidden'}}>{shot}</div>
      </AbsoluteFill>
    );
  }
  if (sk <= 0) return shot;
  const H = p.format.height, W = p.format.width;
  if (isLandscape(p)) {       // 16:9: a portrait window on the right, the graphic panel on the left
    const G = SPLIT_169;
    const sc = 1 - (1 - G.scale) * sk;
    const dx = (G.faceX - (W / 2) * sc) * sk, dy = (G.faceY - p.face_centre_y * H * sc) * sk;
    const ins = (v: number) => v * sk, r = 32 * sk;
    const box = {left: ins(G.left), right: ins(G.right), top: ins(G.top), bottom: ins(G.bottom)};
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: box.left + 12 * sk, right: box.right - 12 * sk, top: box.top + 14 * sk, bottom: box.bottom - 14 * sk, borderRadius: r, background: C.ink}} />
        <AbsoluteFill style={{clipPath: `inset(${box.top}px ${box.right}px ${box.bottom}px ${box.left}px round ${r}px)`}}>
          <AbsoluteFill style={{transform: `translate(${dx}px, ${dy}px) scale(${sc})`, transformOrigin: '0 0'}}>{shot}</AbsoluteFill>
        </AbsoluteFill>
        <div style={{position: 'absolute', ...box, borderRadius: r, border: `${7 * sk}px solid ${C.ink}`}} />
      </AbsoluteFill>
    );
  }
  // the window: a crop around Riz's head and shoulders between the graphic above and the captions below
  const SPLIT = splitGeom(p);
  const sc = 1 - (1 - SPLIT.scale) * sk;
  const dy = (SPLIT.faceY - p.face_centre_y * H * SPLIT.scale) * sk;
  const top = SPLIT.top * sk, bottom = SPLIT.bottom * sk, side = SPLIT.side * sk, r = 40 * sk;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: side + 14 * sk, right: side - 14 * sk, top: top + 16 * sk, bottom: bottom - 16 * sk, borderRadius: r, background: C.ink}} />
      <AbsoluteFill style={{clipPath: `inset(${top}px ${side}px ${bottom}px ${side}px round ${r}px)`}}>
        <AbsoluteFill style={{transform: `translateY(${dy}px) scale(${sc})`, transformOrigin: '50% 0'}}>{shot}</AbsoluteFill>
      </AbsoluteFill>
      <div style={{position: 'absolute', left: side, right: side, top, bottom, borderRadius: r, border: `${8 * sk}px solid ${C.ink}`, width: W - 2 * side, boxSizing: 'border-box'}} />
    </AbsoluteFill>
  );
};

// The ending eases out: a fade to black over the last fade_out_s, so the reel settles instead of stopping.
const FadeOut: React.FC<{p: Plan}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps, d = p.fade_out_s ?? 0;
  const o = d > 0 ? Math.min(1, Math.max(0, (t - (p.duration - d)) / d)) : 0;
  return o > 0 ? <AbsoluteFill style={{backgroundColor: 'black', opacity: o * o * (3 - 2 * o)}} /> : null;
};

// A white flash over the cut: the start of the edit, cold-open hits, freeze-frames, 'flash' transitions.
const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const o = 1 - expoOut(Math.min(1, frame / (0.2 * fps)));
  return <AbsoluteFill style={{backgroundColor: '#fff', opacity: o * 0.9}} />;
};

// The glow (CapCut-style bloom): a warm light leak in the brand's cream and amber that swells into the cut and
// burns off after it. Starts GLOW_PRE before the cut.
const GLOW_PRE = 0.22;
const Glow: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps - GLOW_PRE;                // 0 = the cut
  const o = t < 0 ? Math.pow(1 + t / GLOW_PRE, 2) : 1 - expoOut(Math.min(1, t / 0.45));
  const drift = (frame / fps) * 120;
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: o}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 70% 55% at ${30 + drift * 0.2}% 38%, rgba(255,250,240,0.95), rgba(241,235,222,0.55) 40%, rgba(215,154,54,0.25) 70%, rgba(0,0,0,0) 100%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 45% 35% at ${85 - drift * 0.15}% 75%, rgba(234,106,71,0.45), rgba(0,0,0,0) 70%)`}} />
    </AbsoluteFill>
  );
};

// emphasis: serif italic by default; a plan can give it weight and the accent colour where thin cream won't read
// over the footage (5 Nov, test-5: "gold" over white gingham)
const renderEmphasis = (text: string, emph: string[], st?: {weight?: number; colour?: string; size?: number; font?: string}) => {
  if (!emph.length) return text;
  const parts: React.ReactNode[] = [];
  let rest = text;
  for (const e of emph) {
    const i = rest.indexOf(e);
    if (i < 0) continue;
    parts.push(rest.slice(0, i), <span key={e} style={{...(st?.font === 'sans' ? {} : {fontFamily: BSERIF, fontStyle: 'italic' as const}), fontWeight: st?.weight ?? 400, fontSize: `${st?.size ?? 1.1}em`, letterSpacing: 0, color: st?.colour ?? C.cream}}>{e}</span>);
    rest = rest.slice(i + e.length);
  }
  parts.push(rest);
  return parts;
};

const CaptionView: React.FC<{p: Plan; c: Caption}> = ({p, c}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ig = p.platform === 'instagram';
  const t = frame / fps;
  if (c.kind === 'teaser' || c.kind === 'freeze') {      // cold-open and freeze lines: big, centred, slammed in
    const s = t < 0.07 ? 1.35 - 0.4 * (t / 0.07) : t < 0.14 ? 0.95 + 0.05 * ((t - 0.07) / 0.07) : 1;
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', paddingTop: p.format.height * 0.18}}>
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: c.kind === 'freeze' ? 118 : 96, letterSpacing: '-0.03em',
          textTransform: 'uppercase', color: '#fff', textAlign: 'center', maxWidth: p.format.width * 0.9, lineHeight: 0.95,
          textShadow: '0 0 3px rgba(0,0,0,0.8), 0 6px 30px rgba(0,0,0,0.55)', transform: `scale(${s}) rotate(${c.kind === 'freeze' ? -4 : 0}deg)`}}>
          {c.text}
        </div>
      </AbsoluteFill>
    );
  }
  const pop = ig ? (t < 0.05 ? 0.78 + 0.32 * (t / 0.05) : t < 0.11 ? 1.1 - 0.1 * ((t - 0.05) / 0.06) : 1) : 0.97 + 0.03 * inP(frame, fps, 0, 0.2);
  const rise = inP(frame, fps, 0, ig ? 0.1 : 0.2);
  const bottom = SAFE[p.platform].bottom + (ig ? 90 : 70);
  const multi = new Set(p.captions.map((x: any) => x.speaker)).size > 1;   // a speaker dash needs two speakers (test-11)
  const raw = (c.new_turn && !ig && multi ? '– ' : '') + c.text;
  const text = p.caption_case === 'lower' ? raw.toLowerCase().replace(/\bi\b/g, 'I') : raw;
  return (
    <AbsoluteFill style={p.caption_y ? {alignItems: 'center', paddingTop: p.caption_y - (p.caption_size ?? 70) * 0.6} : {justifyContent: 'flex-end', alignItems: 'center', paddingBottom: bottom}}>
      <div style={{fontFamily: p.caption_font === 'poppins' ? POPPINS : DISPLAY, fontWeight: p.caption_font === 'poppins' ? 700 : 800, fontSize: p.caption_size ?? (ig ? 70 : 50), lineHeight: 1.08,
        letterSpacing: ig ? '-0.02em' : '-0.01em', color: '#fff', textAlign: 'center', maxWidth: p.format.width * 0.84,
        textShadow: '0 0 2px rgba(0,0,0,0.9), 0 3px 6px rgba(0,0,0,0.55), 0 8px 24px rgba(0,0,0,0.35)',
        transform: `translateX(${(c as any).dx ?? 0}px) translateY(${(1 - rise) * 10}px) scale(${pop})`, opacity: Math.min(1, rise * 2)}}>
        {Object.keys(p.caption_colours ?? {}).length
          ? text.split(' ').map((w, i) => {
              const col = (p.caption_colours ?? {})[w.toLowerCase().replace(/[^a-z0-9*]/g, '')];
              return <span key={i} style={{color: col ?? '#fff'}}>{(i ? ' ' : '') + w}</span>;
            })
          : renderEmphasis(text, c.emphasis ?? [], p.caption_emphasis)}
      </div>
    </AbsoluteFill>
  );
};

const Title: React.FC<{p: Plan}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const hold = p.title?.hold_s ?? 3.5;
  const out = outP(frame, fps, hold, 0.35);
  const [l1 = '', l2 = ''] = p.title?.lines ?? [];
  const words = l1.split(' ');
  const lead = /:$/.test(words[0]) ? words.shift()! : null;   // "POV:" style lead-ins get the bold sans
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: SAFE[p.platform].top + 30, opacity: out, textShadow: shadow,
      transform: `translateY(${(1 - out) * -12}px)`}}>
      <div style={{fontSize: 58, lineHeight: 1.08, color: '#fff', textAlign: 'center', maxWidth: p.format.width * 0.84, textWrap: 'balance'} as React.CSSProperties}>
        {lead ? <MaskRise p={inP(frame, fps, 0, 0.45)} style={{fontFamily: SANS, fontWeight: 800, letterSpacing: '-0.02em', marginRight: 14}}>{lead}</MaskRise> : null}
        {words.map((w, i) => (
          <MaskRise key={i} p={inP(frame, fps, 0.08 + 0.05 * (i + (lead ? 1 : 0)), 0.5)} style={p.title?.style === 'bold' ? {fontFamily: DISPLAY, fontWeight: 900, letterSpacing: '-0.02em', marginRight: 14} : {fontFamily: SERIF, fontStyle: 'italic', marginRight: 14}}>{w}</MaskRise>
        ))}
      </div>
      {l2 ? (
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: '0.14em', textTransform: 'uppercase', color: 'rgba(255,255,255,0.9)', marginTop: 12}}>
          <MaskRise p={inP(frame, fps, 0.35, 0.5)}>{l2}</MaskRise>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Edit: React.FC<Plan> = (p) => {
  const {fps} = useVideoConfig();
  const f = (s: number) => Math.round(s * fps);
  const on = (k: keyof NonNullable<Plan['layers']>) => p.layers?.[k] !== false;
  const video = on('video');
  return (
    <AbsoluteFill style={{backgroundColor: video ? 'black' : 'transparent'}}>
      {video ? <SplitBackdrop p={p} /> : null}
      {video ? <CallBackdrop p={p} /> : null}
      {video ? p.segments.map((s, i) => (
        <Sequence key={i} from={f(s.out_start)} durationInFrames={Math.max(1, f(s.out_end) - f(s.out_start))}>
          <Shot p={p} s={s} />
        </Sequence>
      )) : null}
      {!video ? null : p.segments.filter((s) => s.transition === 'flash').map((s, i) => (
        <Sequence key={`f${i}`} from={f(s.out_start)} durationInFrames={Math.max(1, f(0.25))}>
          <Flash />
        </Sequence>
      ))}
      {!video ? null : p.segments.filter((s) => s.transition === 'glow').map((s, i) => (
        <Sequence key={`gl${i}`} from={Math.max(0, f(s.out_start - GLOW_PRE))} durationInFrames={f(GLOW_PRE + 0.5)}>
          <Glow />
        </Sequence>
      ))}
      {!on('captions') || p.captions_off ? null : p.captions.map((c, i) => (
        <Sequence key={`c${i}`} from={f(c.start)} durationInFrames={Math.max(1, f(c.end) - f(c.start))}>
          <CaptionView p={p} c={c} />
        </Sequence>
      ))}
      {!on('graphics') ? null : p.popups.map((u, i) => (
        <Sequence key={`p${i}`} from={f(u.at)} durationInFrames={Math.max(1, f(u.hold_s))}>
          <PopupView p={p} u={u} index={i} />
        </Sequence>
      ))}
      {!on('graphics') ? null : (p.graphics ?? []).map((g, i) => (
        <Sequence key={`g${i}`} from={f(g.at)} durationInFrames={Math.max(1, f(g.dur))}>
          <GraphicView p={p} g={g} />
          <TemplateView p={p} g={g} />
          <VoxView p={p} g={g} />
          <ExplainerView p={p} g={g} />
          {isLandscape(p) && g.props?.split ? (
            <div style={{position: 'absolute', left: SPLIT_169.panel.x, top: SPLIT_169.panel.y, width: SPLIT_169.panel.w, height: SPLIT_169.panel.h, overflow: 'hidden'}}>
              <GitHubView p={{...p, format: {...p.format, width: SPLIT_169.panel.w}}} g={g} />
            </div>
          ) : <GitHubView p={p} g={g} />}
          <AnalogyView p={p} g={g} />
        </Sequence>
      ))}
      <Sound p={p} />
      {video && p.fade_out_s ? <FadeOut p={p} /> : null}
      {on('graphics') && p.title ? (
        <Sequence from={f(p.title.start ?? 0)} durationInFrames={f(p.title.hold_s)}>
          <Title p={p} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
