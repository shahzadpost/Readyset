import { LEVELS } from '../config';
import type { Question } from '../types';
import { pickLabel } from '../pick';

/** Starting difficulty in logits for difficulty levels 1-5 */
export const logit = (d: number) => [-2.5, -1.25, 0, 1.25, 2.5][d - 1] ?? 0;

const norm = (s: unknown) =>
  String(s ?? '')
    .trim()
    .toLowerCase()
    .replace(/[\s,$]/g, '');

/** Typed words: case, extra spaces and a full stop or quote marks at either end don't matter */
const word = (s: unknown) =>
  String(s ?? '')
    .trim()
    .toLowerCase()
    .replace(/[\u2018\u2019]/g, "'")
    .replace(/^["'\u201c\u201d]+|["'\u201c\u201d.!?,]+$/g, '')
    .replace(/\s+/g, ' ');

/** A number with an optional unit, e.g. "1,250", "$8.75", "-3", "22 cm", "35%", "48°" */
const TYPED_NUMBER = /^\s*(-?\$?-?[\d,]+(\.\d+)?)\s*(cm|mm|m|km|g|kg|t|L|mL|cm²|m²|cm³|m³|km²|°|%)?\s*$/;

/** Formats whose answer is several parts joined with "|" */
export const MULTI_PART = ['multi', 'grid', 'order', 'match'];
export const parts = (v: string | undefined | null) => (v ? String(v).split('|') : []);

/** True when the child has given any answer (a part-filled table or order counts) */
export const hasAnswer = (v: string | undefined | null) => !!v && v.replace(/\|/g, '').trim() !== '';

export function isRight(q: Question, v: string | undefined | null): boolean {
  if (v == null || v === '') return false;
  if (MULTI_PART.includes(q.fmt)) {
    const got = parts(v).map(norm),
      want = parts(q.a).map(norm);
    if (q.fmt === 'multi') {
      got.sort();
      want.sort();
    }
    return got.length === want.length && got.every((x, i) => x === want[i]);
  }
  // A picked option must match exactly: punctuation and capital-letter questions differ only in commas or case.
  if ((q.fmt === 'mc' || q.fmt === 'pick') && q.o.length) return String(v) === String(q.a);
  if (q.fmt === 'text') return word(v) === word(q.a);
  if (norm(v) === norm(q.a)) return true;
  // Typed numbers: the child may leave out (or add) "$", commas and the unit, e.g. "22" for "22 cm".
  const unit = String(q.a).match(TYPED_NUMBER);
  if (q.fmt === 'typed' && unit) {
    const n = parseFloat(unit[1].replace(/[,$]/g, ''));
    const m = String(v)
      .replace(/[,$\s]/g, '')
      .match(/^(-?\d+(\.\d+)?)(.*)$/);
    if (!m || parseFloat(m[1]) !== n) return false;
    const extra = m[3].toLowerCase();
    return extra === '' || extra === (unit[3] || '').replace(/\s/g, '').toLowerCase();
  }
  return false;
}

/** An answer in words, for results pages (e.g. a table answer as "14: Even; 9: Odd") */
export function answerText(q: Question, v: string | undefined | null): string {
  if (!hasAnswer(v)) return '';
  const p = parts(v);
  if (q.fmt === 'multi') return p.join(' and ');
  if (q.fmt === 'grid') return (q.rows || []).map((r, i) => `${r}: ${q.cols?.[+p[i]] ?? '—'}`).join('; ');
  if (q.fmt === 'match') return (q.rows || []).map((r, i) => `${r}: ${p[i] || '—'}`).join('; ');
  if (q.fmt === 'order') return p.map((x) => x || '—').join(', ');
  if (q.fmt === 'pick') return pickLabel(q, v);
  return String(v);
}

/** The "mistake if chosen" label for a wrong answer, or '' */
export function mistakeOf(q: Question, v: string | undefined | null): string {
  if (v == null || v === '' || isRight(q, v)) return '';
  const o = q.o.find((o) => o[0] === v);
  if (o) return o[1] || '';
  const t = q.tw.find((t) => (q.fmt === 'text' ? word(t[0]) === word(v) : norm(t[0]) === norm(v)));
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
