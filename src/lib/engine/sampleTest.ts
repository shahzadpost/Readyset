import type { Question, QuestionBank, YearLevel } from '../types';
import { answerText, isRight, mistakeOf } from './scoring';

/**
 * Free sample test for parents (no account), one short section per NAPLAN area:
 *  - Numeracy: 6 questions in two parts of 3. Part 2 is harder or easier depending on part 1,
 *    like NAPLAN's adaptive (branching) test.
 *  - Language conventions: 4 questions (2 spelling read aloud, 2 grammar and punctuation).
 *  - Reading: one text with 4 questions.
 *  - Writing: a short opening paragraph with automatic checks (see lib/writing).
 * Questions come from the practice pools, so the real tests stay unseen, and are picked at
 * run time so bank changes need no edits here.
 */
export type SampleArea = 'numeracy' | 'conventions' | 'reading';
export const NUM_PART = 3;
/** Numeracy part 1 right answers needed for the harder part 2 */
export const NUM_HARDER_AT = 2;
export const CONV_N = 4;
export const READ_N = 4;
/** Minutes allowed per section */
export const SAMPLE_MINUTES: Record<SampleArea | 'writing', number> = { numeracy: 8, conventions: 5, reading: 10, writing: 6 };

type Rng = () => number;

const isYear = (q: Question, year: YearLevel) => Number(q.y) === Number(year) && q.pool === 'practice';

function usable(q: Question, year: YearLevel, area: SampleArea) {
  if (!isYear(q, year)) return false;
  if (area === 'numeracy') return (q.fmt === 'mc' || q.fmt === 'typed') && !q.p && q.calc !== 'calc';
  if (area === 'conventions') return q.fmt === 'mc' || q.fmt === 'text' || q.fmt === 'pick';
  return q.fmt === 'mc' && !!q.p;
}

function shuffle<T>(xs: T[], rng: Rng): T[] {
  const a = [...xs];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/** Picks n questions matching ok(), trying difficulties in the order given, one per skill where possible. */
function pick(
  qs: Question[],
  prefer: number[][],
  n: number,
  used: Set<string>,
  rng: Rng,
): string[] {
  const out: string[] = [];
  const skills = new Set(qs.filter((q) => used.has(q.id)).map((q) => q.sk));
  for (const pass of [true, false]) {
    for (const ds of prefer) {
      for (const q of shuffle(qs.filter((x) => ds.includes(Number(x.d))), rng)) {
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

const ALL_D = [[1, 2, 3, 4, 5]];

export function numeracyPart1(bank: QuestionBank, year: YearLevel, rng: Rng = Math.random): string[] {
  const qs = bank.questions.filter((q) => usable(q, year, 'numeracy'));
  return pick(qs, [[3], [2], [4]], NUM_PART, new Set(), rng);
}

export function numeracyPart2(bank: QuestionBank, year: YearLevel, part1: string[], right: number, rng: Rng = Math.random) {
  const harder = right >= NUM_HARDER_AT;
  const qs = bank.questions.filter((q) => usable(q, year, 'numeracy'));
  const prefer = harder ? [[5, 4], [3]] : [[1, 2], [3]];
  return { harder, ids: pick(qs, prefer, NUM_PART, new Set(part1), rng) };
}

/** 2 spelling questions (one heard and typed, one find-and-fix), then grammar and punctuation. */
export function conventionsPick(bank: QuestionBank, year: YearLevel, rng: Rng = Math.random): string[] {
  const qs = bank.questions.filter((q) => usable(q, year, 'conventions'));
  const heard = pick(qs.filter((q) => q.fmt === 'text' && q.say), ALL_D, 1, new Set(), rng);
  const spell = [...heard, ...pick(qs.filter((q) => q.fmt === 'text' && !q.say), ALL_D, 2 - heard.length, new Set(heard), rng)];
  const tap = pick(qs.filter((q) => q.fmt === 'pick'), ALL_D, 1, new Set(), rng);
  const rest = pick(qs.filter((q) => q.fmt === 'mc'), [[2, 3], [1, 4, 5]], CONV_N - spell.length - tap.length, new Set(tap), rng);
  return [...spell, ...rest, ...tap];
}

/** One reading text and its first questions, in order. */
export function readingPick(bank: QuestionBank, year: YearLevel, rng: Rng = Math.random): string[] {
  const byText = new Map<string, string[]>();
  for (const q of bank.questions) if (usable(q, year, 'reading')) byText.set(q.p!, [...(byText.get(q.p!) ?? []), q.id]);
  const texts = [...byText.values()].filter((ids) => ids.length >= READ_N);
  if (!texts.length) return [];
  return texts[Math.floor(rng() * texts.length)].slice(0, READ_N);
}

export interface WrongAnswer {
  id: string;
  question: string;
  given: string;
  correct: string;
  mistake: string;
  explain: string;
  hint: string;
}

export interface SkillResult {
  id: string;
  name: string;
  wrong: WrongAnswer[];
}

export interface SampleResult {
  right: number;
  total: number;
  strong: string[]; // names of skills answered right every time
  work: SkillResult[]; // skills with a wrong answer, and what went wrong
}

export function sampleResult(bank: QuestionBank, ids: string[], answers: Record<string, string | undefined>): SampleResult {
  const byId = new Map(bank.questions.map((q) => [q.id, q]));
  const strong = new Map<string, string>();
  const work = new Map<string, SkillResult>();
  let right = 0;
  for (const id of ids) {
    const q = byId.get(id);
    if (!q) continue;
    const name = bank.skills[q.sk]?.name ?? q.sk;
    const v = answers[id];
    if (isRight(q, v)) {
      right++;
      strong.set(q.sk, name);
      continue;
    }
    const s = work.get(q.sk) ?? { id: q.sk, name, wrong: [] };
    s.wrong.push({
      id,
      question: q.say && q.fmt === 'text' ? `Spell the word you heard: “${q.say}”` : q.ln ? `${q.t} ${q.ln.replace(/\*\*/g, '')}` : q.t,
      given: answerText(q, v),
      correct: answerText(q, q.a),
      mistake: mistakeOf(q, v),
      explain: q.ex,
      hint: q.h,
    });
    work.set(q.sk, s);
  }
  for (const k of work.keys()) strong.delete(k);
  return { right, total: ids.length, strong: [...strong.values()], work: [...work.values()] };
}
