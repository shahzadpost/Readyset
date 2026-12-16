'use client';
import { useRouter } from 'next/navigation';
import { newPractice, nextPracticeQ } from '@/lib/engine/practice';
import type { DomainId } from '@/lib/types';
import { useApp } from './AppProvider';

/** Returns a function that starts a practice set (or 5-question focus check) and opens it.
 * Uses the dashboard's test area unless another one is given. */
export function usePractice() {
  const { state, bank: current, bankOf, child, update } = useApp();
  const router = useRouter();
  return (only?: string | null, focus?: boolean, domain?: DomainId) => {
    if (!child) return;
    const bank = domain ? bankOf(domain) : current;
    const p = newPractice(state, bank, child, only, focus);
    p.items.push({ id: nextPracticeQ(state, bank, p) });
    update((s) => {
      // drop any unfinished practice for this child, then save the new one
      s.attempts = s.attempts.filter((a) => !(a.childId === child.id && !a.done && 'items' in a));
      s.attempts.push(p);
    });
    router.push(`/practice/${p.id}`);
  };
}
