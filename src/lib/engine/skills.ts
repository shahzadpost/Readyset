import type { SkillStatus } from '../config';
import { isTest, type AppState, type Child, type Question, type QuestionBank } from '../types';
import { indexBank, order } from './adaptive';
import { isRight, logit, mistakeOf } from './scoring';

export interface ResponseRow {
  q: Question;
  v?: string;
  x: number;
  t?: number;
}

export function responses(state: AppState, bank: QuestionBank, childId: string): ResponseRow[] {
  const byId = indexBank(bank);
  const out: ResponseRow[] = [];
  for (const a of state.attempts) {
    if (a.childId !== childId || !a.done || a.domain !== bank.domain) continue;
    if (isTest(a)) {
      for (const id of order(a)) {
        const v = a.answers[id]?.v;
        out.push({ q: byId[id], v, x: isRight(byId[id], v) ? 1 : 0, t: a.end });
      }
    } else if ('items' in a) {
      for (const it of a.items) out.push({ q: byId[it.id], v: it.v1, x: it.first ? 1 : 0, t: a.end });
    }
  }
  return out.filter((r) => r.q);
}

/** The child's ability from their latest finished test (in one domain, if given) */
export function childTheta(state: AppState, childId: string, domain?: string): number {
  const t = state.attempts.filter(
    (a) => a.childId === childId && a.done && isTest(a) && a.th != null && (!domain || a.domain === domain),
  );
  const last = t[t.length - 1];
  return last && isTest(last) ? (last.th ?? 0) : 0;
}

export interface SkillEstimate {
  id: string;
  n: number;
  sw: number;
  sx: number;
  p: number;
  status: SkillStatus;
  mist: Record<string, number>;
}

/** Difficulty-weighted percent correct per skill. A missed easy question counts more than a missed hard one. */
export function skillMap(state: AppState, bank: QuestionBank, child: Child): Record<string, SkillEstimate> {
  const th = childTheta(state, child.id, bank.domain);
  const st = state.settings.skill;
  const m: Record<string, SkillEstimate> = {};
  for (const r of responses(state, bank, child.id)) {
    const b = logit(r.q.d);
    const w = r.x ? 1 + Math.max(0, b - th) / 2.5 : 1 + Math.max(0, th - b) / 2.5;
    const k = r.q.sk;
    const s = (m[k] ??= { id: k, n: 0, sw: 0, sx: 0, p: 0, status: 'n', mist: {} });
    s.n++;
    s.sw += w;
    s.sx += w * r.x;
    const mk = mistakeOf(r.q, r.v);
    if (mk) s.mist[mk] = (s.mist[mk] || 0) + 1;
  }
  for (const s of Object.values(m)) {
    s.p = s.sx / s.sw;
    s.status = s.n < st.min ? 'n' : s.p >= st.strong ? 'g' : s.p < st.weak ? 'r' : 'a';
  }
  return m;
}

export function topMistake(state: AppState, bank: QuestionBank, child: Child): [string, number] | null {
  const c: Record<string, number> = {};
  for (const r of responses(state, bank, child.id)) {
    const mk = mistakeOf(r.q, r.v);
    if (mk) c[mk] = (c[mk] || 0) + 1;
  }
  const e = Object.entries(c).sort((a, b) => b[1] - a[1])[0];
  return e && e[1] >= 2 ? e : null;
}
