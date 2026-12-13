export const uid = () => Math.random().toString(36).slice(2, 10);

export const fmtDate = (t?: number) =>
  t ? new Date(t).toLocaleDateString('en-AU', { day: 'numeric', month: 'short', year: 'numeric' }) : '';

export type Rng = () => number;

/** Small seeded random generator (mulberry32), used for the sample child. */
export function seeded(seed: number): Rng {
  let a = seed;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const pick = <T,>(arr: T[], rnd: Rng = Math.random): T => arr[Math.floor(rnd() * arr.length)];
