import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { DEFAULT_SETTINGS, DOMAINS, testMinutes } from '@/lib/config';
import { advanceStage, chooseSet, finishTest, newTest, order } from '@/lib/engine/adaptive';
import { answerText, isRight, mistakeOf } from '@/lib/engine/scoring';
import { newPractice, nextPracticeQ } from '@/lib/engine/practice';
import type { AppState, Child, QuestionBank } from '@/lib/types';
import { seeded } from '@/lib/util';

const load = (f: string): QuestionBank => JSON.parse(readFileSync(`public/data/${f}.json`, 'utf8'));
const conv = load('conventions');
const read = load('reading');
const num = load('numeracy');
const SIZE: Record<string, number> = { '3': 12, '5': 14, '7': 16, '9': 16 };
const fresh = (): AppState => ({
  version: 1,
  children: [],
  current: null,
  attempts: [],
  settings: structuredClone(DEFAULT_SETTINGS),
  seeded: false,
});

describe.each([
  ['conventions', conv],
  ['reading', read],
])('%s bank', (name, bank) => {
  const byId = Object.fromEntries(bank.questions.map((q) => [q.id, q]));
  it('is listed as ready in DOMAINS', () => {
    expect(DOMAINS.find((d) => d.id === name)?.ready).toBe(true);
    expect(bank.domain).toBe(name);
  });
  it('every year present has sets A1..F2 (or more versions) of the right size, from the test pool', () => {
    for (const [y, sets] of Object.entries(bank.sets)) {
      for (const n of 'ABCDEF') for (const v of [1, 2]) expect(sets[`${n}${v}`], `Y${y} ${n}${v}`).toHaveLength(SIZE[y]);
      for (const [sid, ids] of Object.entries(sets)) expect(ids, `Y${y} ${sid}`).toHaveLength(SIZE[y]);
      if (name === 'conventions') expect(Object.keys(sets), `Y${y}`).toHaveLength(36);
      for (const ids of Object.values(sets)) for (const id of ids) expect(byId[id]?.pool, id).toBe('test');
    }
  });
  it('every question has a known skill, a right answer and an explanation', () => {
    for (const q of bank.questions) {
      expect(bank.skills[q.sk], q.id).toBeTruthy();
      expect(isRight(q, q.a), q.id).toBe(true);
      expect(q.ex.length, q.id).toBeGreaterThan(5);
      if (q.fmt === 'mc' || q.fmt === 'pick') expect(q.o.filter((o) => isRight(q, o[0])), q.id).toHaveLength(1);
    }
  });
  it('has a practice pool for every year', () => {
    for (const y of Object.keys(bank.sets))
      expect(bank.questions.filter((q) => q.pool === 'practice' && String(q.y) === y).length).toBeGreaterThan(15);
  });
  it('question ids do not clash with other banks', () => {
    const others = new Set([...num.questions, ...(name === 'reading' ? conv : read).questions].map((q) => q.id));
    for (const q of bank.questions) expect(others.has(q.id), q.id).toBe(false);
  });
});

describe('reading', () => {
  it('every question points to a passage, and each test set has two passages', () => {
    for (const q of read.questions) expect(read.passages?.[q.p!], q.id).toBeTruthy();
    const byId = Object.fromEntries(read.questions.map((q) => [q.id, q]));
    for (const sets of Object.values(read.sets))
      for (const ids of Object.values(sets)) expect(new Set(ids.map((id) => byId[id].p)).size).toBe(2);
  });
  it('questions about one passage sit together in a set', () => {
    const byId = Object.fromEntries(read.questions.map((q) => [q.id, q]));
    for (const sets of Object.values(read.sets))
      for (const ids of Object.values(sets)) {
        const ps = ids.map((id) => byId[id].p);
        const changes = ps.filter((p, i) => i && p !== ps[i - 1]).length;
        expect(changes).toBe(1);
      }
  });
});

