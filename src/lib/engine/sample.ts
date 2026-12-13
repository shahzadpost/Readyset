// Adds a sample child "Sam" with made-up results so a first-time visitor can look around.
import type { AppState, Child, QuestionBank } from '../types';
import { pick, seeded, type Rng } from '../util';
import { advanceStage, finishTest, indexBank, newTest } from './adaptive';
import { logit } from './scoring';
import { newPractice, nextPracticeQ } from './practice';

function simulateTest(state: AppState, bank: QuestionBank, child: Child, type: 'full' | 'check', theta: number, daysAgo: number, rnd: Rng) {
  const byId = indexBank(bank);
  const a = newTest(bank, state.settings, state.attempts, child, type, rnd);
  const answerStage = (s: number) => {
    for (const id of a.stages[s].qids) {
      const q = byId[id];
      const p = 1 / (1 + Math.exp(-(theta - logit(q.d))));
      let v: string;
      if (rnd() < p) v = q.a;
      else if (q.o.length) v = pick(q.o.filter((o) => o[0] !== q.a), rnd)[0];
      else v = (q.tw[0] || [String(parseInt(q.a) + 1)])[0];
      a.answers[id] = { v, seen: 1 };
    }
  };
  answerStage(0);
  advanceStage(bank, state.settings, state.attempts, a, rnd);
  answerStage(1);
  advanceStage(bank, state.settings, state.attempts, a, rnd);
  answerStage(2);
  finishTest(bank, a);
  a.end = a.start = Date.now() - daysAgo * 864e5;
  state.attempts.push(a);
}

function simulatePractice(state: AppState, bank: QuestionBank, child: Child, theta: number, daysAgo: number, rnd: Rng) {
  const byId = indexBank(bank);
  const p = newPractice(state, bank, child);
  while (p.items.length < p.n) {
    const id = nextPracticeQ(state, bank, p, rnd);
    const q = byId[id];
    const ok = rnd() < 1 / (1 + Math.exp(-(theta - logit(q.d))));
    p.items.push({ id, v1: ok ? q.a : (q.o.find((o) => o[0] !== q.a) || ['0'])[0], first: ok });
  }
  p.done = true;
  p.end = p.start = Date.now() - daysAgo * 864e5;
  state.attempts.push(p);
}

export function addSampleChild(state: AppState, bank: QuestionBank) {
  const rnd = seeded(2027);
  const c: Child = { id: 'sample', name: 'Sam', year: 3, sample: true };
  state.children.push(c);
  state.current = c.id;
  simulateTest(state, bank, c, 'check', -0.6, 20, rnd);
  simulatePractice(state, bank, c, -0.4, 14, rnd);
  simulateTest(state, bank, c, 'full', -0.2, 9, rnd);
  simulatePractice(state, bank, c, 0, 4, rnd);
  simulateTest(state, bank, c, 'full', 0.35, 1, rnd);
  state.seeded = true;
}
