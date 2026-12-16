import type { Question, QuestionBank, YearLevel } from '../types';
import { isRight } from './scoring';

/**
 * Free sample test for parents (no account): 12 Numeracy questions in two parts of 6,
 * like a small NAPLAN-style adaptive test. Part 1 is middle difficulty; part 2 is harder
 * or easier depending on part 1. Questions come from the practice pool, so the real
 * tests stay unseen, and are picked at run time so bank changes need no edits here.
 */
export const SAMPLE_PART = 6;
/** Part 1 right answers needed for the harder part 2 */
export const SAMPLE_HARDER_AT = 4;

type Rng = () => number;

function usable(q: Question, year: YearLevel) {
  return q.y === year && q.pool === 'practice' && (q.fmt === 'mc' || q.fmt === 'typed') && !q.p && q.calc !== 'calc';
}

function shuffle<T>(xs: T[], rng: Rng): T[] {
  const a = [...xs];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/** Picks n questions, trying difficulties in the order given, one per skill where possible. */
function pick(bank: QuestionBank, year: YearLevel, prefer: number[][], n: number, used: Set<string>, rng: Rng): string[] {
  const out: string[] = [];
  const skills = new Set(used.size ? bank.questions.filter((q) => used.has(q.id)).map((q) => q.sk) : []);
  for (const pass of [true, false]) {
    for (const ds of prefer) {
      for (const q of shuffle(bank.questions.filter((x) => usable(x, year) && ds.includes(x.d)), rng)) {
        if (out.length >= n) return out;
        if (used.has(q.id) || out.includes(q.id)) continue;
        if (pass && skills.has(q.sk)) continue; // first pass: a new skill each time
        out.push(q.id);
        skills.add(q.sk);
      }
    }
  }
  return out;
}

export function samplePart1(bank: QuestionBank, year: YearLevel, rng: Rng = Math.random): string[] {
  return pick(bank, year, [[3], [2], [4]], SAMPLE_PART, new Set(), rng);
}

export function samplePart2(bank: QuestionBank, year: YearLevel, part1: string[], right: number, rng: Rng = Math.random) {
  const harder = right >= SAMPLE_HARDER_AT;
  const prefer = harder ? [[5, 4], [3]] : [[1, 2], [3]];
  return { harder, ids: pick(bank, year, prefer, SAMPLE_PART, new Set(part1), rng) };
}

export interface SampleResult {
  right: number;
  total: number;
  strong: string[]; // skill names answered right
  work: string[]; // skill names answered wrong
}

export function sampleResult(bank: QuestionBank, ids: string[], answers: Record<string, string | undefined>): SampleResult {
  const byId = new Map(bank.questions.map((q) => [q.id, q]));
  const strong = new Set<string>();
  const work = new Set<string>();
  let right = 0;
  for (const id of ids) {
    const q = byId.get(id);
    if (!q) continue;
    const name = bank.skills[q.sk]?.name ?? q.sk;
    if (isRight(q, answers[id])) {
      right++;
      strong.add(name);
    } else work.add(name);
  }
  for (const w of work) strong.delete(w);
  return { right, total: ids.length, strong: [...strong], work: [...work] };
}
