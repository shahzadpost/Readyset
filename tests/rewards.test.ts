import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { DEFAULT_SETTINGS } from '@/lib/config';
import { addSampleChild } from '@/lib/engine/sample';
import { attemptStars, gainsFrom, rankOf, rewardsOf, STARS, streakOf } from '@/lib/engine/rewards';
import type { AppState, DomainId, PracticeAttempt, QuestionBank } from '@/lib/types';

const banks: Partial<Record<DomainId, QuestionBank>> = Object.fromEntries(
  (['numeracy', 'conventions', 'reading'] as const).map((d) => [d, JSON.parse(readFileSync(`public/data/${d}.json`, 'utf8'))]),
);
const bankOf = (d: DomainId) => banks[d];
const sample = (): AppState => {
  const s: AppState = { version: 1, children: [], current: null, attempts: [], settings: structuredClone(DEFAULT_SETTINGS), seeded: false };
  addSampleChild(s, banks.numeracy!);
  return s;
};

describe('rewards', () => {
  it('scores practice: 2 first time, 1 after hint, 5 for finishing, bonus for an aced focus check', () => {
    const p = {
      done: true,
      type: 'focus',
      items: [{ first: true }, { first: true }, { first: true }, { first: true }, { state: 'right' }],
    } as unknown as PracticeAttempt;
    expect(attemptStars(p)).toBe(4 * STARS.first + STARS.hint + STARS.setDone + STARS.focusPass);
    expect(attemptStars({ ...p, done: false })).toBe(0);
  });
  it('ranks grow with stars', () => {
    expect(rankOf(0).rank).toBe(0);
    expect(rankOf(30).rank).toBe(1);
    expect(rankOf(99)).toMatchObject({ rank: 1, toNext: 1 });
    expect(rankOf(5000)).toMatchObject({ rank: 5, toNext: 0, rankProg: 1 });
  });
  it('counts a streak ending today or yesterday', () => {
    const now = new Date(2027, 2, 10, 18).getTime();
    const d = (n: number) => now - n * 864e5;
    expect(streakOf([d(0), d(1), d(2), d(4)], now)).toBe(3);
    expect(streakOf([d(1), d(2)], now)).toBe(2);
    expect(streakOf([d(3)], now)).toBe(0);
  });
  it('gives the sample child stars, badges and quests from saved attempts only', () => {
    const s = sample();
    const c = s.children[0];
    const r = rewardsOf(s, c, bankOf);
    expect(r.stars).toBeGreaterThan(0);
    expect(r.badges.find((b) => b.id === 'first-test')?.earned).toBe(true);
    expect(r.badges.find((b) => b.id === 'first-practice')?.earned).toBe(true);
    expect(r.quests.every((q) => q.status === 'r' || q.status === 'a')).toBe(true);
    // another year's attempts do not count
    expect(rewardsOf(s, { ...c, year: 5 }, bankOf).stars).toBe(0);
  });
  it('reports what one attempt added', () => {
    const s = sample();
    const c = s.children[0];
    const last = s.attempts[s.attempts.length - 1];
    const g = gainsFrom(s, c, bankOf, last.id);
    expect(g.stars).toBeGreaterThanOrEqual(attemptStars(last));
  });
});
