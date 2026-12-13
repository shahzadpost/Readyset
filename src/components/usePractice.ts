'use client';
import { useRouter } from 'next/navigation';
import { newPractice, nextPracticeQ } from '@/lib/engine/practice';
import { useApp } from './AppProvider';

/** Returns a function that starts a practice set (or 5-question focus check) and opens it. */
export function usePractice() {
  const { state, bank, child, update } = useApp();
  const router = useRouter();
  return (only?: string | null, focus?: boolean) => {
    if (!child) return;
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
