// Rewards: stars, a companion that grows, badges and quests.
// Everything is worked out from the saved attempts, so nothing extra is stored and
// online accounts need no database change. Practice on skills that need work earns
// the most stars, so the rewards push children towards their weak areas.
import { DOMAINS } from '../config';
import { isTest, isWriting, type AppState, type Attempt, type Child, type DomainId, type PracticeAttempt, type QuestionBank } from '../types';
import { progressScore } from './scoring';
import { skillMap } from './skills';

export const STARS = {
  /** practice question right first time */
  first: 2,
  /** practice question right after the hint */
  hint: 1,
  /** finishing a practice set or focus check */
  setDone: 5,
  /** focus check with 4 or 5 right first time */
  focusPass: 5,
  /** finishing a quick check-up / full practice test */
  check: 5,
  full: 10,
  /** a skill that needed work is now strong (after practising it) */
  conquered: 15,
  /** finishing a Writing task */
  writing: 10,
} as const;

/** The companion grows as stars add up. Same cosmic theme for Years 3 to 9. */
export const RANKS = [
  { name: 'Stardust', at: 0 },
  { name: 'Spark', at: 30 },
  { name: 'Comet', at: 100 },
  { name: 'Shooting star', at: 250 },
  { name: 'Supernova', at: 500 },
  { name: 'Galaxy', at: 1000 },
] as const;

export type BadgeIcon = 'flag' | 'bolt' | 'target' | 'flame' | 'gem' | 'crown' | 'compass' | 'rocket' | 'star' | 'trophy' | 'up' | 'moon';

export interface Badge {
  id: string;
  name: string;
  how: string;
  icon: BadgeIcon;
  earned: boolean;
  /** progress towards it, 0 to 1 */
  prog: number;
}

export interface Quest {
  domain: DomainId;
  skill: string;
  name: string;
  status: 'r' | 'a';
}

export interface Rewards {
  stars: number;
  rank: number;
  /** stars still needed for the next rank (0 at the top) */
  toNext: number;
  /** 0 to 1 through the current rank */
  rankProg: number;
  streak: number;
  /** days with something finished, this week (Mon-Sun) */
  week: boolean[];
  badges: Badge[];
  conquered: { domain: DomainId; skill: string; name: string }[];
  /** weakest skill per ready test area: practise it for the most stars */
  quests: Quest[];
  /** stars from each finished attempt, by attempt id */
  byAttempt: Record<string, number>;
}

/** Stars from one finished attempt */
export function attemptStars(a: Attempt): number {
  if (!a.done) return 0;
  if (isTest(a)) return a.type === 'full' ? STARS.full : STARS.check;
  if (isWriting(a)) return STARS.writing;
  const p = a as PracticeAttempt;
  let s = STARS.setDone;
  for (const it of p.items) s += it.first ? STARS.first : it.state === 'right' ? STARS.hint : 0;
  if (p.type === 'focus' && p.items.filter((i) => i.first).length >= 4) s += STARS.focusPass;
  return s;
}

const dayKey = (t: number) => {
  const d = new Date(t);
  return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
};

/** Days in a row (ending today, or yesterday if nothing yet today) with a finished test or practice set */
export function streakOf(times: number[], now = Date.now()): number {
  const days = new Set(times.map(dayKey));
  const d = new Date(now);
  if (!days.has(dayKey(d.getTime()))) d.setDate(d.getDate() - 1);
  let n = 0;
  while (days.has(dayKey(d.getTime()))) {
    n++;
    d.setDate(d.getDate() - 1);
  }
  return n;
}

export function rankOf(stars: number) {
  let r = 0;
  RANKS.forEach((x, i) => {
    if (stars >= x.at) r = i;
  });
  const next = RANKS[r + 1];
  return {
    rank: r,
    toNext: next ? next.at - stars : 0,
    rankProg: next ? (stars - RANKS[r].at) / (next.at - RANKS[r].at) : 1,
  };
}

