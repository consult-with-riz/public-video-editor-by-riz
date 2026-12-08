// Shared helpers for motion graphics. Every graphic is a pure function of time t (seconds),
// so frames render deterministically: window.render(t) sets the whole scene for that instant.
const MG = {
  clamp: (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  // progress of t through [a, b], 0..1
  p: (t, a, b) => MG.clamp((t - a) / (b - a)),
  easeOut: (x) => 1 - Math.pow(1 - x, 3),
  easeInOut: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  // overshoot ease for small "landing" moves (back-out, gentle)
  backOut: (x) => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
  lerp: (a, b, x) => a + (b - a) * x,
  // standard entrance: masked rise. returns {o, y} for opacity and translateY(px)
  rise: (t, start, dur = 0.35, dist = 40) => { const x = MG.easeOut(MG.p(t, start, start + dur)); return { o: x, y: (1 - x) * dist }; },
  // exit: quicker than entry
  fall: (t, start, dur = 0.22) => 1 - MG.easeInOut(MG.p(t, start, start + dur)),
  $: (id) => document.getElementById(id),
};
