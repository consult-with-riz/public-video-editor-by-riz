// A small motion system in the way an After Effects editor works: eased reveals from behind a mask, staggered
// words, short in/out times, no bouncy springs. All timings are in seconds and converted to frames.
import {interpolate} from 'remotion';
import {loadFont as loadSans} from '@remotion/google-fonts/InterTight';
import {loadFont as loadSerif} from '@remotion/google-fonts/InstrumentSerif';

export const SANS = loadSans('normal', {weights: ['600', '800'], subsets: ['latin']}).fontFamily;
export const SERIF = loadSerif('italic', {weights: ['400'], subsets: ['latin']}).fontFamily;
loadSerif('normal', {weights: ['400'], subsets: ['latin']});

export const expoOut = (t: number) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
export const cubicIn = (t: number) => t * t * t;
const clamp = (t: number) => Math.min(1, Math.max(0, t));

// 0 -> 1 over `dur` seconds starting at `start` seconds, eased out (fast, then a long settle)
export const inP = (frame: number, fps: number, start: number, dur: number) => expoOut(clamp((frame / fps - start) / dur));
// 1 -> 0 over the last `dur` seconds before `end`, eased in (slow, then gone)
export const outP = (frame: number, fps: number, end: number, dur: number) => 1 - cubicIn(clamp((frame / fps - (end - dur)) / dur));

// Text rising into view from behind an invisible line: the standard "masked reveal".
export const MaskRise: React.FC<{p: number; o?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({p, o = 1, children, style}) => (
  <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: '0.12em', marginBottom: '-0.12em', ...style}}>
    <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 105}%)`, opacity: o}}>{children}</span>
  </span>
);

export const shadow = '0 2px 3px rgba(0,0,0,0.35), 0 6px 22px rgba(0,0,0,0.35)';
export const lerp = (p: number, a: number, b: number) => interpolate(p, [0, 1], [a, b]);
