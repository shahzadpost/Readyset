import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { YEARS } from '@/lib/config';
import {
  CONV_N,
  conventionsPick,
  NUM_PART,
  numeracyPart1,
  numeracyPart2,
  READ_N,
  readingPick,
  sampleResult,
} from '@/lib/engine/sampleTest';
import type { QuestionBank } from '@/lib/types';

const load = (d: string): QuestionBank => JSON.parse(readFileSync(`public/data/${d}.json`, 'utf8'));
const num = load('numeracy');
const conv = load('conventions');
const read = load('reading');
const idx = (b: QuestionBank) => new Map(b.questions.map((q) => [q.id, q]));
const nq = idx(num);
const mean = (ids: string[]) => ids.reduce((s, id) => s + Number(nq.get(id)!.d), 0) / ids.length;

describe('free sample test', () => {
  for (const y of YEARS) {
    it(`Year ${y} numeracy: 3 + 3, harder part 2 after a good part 1`, () => {
      const p1 = numeracyPart1(num, y);
      expect(p1).toHaveLength(NUM_PART);
      for (const id of p1) expect(Number(nq.get(id)!.y)).toBe(y);
      const up = numeracyPart2(num, y, p1, NUM_PART);
      const down = numeracyPart2(num, y, p1, 0);
      expect(up.harder).toBe(true);
      expect(down.harder).toBe(false);
      for (const p2 of [up.ids, down.ids]) {
        expect(p2).toHaveLength(NUM_PART);
        expect(p2.some((id) => p1.includes(id))).toBe(false);
      }
      expect(mean(up.ids)).toBeGreaterThan(mean(down.ids));
    });

    it(`Year ${y} conventions and reading`, () => {
      const c = conventionsPick(conv, y);
      expect(c).toHaveLength(CONV_N);
      const cq = idx(conv);
      expect(c.filter((id) => cq.get(id)!.fmt === 'text')).toHaveLength(2);
      const r = readingPick(read, y);
      expect(r).toHaveLength(READ_N);
      const rq = idx(read);
      expect(new Set(r.map((id) => rq.get(id)!.p)).size).toBe(1);
      for (const id of r) expect(Number(rq.get(id)!.y)).toBe(y);
    });
  }

  it('scores answers and explains each wrong one', () => {
    const ids = numeracyPart1(num, 5);
    const answers = Object.fromEntries(ids.map((id, i) => [id, i < 2 ? nq.get(id)!.a : 'zzz']));
    const r = sampleResult(num, ids, answers);
    expect(r.right).toBe(2);
    expect(r.total).toBe(3);
    expect(r.work).toHaveLength(1);
    expect(r.strong).toHaveLength(2);
    const w = r.work[0].wrong[0];
    expect(w.given).toBe('zzz');
    expect(w.correct).toBeTruthy();
    expect(w.explain).toBeTruthy();
  });
});
