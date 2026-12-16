'use client';
import { useMemo } from 'react';
import { rewardsOf } from '@/lib/engine/rewards';
import { useApp } from '../AppProvider';

/** Rewards for the chosen child (stars, rank, badges, quests). */
export function useRewards() {
  const { state, child, bankOf } = useApp();
  // state is mutated in place, so key the memo on the number of attempts and their finish times
  const key = state.attempts.map((a) => `${a.id}${a.done ? 1 : 0}`).join() + (child?.id ?? '') + (child?.year ?? '');
  // eslint-disable-next-line react-hooks/exhaustive-deps
  return useMemo(() => (child ? rewardsOf(state, child, bankOf) : null), [key]);
}
