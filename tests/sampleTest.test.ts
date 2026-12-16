import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { SAMPLE_PART, samplePart1, samplePart2, sampleResult } from '@/lib/engine/sampleTest';
import { YEARS } from '@/lib/config';
import type { QuestionBank } from '@/lib/types';

const bank: QuestionBank = JSON.parse(readFileSync('public/data/numeracy.json', 'utf8'));
const byId = new Map(bank.questions.map((q) => [q.id, q]));
const mean = (ids: string[]) => ids.reduce((s, id) => s + byId.get(id)!.d, 0) / ids.length;

describe('free sample test', () => {
  for (const y of YEARS)
    it(`Year ${y}: 12 different questions, harder part 2 after a good part 1`, () => {
      const p1 = samplePart1(bank, y);
      expect(p1).toHaveLength(SAMPLE_PART);
      expect(new Set(p1.map((id) => byId.get(id)!.sk)).size).toBe(SAMPLE_PART);
      for (const id of p1) {
        const q = byId.get(id)!;
        expect(q.y).toBe(y);
        expect(q.pool).toBe('practice');
        expect(['mc', 'typed']).toContain(q.fmt);
      }
      const up = samplePart2(bank, y, p1, 6);
      const down = samplePart2(bank, y, p1, 1);
      expect(up.harder).toBe(true);
      expect(down.harder).toBe(false);
      for (const p2 of [up.ids, down.ids]) {
        expect(p2).toHaveLength(SAMPLE_PART);
        expect(p2.some((id) => p1.includes(id))).toBe(false);
      }
      expect(mean(up.ids)).toBeGreaterThan(mean(down.ids));
    });

  it('scores answers and lists skills to work on', () => {
    const ids = samplePart1(bank, 5);
    const answers = Object.fromEntries(ids.map((id, i) => [id, i < 4 ? byId.get(id)!.a : 'zzz']));
    const r = sampleResult(bank, ids, answers);
    expect(r.right).toBe(4);
    expect(r.total).toBe(6);
    expect(r.work).toHaveLength(2);
    expect(r.strong).toHaveLength(4);
  });
});
