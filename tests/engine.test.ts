import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { DEFAULT_SETTINGS } from '@/lib/config';
import { advanceStage, finishTest, newTest, nextNodes, order } from '@/lib/engine/adaptive';
import { isRight, levelOf, rasch } from '@/lib/engine/scoring';
import { addSampleChild } from '@/lib/engine/sample';
import { newPractice, nextPracticeQ } from '@/lib/engine/practice';
import { skillMap } from '@/lib/engine/skills';
import type { AppState, QuestionBank, TestAttempt } from '@/lib/types';
import { seeded } from '@/lib/util';

const bank: QuestionBank = JSON.parse(readFileSync('public/data/numeracy.json', 'utf8'));
const fresh = (): AppState => ({
  version: 1,
  children: [],
  current: null,
  attempts: [],
  settings: structuredClone(DEFAULT_SETTINGS),
  seeded: false,
});

describe('question bank', () => {
  it('has 18 test sets per year of the right size', () => {
    for (const [y, n] of [['3', 12], ['5', 14]] as const) {
      const sets = bank.sets[y];
      expect(Object.keys(sets)).toHaveLength(18);
      for (const ids of Object.values(sets)) expect(ids).toHaveLength(n);
    }
  });
  it('multiple-choice questions have exactly one right option', () => {
    for (const q of bank.questions.filter((q) => q.o.length))
      expect(q.o.filter((o) => isRight(q, o[0])), q.id).toHaveLength(1);
  });
  it('test sets only use test-pool questions', () => {
    const byId = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
    for (const y of ['3', '5']) for (const ids of Object.values(bank.sets[y])) for (const id of ids) expect(byId[id].pool).toBe('test');
  });
});

describe('scoring', () => {
  it('typed numbers accept commas and dollars', () => {
    const q = { ...bank.questions[0], fmt: 'typed', o: [], a: '1250' };
    expect(isRight(q, '1,250')).toBe(true);
    expect(isRight(q, '$1250')).toBe(true);
    expect(isRight(q, '125')).toBe(false);
  });
  it('rasch gives 0 for half right on 0-difficulty items, and finite values at the extremes', () => {
    expect(rasch([{ b: 0, x: 1 }, { b: 0, x: 0 }]).th).toBeCloseTo(0, 5);
    const all = rasch(Array.from({ length: 36 }, () => ({ b: 0, x: 1 })));
    const none = rasch(Array.from({ length: 36 }, () => ({ b: 0, x: 0 })));
    expect(all.th).toBeGreaterThan(2);
    expect(none.th).toBeLessThan(-2);
    expect(Number.isFinite(all.se)).toBe(true);
  });
  it('level range when the estimate straddles a cut-point', () => {
    expect(levelOf(0, 0.1, [-1.5, -0.45, 1.25]).text).toBe('Strong');
    expect(levelOf(-0.45, 0.3, [-1.5, -0.45, 1.25]).text).toBe('Developing to Strong');
  });
});

describe('branching', () => {
  const S = DEFAULT_SETTINGS;
  it('every possible score gives the right next node (full tests)', () => {
    for (const [y, n] of [['3', 12], ['5', 14]] as const) {
      const r = S.branching[y];
      for (let c = 0; c <= n; c++) {
        expect(nextNodes(S, y, 'A', c, false)).toEqual(c <= r.A[0] ? ['C', 'B'] : c <= r.A[1] ? ['B'] : ['D']);
        expect(nextNodes(S, y, 'B', c, false)).toEqual(c <= r.B[0] ? ['C'] : c <= r.B[1] ? ['E'] : ['F']);
        expect(nextNodes(S, y, 'D', c, false)).toEqual(c <= r.D[0] ? ['C'] : c <= r.D[1] ? ['E'] : ['F']);
      }
    }
  });
  it('reaches all 7 pathways', () => {
    const paths = new Set<string>();
    const state = fresh();
    const child = { id: 'k', name: 'K', year: 3 as const };
    const byId = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
    for (const plan of [[0, 0], [5, 0], [5, 8], [5, 12], [12, 0], [12, 6], [12, 12]]) {
      const a: TestAttempt = newTest(bank, state.settings, [], child, 'full', seeded(1));
      const answer = (s: number, right: number) =>
        a.stages[s].qids.forEach((id, i) => (a.answers[id] = { v: i < right ? byId[id].a : 'zz' }));
      answer(0, plan[0]);
      advanceStage(bank, state.settings, [], a);
      answer(1, plan[1]);
      advanceStage(bank, state.settings, [], a);
      finishTest(bank, a);
      expect(order(a)).toHaveLength(36);
      paths.add(a.pathway!);
    }
    expect([...paths].sort()).toEqual(['ABC', 'ABE', 'ABF', 'ACB', 'ADC', 'ADE', 'ADF']);
  });
});

describe('practice and skills', () => {
  it('sample child builds and practice never uses test questions', () => {
    const state = fresh();
    addSampleChild(state, bank);
    const child = state.children[0];
    expect(state.attempts.length).toBe(5);
    const m = skillMap(state, bank, child);
    expect(Object.keys(m).length).toBeGreaterThan(5);
    const p = newPractice(state, bank, child);
    const byId = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
    for (let i = 0; i < 10; i++) {
      const id = nextPracticeQ(state, bank, p);
      expect(byId[id].pool).toBe('practice');
      p.items.push({ id });
    }
    expect(new Set(p.items.map((i) => i.id)).size).toBe(10);
  });
  it('no weakness from fewer than 3 answers', () => {
    const state = fresh();
    const child = { id: 'k', name: 'K', year: 5 as const };
    const q = bank.questions.find((q) => q.y === 5 && q.pool === 'practice')!;
    state.attempts.push({
      id: 'p', childId: 'k', domain: 'numeracy', type: 'practice', year: '5', skills: [q.sk], n: 2, lvl: 3, run: 0,
      items: [{ id: q.id, v1: 'zz', first: false }, { id: q.id, v1: 'zz', first: false }], start: 0, end: 1, done: true,
    });
    expect(skillMap(state, bank, child)[q.sk].status).toBe('n');
  });
});
