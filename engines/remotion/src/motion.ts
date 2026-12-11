// Parity module with lib/motion (__init__.py & motion.js) for Remotion engine (WP-R).
// 100% deterministic — zero Math.random(), zero Date.now().

export const clamp = (x: number, a = 0, b = 1): number => Math.max(a, Math.min(b, x));

export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;

export const ramp = (f: number, a: number, b: number): number => clamp((f - a) / (b - a));

export const smooth = (t: number): number => {
  const x = clamp(t);
  return x * x * x * (x * (x * 6 - 15) + 10);
};

export const easeOut = (t: number): number => 1 - Math.pow(1 - clamp(t), 3);

export const easeIn = (t: number): number => Math.pow(clamp(t), 3);

export const back = (t: number, s = 1.7): number => {
  const x = clamp(t) - 1;
  return x * x * ((s + 1) * x + s) + 1;
};

export const anticip = (t: number, s = 0.12): number => {
  const x = clamp(t);
  return x < 0.25 ? -s * Math.sin((x / 0.25) * Math.PI) : back((x - 0.25) / 0.75);
};

export const spring = (t: number, freq = 3.0, damp = 5.0): number => {
  const x = Math.max(0, t);
  return 1 - Math.exp(-damp * x) * Math.cos(freq * 2 * Math.PI * x);
};

export const linear = (t: number): number => clamp(t);

export const bounceOut = (t: number): number => {
  let x = clamp(t);
  const n = 7.5625;
  const d = 2.75;
  if (x < 1 / d) return n * x * x;
  if (x < 2 / d) {
    x -= 1.5 / d;
    return n * x * x + 0.75;
  }
  if (x < 2.5 / d) {
    x -= 2.25 / d;
    return n * x * x + 0.9375;
  }
  x -= 2.625 / d;
  return n * x * x + 0.984375;
};

export const elastic = (t: number): number => {
  const x = clamp(t);
  if (x <= 0 || x >= 1) return x;
  return Math.pow(2, -10 * x) * Math.sin(((x * 10 - 0.75) * 2 * Math.PI) / 3) + 1;
};

export const expoOut = (t: number): number => {
  const x = clamp(t);
  return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
};

export const circOut = (t: number): number => {
  const x = clamp(t) - 1;
  return Math.sqrt(Math.max(0, 1 - x * x));
};

export const sine = (t: number): number => -(Math.cos(Math.PI * clamp(t)) - 1) / 2;

export const backIn = (t: number, s = 1.70158): number => {
  const x = clamp(t);
  return (s + 1) * x * x * x - s * x * x;
};

export const steps = (t: number, n = 5): number => Math.floor(clamp(t) * n) / Math.max(1, n);

export const EASE: Record<string, (t: number) => number> = {
  smooth,
  easeOut,
  ease_out: easeOut,
  easeIn,
  ease_in: easeIn,
  back,
  anticip,
  spring,
  linear,
  bounceOut,
  bounce_out: bounceOut,
  elastic,
  expoOut,
  expo_out: expoOut,
  circOut,
  circ_out: circOut,
  sine,
  backIn,
  back_in: backIn,
  steps,
};

export const easeByName = (name?: string): ((t: number) => number) =>
  (name && EASE[name]) || easeOut;