describe('spelling answers', () => {
  const q = conv.questions.find((x) => x.fmt === 'text')!;
  it('ignore case, spaces and a full stop, but not a wrong letter', () => {
    expect(isRight(q, q.a.toUpperCase())).toBe(true);
    expect(isRight(q, `  ${q.a}. `)).toBe(true);
    expect(isRight(q, q.a + 'x')).toBe(false);
  });
  it('a known misspelling gives its mistake label', () => {
    expect(mistakeOf(q, q.tw[0][0])).toBe(q.tw[0][1]);
  });
  it('dictation questions have audio and never show the word', () => {
    for (const x of conv.questions.filter((x) => x.say)) expect(x.ln?.toLowerCase().includes(x.a.toLowerCase()), x.id).toBe(false);
  });
});

describe('tap-the-place (pick) questions', () => {
  const picks = conv.questions.filter((x) => x.fmt === 'pick');
  it('exist in every year, with four bubbles on real words or gaps', () => {
    for (const y of [3, 5, 7, 9]) expect(picks.filter((q) => q.y === y).length, `Y${y}`).toBeGreaterThan(5);
    for (const q of picks) {
      const n = q.ln!.split(/\s+/).length;
      expect(q.o, q.id).toHaveLength(4);
      for (const [k] of q.o) expect(Number(k.slice(1)), q.id).toBeLessThan(n);
    }
  });
  it('answers read as words in results', () => {
    const w = picks.find((q) => q.a.startsWith('w'))!;
    const g = picks.find((q) => q.a.startsWith('g'))!;
    expect(answerText(w, w.a)).toMatch(/^"\S+"$/);
    expect(answerText(g, g.a)).toMatch(/^(between|after) "/);
    expect(isRight(g, g.o.find((o) => o[0] !== g.a)![0])).toBe(false);
  });
});

describe('tests in different areas', () => {
  const child: Child = { id: 'c', name: 'Kim', year: 5 };
  it('use their own timing and never share a section pick', () => {
    const s = fresh();
    const t = newTest(read, s.settings, s.attempts, child, 'full', seeded(1));
    expect(t.domain).toBe('reading');
    expect(t.remaining).toBe(testMinutes(s.settings, 'reading', 'full', 5) * 60);
    expect(t.remaining).toBe(65 * 60);
    s.attempts.push(t);
    // a numeracy test's choice of set is not affected by a reading test that used A1/A2
    s.attempts.push({ ...t, stages: [{ node: 'A', set: 'A2', qids: [] }] });
    const picks = new Set(Array.from({ length: 20 }, (_, i) => chooseSet(num, s.attempts, 'c', '5', 'A', seeded(i))));
    expect(picks.size).toBeGreaterThan(1);
  });
  it('a full reading test runs through three sections and scores', () => {
    const s = fresh();
    const rnd = seeded(7);
    const t = newTest(read, s.settings, s.attempts, child, 'full', rnd);
    for (let k = 0; k < 3; k++) {
      for (const id of t.stages[k].qids) t.answers[id] = { v: read.questions.find((q) => q.id === id)!.a };
      if (k < 2) advanceStage(read, s.settings, s.attempts, t, rnd);
    }
    finishTest(read, t);
    expect(order(t)).toHaveLength(42);
    expect(t.score).toBe(42);
    expect(t.pathway).toBe('ADF');
  });
  it('practice draws only practice questions from its own area', () => {
    const s = fresh();
    s.children.push(child);
    const p = newPractice(s, conv, child);
    for (let i = 0; i < 10; i++) {
      const id = nextPracticeQ(s, conv, p, seeded(i));
      const q = conv.questions.find((x) => x.id === id)!;
      expect(q.pool).toBe('practice');
      p.items.push({ id });
    }
  });
  it('reading practice stays on one passage while it has questions on the skills being practised', () => {
    const s = fresh();
    const y3 = { ...child, id: 'r3', year: 3 } as Child;
    s.children.push(y3);
    const p = newPractice(s, read, y3);
    let switches = 0;
    let last: string | undefined;
    for (let i = 0; i < 10; i++) {
      const id = nextPracticeQ(s, read, p, seeded(i));
      const q = read.questions.find((x) => x.id === id)!;
      expect(q.pool).toBe('practice');
      if (last && q.p !== last) switches++;
      last = q.p;
      p.items.push({ id });
    }
    // 10 questions from passages of 6-8 questions: only a few changes of text, not one per question
    expect(switches).toBeLessThanOrEqual(3);
  });
});
