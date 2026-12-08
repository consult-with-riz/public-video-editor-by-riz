// Analogy graphic (test-9): "GitHub is Google Drive, but for code", for a 16:9 frame. On the cut into the beat, Riz
// jumps right (the plan's segment offset) and a paper sheet holds the left of the frame; it is there from the cut's
// first frame, so the shifted video's edge never shows. Inside it: a Drive folder draws on, its twin flips to GitHub
// (ink, code files), then the mapping lands as pairs: folder = repository, files = files. Cues are seconds from the
// graphic's start: drive, code, repo, files. Template `drive-vs-repo`; new, needs Riz's yes.
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DISPLAY, MONO, SERIF, ease} from './Brand';
import {Paper} from './Vox';
import type {Graphic, Plan} from './types';

const cue = (g: Graphic, n: string, d = 99) => g.cues?.[n] ?? d;

// masked rise: up from behind a line, eased, no bounce
const Rise: React.FC<{p: number; children: React.ReactNode; style?: React.CSSProperties}> = ({p, children, style}) => (
  <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: '0.14em', marginBottom: '-0.14em', ...style}}>
    <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 110}%)`}}>{children}</span>
  </span>
);

// a folder with three sheets in it. code: ink folder, sheets marked </>. lit: 0-1 per sheet, coral
const Folder: React.FC<{w: number; code: boolean; draw: number; sheets: number[]; lit: number[]}> = ({w, code, draw, sheets, lit}) => {
  const h = w * 0.78;
  const body = code ? C.ink : C.amber;
  const len = 2 * (w + h) + 80;
  return (
    <svg width={w} height={h + 20} viewBox={`0 0 ${w} ${h + 20}`} style={{overflow: 'visible'}}>
      {/* back of the folder: the tab */}
      <path d={`M6 ${h * 0.14} h${w * 0.36} l${w * 0.07} ${h * 0.1} h${w * 0.55 - 12} v${h * 0.86} h${-(w - 12)} z`}
        fill={body} stroke={C.ink} strokeWidth={6} strokeLinejoin="round" opacity={Math.min(1, draw * 1.6)} />
      {/* the sheets, rising out of the folder */}
      {[0, 1, 2].map((i) => {
        const s = sheets[i] ?? 0;
        if (s <= 0) return null;
        const sw = w * 0.24, sh = sw * 1.25, x = w * 0.13 + i * w * 0.27, y = h * 0.3 - s * h * 0.12 + (1 - s) * h * 0.2;
        const l = lit[i] ?? 0;
        return (
          <g key={i} transform={`translate(${x} ${y}) rotate(${[-6, 1, 7][i]} ${sw / 2} ${sh})`} opacity={Math.min(1, s * 2)}>
            <path d={`M0 0 h${sw * 0.7} l${sw * 0.3} ${sw * 0.3} v${sh - sw * 0.3} h${-sw} z`} fill={l > 0.5 ? C.coral : C.cream} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
            {code ? (
              <text x={sw / 2} y={sh * 0.62} textAnchor="middle" fontFamily={MONO} fontWeight={700} fontSize={sw * 0.34} fill={l > 0.5 ? C.cream : C.coral}>{'</>'}</text>
            ) : (
              <path d={`M${sw * 0.18} ${sh * 0.45} h${sw * 0.64} M${sw * 0.18} ${sh * 0.62} h${sw * 0.5} M${sw * 0.18} ${sh * 0.79} h${sw * 0.58}`} stroke={C.ink} strokeWidth={4} strokeLinecap="round" />
            )}
          </g>
        );
      })}
      {/* front of the folder, drawn on as an outline, then filled */}
      <path d={`M6 ${h * 0.4} h${w - 12} v${h * 0.6} h${-(w - 12)} z`} fill={body} fillOpacity={Math.max(0, (draw - 0.5) * 2)}
        stroke={C.ink} strokeWidth={6} strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - Math.min(1, draw * 1.4))} />
    </svg>
  );
};

export const DriveVsRepo: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const W = p.format.width, H = p.format.height;
  const pw = g.props?.panel_w ?? Math.round(W * 0.4);        // the sheet's width; the plan shifts Riz right by about this much minus his margin
  const fw = 280;
  const drive = ease(t, cue(g, 'drive', 0.15), 0.6);
  const code = ease(t, cue(g, 'code'), 0.5);
  const repo = ease(t, cue(g, 'repo'), 0.45);
  const files = ease(t, cue(g, 'files'), 0.45);
  const sheetsAt = (start: number) => [0, 1, 2].map((i) => ease(t, start + 0.25 + i * 0.1, 0.35));
  // the files light in turn on "files", left and right together, then stay lit as a pair
  const lit = [0, 1, 2].map((i) => (t >= cue(g, 'files') + 0.15 + i * 0.18 ? 1 : 0));
  const colL = pw * 0.27, colR = pw * 0.72;
  const label = (text: string, p: number, serif = false, colour: string = C.ink) => (
    <Rise p={p}>
      <span style={{fontFamily: serif ? SERIF : DISPLAY, fontStyle: serif ? 'italic' : 'normal', fontWeight: serif ? 600 : 900,
        fontSize: serif ? 52 : 46, color: colour, letterSpacing: serif ? 0 : '-0.03em', whiteSpace: 'nowrap'}}>{text}</span>
    </Rise>
  );
  const row = (y: number, l: string, r: string, pr: number, serifR: boolean) => (
    <>
      <div style={{position: 'absolute', top: y, left: colL, transform: 'translateX(-50%)'}}>{label(l, pr)}</div>
      <div style={{position: 'absolute', top: y + 4, left: pw * 0.455, transform: `translateX(-50%) scaleX(${pr})`, fontFamily: DISPLAY, fontWeight: 900,
        fontSize: 46, color: C.coral}}>=</div>
      <div style={{position: 'absolute', top: y, left: colR, transform: 'translateX(-50%)'}}>{label(r, ease(t, (serifR ? cue(g, 'repo') : cue(g, 'files')) + 0.12, 0.45), serifR)}</div>
    </>
  );
  return (
    <AbsoluteFill>
      {/* the sheet: a straight-edged split, not a card. Present from the cut's first frame. */}
      <div style={{position: 'absolute', left: 0, top: 0, width: pw, height: H, overflow: 'hidden', borderRight: `4px solid ${C.ink}`,
        boxShadow: '14px 0 36px rgba(0,0,0,0.38), 4px 0 0 rgba(0,0,0,0.12)'}}>
        <Paper />
        {/* column heads */}
        <div style={{position: 'absolute', top: 200, left: colL, transform: 'translateX(-50%)'}}>{label('Google Drive', drive)}</div>
        <div style={{position: 'absolute', top: 200, left: colR, transform: 'translateX(-50%)'}}>{label('GitHub', code, false, C.coral)}</div>
        {/* the two folders */}
        <div style={{position: 'absolute', top: 310, left: colL - fw / 2}}>
          <Folder w={fw} code={false} draw={drive} sheets={sheetsAt(cue(g, 'drive', 0.15))} lit={lit} />
        </div>
        {code > 0 ? (
          <div style={{position: 'absolute', top: 310, left: colR - fw / 2, transform: `perspective(900px) rotateY(${(1 - code) * 90}deg)`, transformOrigin: 'left center'}}>
            <Folder w={fw} code draw={1} sheets={sheetsAt(cue(g, 'code'))} lit={lit} />
          </div>
        ) : null}
        {/* the mapping, as pairs */}
        {repo > 0 ? row(690, 'folder', 'repository', repo, true) : null}
        {files > 0 ? row(810, 'files', 'files', files, false) : null}
      </div>
    </AbsoluteFill>
  );
};

export const AnalogyView: React.FC<{p: Plan; g: Graphic}> = ({p, g}) => (g.kind === 'drive-vs-repo' ? <DriveVsRepo p={p} g={g} /> : null);
