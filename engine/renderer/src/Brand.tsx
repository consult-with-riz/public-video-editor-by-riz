// Riz's brand in the renderer: the same colours, type and easing as his websites (brand/riz.json).
import {loadFont as loadDisplay} from '@remotion/google-fonts/Montserrat';
import {loadFont as loadSerif} from '@remotion/google-fonts/Fraunces';
import {loadFont as loadMono} from '@remotion/google-fonts/GeistMono';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';

export const DISPLAY = loadDisplay('normal', {weights: ['700', '800', '900'], subsets: ['latin']}).fontFamily;
export const SERIF = loadSerif('italic', {weights: ['400', '600'], subsets: ['latin']}).fontFamily;
// Riz's own caption face (measured from his posted reels: Poppins ~700)
export const POPPINS = loadPoppins('normal', {weights: ['600', '700'], subsets: ['latin']}).fontFamily;
export const MONO = loadMono('normal', {weights: ['500', '700'], subsets: ['latin']}).fontFamily;

export const C = {ink: '#22332C', cream: '#F1EBDE', paper: '#F5F0E8', coral: '#EA6A47', amber: '#D79A36', white: '#FFFFFF'};

// The site's easing curve, cubic-bezier(.2,.7,.2,1), solved numerically for a progress value.
const bez = (p1: number, p2: number) => (t: number) => 3 * (1 - t) * (1 - t) * t * p1 + 3 * (1 - t) * t * t * p2 + t * t * t;
const bx = bez(0.2, 0.2), by = bez(0.7, 1);
export const brandEase = (x: number) => {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  let lo = 0, hi = 1, t = x;
  for (let i = 0; i < 24; i++) { t = (lo + hi) / 2; if (bx(t) < x) lo = t; else hi = t; }
  return by(t);
};
export const ease = (t: number, start: number, dur: number) => brandEase(Math.min(1, Math.max(0, (t - start) / dur)));
export const easeOutIn = (t: number, end: number, dur: number) => {          // exits are faster and accelerate
  const x = Math.min(1, Math.max(0, (t - (end - dur)) / dur));
  return 1 - x * x;
};
export const textShadow = '0 1px 2px rgba(0,0,0,0.45), 0 4px 18px rgba(0,0,0,0.35)';
