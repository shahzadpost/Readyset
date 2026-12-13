import { LEVELS } from '../config';
import type { Question } from '../types';

/** Starting difficulty in logits for difficulty levels 1-5 */
export const logit = (d: number) => [-2.5, -1.25, 0, 1.25, 2.5][d - 1] ?? 0;

const norm = (s: unknown) =>
  String(s ?? '')
    .trim()
    .toLowerCase()
    .replace(/[\s,$]/g, '');

export function isRight(q: Question, v: string | undefined | null): boolean {
  if (v == null || v === '') return false;
  if (norm(v) === norm(q.a)) return true;
  const n = parseFloat(String(q.a).replace(/[,$]/g, ''));
  if (q.fmt === 'typed' && !isNaN(n) && /^[\d.,$\s]+$/.test(String(q.a))) {
    const m = String(v)
      .replace(/[,$\s]/g, '')
      .match(/^-?\d+(\.\d+)?/);
    return !!m && parseFloat(m[0]) === n;
  }
  return false;
}

/** The "mistake if chosen" label for a wrong answer, or '' */
export function mistakeOf(q: Question, v: string | undefined | null): string {
  if (v == null || v === '' || isRight(q, v)) return '';
  const o = q.o.find((o) => o[0] === v);
  if (o) return o[1] || '';
  const t = q.tw.find((t) => norm(t[0]) === norm(v));
  return t ? t[1] : '';
}

export interface RaschItem {
  b: number; // difficulty
  x: number; // 1 right, 0 wrong
}

/**
 * Maximum-likelihood ability estimate under the Rasch model, with two
 * half-right "anchor" items so all-right or all-wrong still gives a number.
 */
export function rasch(items: RaschItem[]): { th: number; se: number } {
  if (!items.length) return { th: 0, se: 9 };
  const all = items.concat([
    { b: 0, x: 0.5 },
    { b: 0, x: 0.5 },
  ]);
  let th = 0;
  for (let k = 0; k < 40; k++) {
    let g = 0,
      info = 0;
    for (const it of all) {
      const p = 1 / (1 + Math.exp(-(th - it.b)));
      g += it.x - p;
      info += p * (1 - p);
    }
    th = Math.max(-5, Math.min(5, th + g / info));
  }
  let info = 0;
  for (const it of items) {
    const p = 1 / (1 + Math.exp(-(th - it.b)));
    info += p * (1 - p);
  }
  return { th, se: 1 / Math.sqrt(Math.max(info, 0.01)) };
}

/** Friendly 0-1000 progress scale */
export const progressScore = (th: number) => Math.round(500 + 100 * th);

export function levelOf(th: number, se: number, cuts: number[]) {
  const at = (x: number) => cuts.filter((c) => x >= c).length;
  const lo = at(th - se),
    hi = at(th + se),
    mid = at(th);
  return { mid, lo, hi, text: lo === hi ? LEVELS[mid] : `${LEVELS[lo]} to ${LEVELS[hi]}` };
}

/** Map ability to a question difficulty level 1-5 */
export const levelFromTheta = (th: number) => Math.max(1, Math.min(5, Math.round(th / 1.25) + 3));
