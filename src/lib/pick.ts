import type { Question } from './types';

// Option keys for "pick" questions: "w3" = word 3 of q.ln, "g3" = the gap after word 3.
export const pickWords = (q: Question) => (q.ln || '').split(/\s+/).filter(Boolean);

/** An option key in words, e.g. "fase" or 'between "brown" and "black"' */
export function pickLabel(q: Question, key: string | undefined | null): string {
  if (!key) return '';
  const w = pickWords(q);
  const i = Number(key.slice(1));
  if (key[0] === 'w') return `"${w[i] ?? ''}"`.replace(/[.,!?]"$/, '"');
  const strip = (s: string) => (s || '').replace(/[^\w'’-]+$/, '');
  return i + 1 < w.length ? `between "${strip(w[i])}" and "${w[i + 1]}"` : `after "${strip(w[i])}"`;
}

