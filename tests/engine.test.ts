import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { DEFAULT_SETTINGS, withDefaults } from '@/lib/config';
import { evaluate, show } from '@/lib/calc';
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
  it('has 36 test sets per year (A1..F6) of the right size', () => {
    for (const [y, n] of [['3', 12], ['5', 14], ['7', 16], ['9', 16]] as const) {
      const sets = bank.sets[y];
      expect(Object.keys(sets)).toHaveLength(36);
      for (const ids of Object.values(sets)) expect(ids).toHaveLength(n);
    }
  });
  it('multiple-choice questions have exactly one right option', () => {
    for (const q of bank.questions.filter((q) => q.fmt === 'mc'))
      expect(q.o.filter((o) => isRight(q, o[0])), q.id).toHaveLength(1);
  });
  it('test sets only use test-pool questions', () => {
    const byId = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
    for (const y of ['3', '5', '7', '9']) for (const ids of Object.values(bank.sets[y])) for (const id of ids) expect(byId[id].pool).toBe('test');
  });
});

describe('Years 7 and 9', () => {
  const byId = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
  it('the first 8 questions of every A set, and no others, are non-calculator', () => {
    for (const y of ['7', '9'])
      for (const [set, ids] of Object.entries(bank.sets[y]))
        ids.forEach((id, i) => expect(!!byId[id].nc, `${set} ${i}`).toBe(set.startsWith('A') && i < 8));
  });
  it('non-calculator questions are not written for a calculator', () => {
    for (const q of bank.questions.filter((q) => q.nc)) expect(q.calc, q.id).not.toBe('calc');
  });
  it('a full test has 48 questions and a quick check-up starts with 4 non-calculator ones', () => {
    for (const year of [7, 9] as const) {
      const child = { id: 'k', name: 'K', year };
      const full = newTest(bank, DEFAULT_SETTINGS, [], child, 'full', seeded(3));
      expect(full.total).toBe(48);
      expect(full.remaining).toBe(65 * 60);
      const check = newTest(bank, DEFAULT_SETTINGS, [], child, 'check', seeded(3));
      expect(check.stages[0].qids.map((id) => !!byId[id].nc)).toEqual([true, true, true, true, false, false, false, false]);
    }
  });
  it('saved settings from before Years 7 and 9 still get their branching rules', () => {
    const old = { branching: { '3': DEFAULT_SETTINGS.branching['3'] }, minutes: { full: { '3': 40 }, check: {} } };
    const s = withDefaults(old as never);
    expect(s.branching['9']).toEqual(DEFAULT_SETTINGS.branching['9']);
    expect(s.minutes.full['3']).toBe(40);
    expect(s.minutes.full['7']).toBe(65);
  });
});

describe('calculator', () => {
  it.each([
    ['2+3×4', '14'],
    ['(2+3)×4', '20'],
    ['10÷4', '2.5'],
    ['0.1+0.2', '0.3'],
    ['-3×-2', '6'],
    ['√49+3²', '16'],
    ['2π', '6.283185307'],
    ['15%×80', '12'],
    ['1.8e8', 'Error'],
    ['5÷0', 'Error'],
    ['3+', 'Error'],
  ])('%s = %s', (e, want) => {
    const r = evaluate(e);
    expect(r.ok ? show(r.value) : 'Error').toBe(want);
  });
});

describe('scoring', () => {
  it('typed answers with a unit accept the number on its own', () => {
    const q = { ...bank.questions[0], fmt: 'typed', o: [], a: '9 cm' };
    expect(isRight(q, '9')).toBe(true);
    expect(isRight(q, '9cm')).toBe(true);
    expect(isRight(q, '9 m')).toBe(false);
    expect(isRight(q, '90')).toBe(false);
    const neg = { ...q, a: '-$3.20' };
    expect(isRight(neg, '-3.2')).toBe(true);
  });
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
    for (const [y, n] of [['3', 12], ['5', 14], ['7', 16], ['9', 16]] as const) {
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

import { answerText, hasAnswer, isRight as isRightFmt } from '../src/lib/engine/scoring';
import { DEMO_QUESTIONS } from '../src/lib/demo';
import { splitStem } from '../src/components/player/PlayerView';

describe('new answer types', () => {
  const by = Object.fromEntries(DEMO_QUESTIONS.map((x) => [x.id, x]));
  it('pick two ignores the order picked', () => {
    expect(isRightFmt(by['DEMO-3'], '2 × 6|3 × 4')).toBe(true);
    expect(isRightFmt(by['DEMO-3'], '3 × 4')).toBe(false);
  });
  it('table grid needs every row right', () => {
    expect(isRightFmt(by['DEMO-4'], '1|0|1')).toBe(true);
    expect(isRightFmt(by['DEMO-4'], '1|0|')).toBe(false);
    expect(answerText(by['DEMO-4'], '1|0|1')).toBe('14: Even; 9: Odd; 30: Even');
  });
  it('order and match compare position by position', () => {
    expect(isRightFmt(by['DEMO-5'], '35|53|305|350')).toBe(true);
    expect(isRightFmt(by['DEMO-5'], '53|35|305|350')).toBe(false);
    expect(isRightFmt(by['DEMO-6'], 'kilograms|centimetres|litres')).toBe(true);
  });
  it('a part-filled answer counts as answered', () => {
    expect(hasAnswer('||')).toBe(false);
    expect(hasAnswer('|0|')).toBe(true);
  });
  it('every demo answer is right against itself', () => {
    for (const q of DEMO_QUESTIONS) expect(isRightFmt(q, q.a)).toBe(true);
  });
  it('splits the lead-in from the question', () => {
    expect(splitStem('Mia has 3 bags. How many?')).toEqual([['Mia has 3 bags.'], 'How many?']);
    expect(splitStem('It costs $3.60 now.')).toEqual([[], 'It costs $3.60 now.']);
  });
});