export function rewardsOf(
  state: AppState,
  child: Child,
  bankOf: (d: DomainId) => QuestionBank | undefined,
  now = Date.now(),
): Rewards {
  const mine = state.attempts.filter((a) => a.childId === child.id && a.done && String(a.year) === String(child.year));
  const byAttempt: Record<string, number> = {};
  let stars = 0;
  for (const a of mine) {
    byAttempt[a.id] = attemptStars(a);
    stars += byAttempt[a.id];
  }

  const tests = mine.filter(isTest);
  const practice = mine.filter((a): a is PracticeAttempt => !isTest(a) && !isWriting(a));

  // Skills that needed work, were practised, and are now strong.
  const conquered: Rewards['conquered'] = [];
  const quests: Quest[] = [];
  const ready = DOMAINS.filter((d) => d.ready);
  for (const d of ready) {
    const bank = bankOf(d.id);
    if (!bank || bank.domain !== d.id) continue;
    const m = skillMap(state, bank, child);
    const practised = new Set(
      practice.filter((a) => a.domain === d.id).flatMap((a) => a.skills),
    );
    for (const id of practised) {
      if (m[id]?.status === 'g') conquered.push({ domain: d.id, skill: id, name: bank.skills[id]?.name ?? id });
    }
    const weak = Object.values(m)
      .filter((s) => (s.status === 'r' || s.status === 'a') && bank.skills[s.id])
      .sort((a, b) => a.p - b.p)[0];
    if (weak) quests.push({ domain: d.id, skill: weak.id, name: bank.skills[weak.id].name, status: weak.status as 'r' | 'a' });
  }
  stars += conquered.length * STARS.conquered;

  const times = mine.map((a) => a.end ?? a.start);
  const streak = streakOf(times, now);
  const monday = new Date(now);
  monday.setHours(0, 0, 0, 0);
  monday.setDate(monday.getDate() - ((monday.getDay() + 6) % 7));
  const daySet = new Set(times.map(dayKey));
  const week = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(monday);
    d.setDate(d.getDate() + i);
    return daySet.has(dayKey(d.getTime()));
  });

  const bestSet = Math.max(0, ...practice.filter((p) => p.type === 'practice').map((p) => p.items.filter((i) => i.first).length));
  const domainsTried = new Set(mine.map((a) => a.domain)).size;
  const levelledUp = ready.some((d) => {
    const t = tests.filter((a) => a.domain === d.id && a.th != null);
    return t.some((a, i) => i > 0 && progressScore(a.th!) > progressScore(t[i - 1].th!));
  });
  // Longest streak ever, for the streak badges
  const sorted = [...daySet].map((k) => {
    const [y, m, d] = k.split('-').map(Number);
    return new Date(y, m, d).getTime();
  });
  sorted.sort((a, b) => a - b);
  let best = 0,
    run = 0;
  sorted.forEach((t, i) => {
    run = i && Math.round((t - sorted[i - 1]) / 864e5) === 1 ? run + 1 : 1;
    best = Math.max(best, run);
  });

  const b = (id: string, name: string, how: string, icon: BadgeIcon, have: number, need: number): Badge => ({
    id,
    name,
    how,
    icon,
    earned: have >= need,
    prog: Math.min(1, have / need),
  });
  const badges: Badge[] = [
    b('first-test', 'Lift-off', 'Finish your first check-up or practice test', 'rocket', tests.length, 1),
    b('first-practice', 'Power-up', 'Finish a practice set', 'bolt', practice.length, 1),
    b('full-test', 'Marathon', 'Finish a full practice test', 'flag', tests.filter((a) => a.type === 'full').length, 1),
    b('sharp', 'Sharp shooter', 'Get 8 or more right first time in a practice set', 'target', bestSet, 8),
    b('focus', 'Laser focus', 'Get 4 or 5 right in a focus check', 'moon', practice.filter((p) => p.type === 'focus' && p.items.filter((i) => i.first).length >= 4).length, 1),
    b('streak3', 'On fire', 'Practise 3 days in a row', 'flame', best, 3),
    b('streak7', 'Unstoppable', 'Practise 7 days in a row', 'flame', best, 7),
    b('conquer1', 'Skill tamer', 'Turn a skill that needed work into a strong skill', 'gem', conquered.length, 1),
    b('conquer5', 'Skill master', 'Turn 5 skills that needed work into strong skills', 'crown', conquered.length, 5),
    b('level-up', 'Level up', 'Beat your progress score in a later test', 'up', levelledUp ? 1 : 0, 1),
    b('explorer', 'Explorer', 'Try every test area', 'compass', domainsTried, ready.length),
    b('stars100', 'Star collector', 'Collect 100 stars', 'star', stars, 100),
    b('stars500', 'Star keeper', 'Collect 500 stars', 'trophy', stars, 500),
  ];

  return { stars, ...rankOf(stars), streak, week, badges, conquered, quests, byAttempt };
}

/** What one attempt added: its stars, plus badges and conquered skills that appeared with it. */
export function gainsFrom(
  state: AppState,
  child: Child,
  bankOf: (d: DomainId) => QuestionBank | undefined,
  attemptId: string,
) {
  const after = rewardsOf(state, child, bankOf);
  const before = rewardsOf({ ...state, attempts: state.attempts.filter((a) => a.id !== attemptId) }, child, bankOf);
  const had = new Set(before.badges.filter((x) => x.earned).map((x) => x.id));
  const hadSkills = new Set(before.conquered.map((x) => x.skill));
  return {
    stars: after.stars - before.stars,
    badges: after.badges.filter((x) => x.earned && !had.has(x.id)),
    conquered: after.conquered.filter((x) => !hadSkills.has(x.skill)),
    rankUp: after.rank > before.rank ? RANKS[after.rank].name : null,
    after,
  };
}
