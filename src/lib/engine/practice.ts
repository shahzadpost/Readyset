import type { AppState, Child, PracticeAttempt, QuestionBank } from '../types';
import { pick, uid, type Rng } from '../util';
import { indexBank } from './adaptive';
import { isRight, levelFromTheta } from './scoring';
import { childTheta, skillMap } from './skills';

/** Practice only ever uses the practice pool, so mock tests stay fresh.
 * The practice screen shows one-choice and typed answers, so other formats are kept for tests. */
const practicePool = (bank: QuestionBank, year: string) =>
  bank.questions.filter(
    (q) => q.pool === 'practice' && String(q.y) === year && !/needs/i.test(q.st) && ['mc', 'typed', 'text'].includes(q.fmt),
  );

export function practiceSkills(state: AppState, bank: QuestionBank, child: Child, only?: string | null) {
  if (only) return [only];
  const m = skillMap(state, bank, child);
  const list = Object.values(m)
    .filter((s) => s.status !== 'g')
    .sort((a, b) => Number(a.status === 'n') - Number(b.status === 'n') || a.p - b.p);
  const avail = new Set(practicePool(bank, String(child.year)).map((q) => q.sk));
  const ids = list.map((s) => s.id).filter((id) => avail.has(id));
  return (ids.length ? ids : [...avail]).slice(0, 3);
}

export function newPractice(
  state: AppState,
  bank: QuestionBank,
  child: Child,
  only?: string | null,
  focus?: boolean,
): PracticeAttempt {
  return {
    id: uid(),
    childId: child.id,
    domain: bank.domain,
    type: focus ? 'focus' : 'practice',
    year: String(child.year),
    skills: practiceSkills(state, bank, child, only),
    n: focus ? 5 : 10,
    lvl: Math.max(1, levelFromTheta(childTheta(state, child.id, bank.domain)) - 1),
    run: 0,
    items: [],
    start: Date.now(),
    done: false,
  };
}

/** Weakest skill first, start one level below the child, no repeats within 30 days where possible. */
export function nextPracticeQ(
  state: AppState,
  bank: QuestionBank,
  p: PracticeAttempt,
  rnd: Rng = Math.random,
): string {
  const k = p.skills.length;
  const idx = p.items.length;
  const sk = p.skills[Math.min(k - 1, Math.floor(idx / Math.ceil(p.n / k)))];
  const used = new Set(p.items.map((i) => i.id));
  const month = Date.now() - 30 * 864e5;
  const seen = new Set(
    state.attempts
      .filter((a) => a.childId === p.childId && 'items' in a && (a.end ?? 0) > month)
      .flatMap((a) => (a as PracticeAttempt).items.map((i) => i.id)),
  );
  const all = practicePool(bank, p.year);
  let pool = all.filter((q) => q.sk === sk && !used.has(q.id));
  const fresh = pool.filter((q) => !seen.has(q.id));
  if (fresh.length) pool = fresh;
  if (!pool.length) pool = all.filter((q) => !used.has(q.id));
  const best = Math.min(...pool.map((q) => Math.abs(q.d - p.lvl)));
  return pick(
    pool.filter((q) => Math.abs(q.d - p.lvl) === best),
    rnd,
  ).id;
}

/** Record an answer: first miss gives a hint, second try shows the answer. Steps level up/down after 2 in a row. */
export function answerPractice(bank: QuestionBank, p: PracticeAttempt, v: string) {
  const cur = p.items[p.items.length - 1];
  const q = indexBank(bank)[cur.id];
  cur.v = v;
  const ok = isRight(q, v);
  if (cur.state === 'hint') {
    cur.state = ok ? 'right' : 'wrong';
    return;
  }
  cur.v1 = v;
  cur.first = ok;
  cur.state = ok ? 'right' : 'hint';
  p.run = ok ? (p.run > 0 ? p.run + 1 : 1) : p.run < 0 ? p.run - 1 : -1;
  if (p.run >= 2) {
    p.lvl = Math.min(5, p.lvl + 1);
    p.run = 0;
  }
  if (p.run <= -2) {
    p.lvl = Math.max(1, p.lvl - 1);
    p.run = 0;
  }
}
