// Multistage adaptive test, modelled on NAPLAN Online: 3 stages, nodes A-F,
// each node has several versions (A1, A2, ... A6). Branching rules live in Settings.
import type { Attempt, Child, QuestionBank, Settings, TestAttempt } from '../types';
import { testMinutes } from '../config';
import { pick, uid, type Rng } from '../util';
import { isRight, logit, rasch } from './scoring';

type BandRule = [number, number];

export function nextNodes(
  settings: Settings,
  year: string,
  node: string,
  correct: number,
  half: boolean,
): string[] {
  const r = settings.branching[year];
  const k = (v: number) => (half ? Math.round(v / 2) : v);
  const band = (t: BandRule) => (correct <= k(t[0]) ? 0 : correct <= k(t[1]) ? 1 : 2);
  if (node === 'A') return [['C', 'B'], ['B'], ['D']][band(r.A)];
  if (node === 'B') return [['C'], ['E'], ['F']][band(r.B)];
  if (node === 'D') return [['C'], ['E'], ['F']][band(r.D)];
  return [];
}

export function chooseSet(
  bank: QuestionBank,
  attempts: Attempt[],
  childId: string,
  year: string,
  node: string,
  rnd: Rng = Math.random,
): string {
  const seen = new Set(
    attempts
      .filter((a) => a.childId === childId && a.domain === bank.domain && 'stages' in a)
      .flatMap((a) => (a as TestAttempt).stages.map((s) => s.set)),
  );
  const all = Object.keys(bank.sets[year] ?? {}).filter((s) => s[0] === node && /^\d+$/.test(s.slice(1)));
  const fresh = all.filter((s) => !seen.has(s));
  return pick(fresh.length ? fresh : all, rnd);
}

export function stageQs(bank: QuestionBank, year: string, set: string, half: boolean): string[] {
  const q = bank.sets[year][set];
  return half ? q.filter((_, i) => i % 2 === 0) : q.slice();
}

export function newTest(
  bank: QuestionBank,
  settings: Settings,
  attempts: Attempt[],
  child: Child,
  type: 'full' | 'check',
  rnd: Rng = Math.random,
): TestAttempt {
  const half = type === 'check';
  const y = String(child.year);
  const set = chooseSet(bank, attempts, child.id, y, 'A', rnd);
  const qids = stageQs(bank, y, set, half);
  return {
    id: uid(),
    childId: child.id,
    domain: bank.domain,
    type,
    year: y,
    half,
    start: Date.now(),
    stages: [{ node: 'A', set, qids }],
    queue: [],
    answers: {},
    i: 0,
    max: 0,
    done: false,
    remaining: testMinutes(settings, bank.domain, half ? 'check' : 'full', y) * 60,
    perStage: qids.length,
    total: qids.length * 3,
  };
}

export const order = (a: TestAttempt) => a.stages.flatMap((s) => s.qids);

export function stageOf(a: TestAttempt, i: number): number {
  let n = 0;
  for (let s = 0; s < a.stages.length; s++) {
    n += a.stages[s].qids.length;
    if (i < n) return s;
  }
  return a.stages.length - 1;
}

export function stageCorrect(bank: QuestionBank, a: TestAttempt, s: number): number {
  const byId = indexBank(bank);
  return a.stages[s].qids.filter((id) => isRight(byId[id], a.answers[id]?.v)).length;
}

/** Score the current stage and add the next one. Later answer changes never change the pathway. */
export function advanceStage(
  bank: QuestionBank,
  settings: Settings,
  attempts: Attempt[],
  a: TestAttempt,
  rnd: Rng = Math.random,
) {
  const s = a.stages.length - 1;
  const cur = a.stages[s];
  const right = stageCorrect(bank, a, s);
  const next = a.queue.length ? a.queue : nextNodes(settings, a.year, cur.node, right, a.half);
  const node = next[0];
  a.queue = next.slice(1);
  const set = chooseSet(bank, attempts, a.childId, a.year, node, rnd);
  a.stages.push({ node, set, qids: stageQs(bank, a.year, set, a.half), branchScore: right });
}

export function finishTest(bank: QuestionBank, a: TestAttempt) {
  const byId = indexBank(bank);
  const ids = order(a);
  let right = 0;
  const items = ids.map((id) => {
    const q = byId[id];
    const x = isRight(q, a.answers[id]?.v) ? 1 : 0;
    right += x;
    return { b: logit(q.d), x };
  });
  const r = rasch(items);
  Object.assign(a, {
    done: true,
    end: Date.now(),
    score: right,
    total: ids.length,
    th: r.th,
    se: r.se,
    pathway: a.stages.map((s) => s.node).join(''),
    answered: ids.filter((id) => a.answers[id]?.v).length,
  });
}

const cache = new WeakMap<QuestionBank, Record<string, QuestionBank['questions'][number]>>();
export function indexBank(bank: QuestionBank) {
  let m = cache.get(bank);
  if (!m) {
    m = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
    cache.set(bank, m);
  }
  return m;
}
