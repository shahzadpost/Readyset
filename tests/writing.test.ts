import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { DOMAINS } from '@/lib/config';
import { autoTips, CRITERIA, maxScore, textStats, writingMinutes, type WritingBank } from '@/lib/writing';

const bank: WritingBank = JSON.parse(readFileSync('public/data/writing.json', 'utf8'));

describe('writing prompts', () => {
  it('is listed as ready', () => {
    expect(DOMAINS.find((d) => d.id === 'writing')?.ready).toBe(true);
  });
  it('every year has at least 6 narrative and 6 persuasive prompts', () => {
    for (const y of [3, 5, 7, 9])
      for (const g of ['narrative', 'persuasive'])
        expect(bank.prompts.filter((p) => p.years.includes(y) && p.genre === g).length, `Y${y} ${g}`).toBeGreaterThanOrEqual(6);
  });
  it('ids are unique and every prompt is complete and has a review status', () => {
    expect(new Set(bank.prompts.map((p) => p.id)).size).toBe(bank.prompts.length);
    for (const p of bank.prompts) {
      expect(p.title && p.task && p.lead.length && Object.keys(p.ideas).length, p.id).toBeTruthy();
      expect(p.st).toMatch(/Draft|Reviewed by teacher/);
    }
  });
  it('has a plan for each genre and band', () => {
    for (const g of ['narrative', 'persuasive'] as const) for (const b of ['35', '79']) expect(bank.plan[g][b].length).toBeGreaterThan(2);
  });
});

describe('criteria', () => {
  it('match the NAPLAN totals: narrative 47, persuasive 48, 10 criteria each', () => {
    expect(CRITERIA.narrative).toHaveLength(10);
    expect(CRITERIA.persuasive).toHaveLength(10);
    expect(maxScore('narrative')).toBe(47);
    expect(maxScore('persuasive')).toBe(48);
  });
  it('time is 40 minutes for Year 3 and 42 for the others', () => {
    expect(writingMinutes(3)).toBe(40);
    expect([5, 7, 9].map(writingMinutes)).toEqual([42, 42, 42]);
  });
});

describe('automatic checks', () => {
  const text =
    'one day i went to the park and i saw a dog and it ran and it jumped and it barked.\n' +
    'The dog was big. The dog was brown. The dog was happy. The dog ran away';
  const s = textStats(text);
  it('counts words, sentences and paragraphs', () => {
    expect(s.words).toBe(37);
    expect(s.sentences).toBe(5);
    expect(s.paragraphs).toBe(1);
  });
  it('finds small-letter starts, lower-case i, a missing full stop, and run-ons', () => {
    expect(s.noCapital).toBe(1);
    expect(s.lowerI).toBe(2);
    expect(s.noEndMark).toBe(true);
    expect(s.andRuns).toBe(1);
    expect(s.sameStart?.[0]).toBe('the');
  });
  it('gives tips linked to criteria', () => {
    const tips = autoTips(s, 'narrative', 3);
    expect(tips.some((t) => t.c === 'par' && !t.ok)).toBe(true);
    expect(tips.some((t) => t.c === 'pun' && !t.ok)).toBe(true);
  });
  it('spots persuasive language', () => {
    const p = textStats('In my opinion, every school should have a garden. Imagine fresh food every day! Clearly it is vital.');
    expect(p.persuasive).toEqual(expect.arrayContaining(['should', 'clearly', 'imagine', 'in my opinion', 'vital']));
  });
});
