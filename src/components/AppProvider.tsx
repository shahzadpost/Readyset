'use client';
import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { DOMAINS } from '@/lib/config';
import { indexBank } from '@/lib/engine/adaptive';
import { addSampleChild } from '@/lib/engine/sample';
import { store } from '@/lib/store';
import type { AppState, Child, Question, QuestionBank } from '@/lib/types';

interface Ctx {
  state: AppState;
  bank: QuestionBank;
  q: (id: string) => Question;
  child: Child | undefined;
  /** Change the saved data. The function may mutate the state it is given. */
  update: (fn: (s: AppState) => void) => void;
  reset: () => void;
}

const AppCtx = createContext<Ctx | null>(null);

export function useApp(): Ctx {
  const c = useContext(AppCtx);
  if (!c) throw new Error('useApp must be used inside <AppProvider>');
  return c;
}

async function loadBank(url: string): Promise<QuestionBank> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Could not load ${url}`);
  return res.json();
}

export function AppProvider({ children }: { children: React.ReactNode }) {
  const stateRef = useRef<AppState | null>(null);
  const [bank, setBank] = useState<QuestionBank | null>(null);
  const [, setTick] = useState(0);
  const [error, setError] = useState('');

  useEffect(() => {
    // Only Numeracy is ready today; other domains plug in through DOMAINS.
    const dom = DOMAINS.find((d) => d.ready && d.dataUrl)!;
    loadBank(dom.dataUrl!)
      .then((b) => {
        const s = store.load();
        if (!s.seeded && !s.children.length) addSampleChild(s, b);
        if (!s.current && s.children.length) s.current = s.children[0].id;
        store.save(s);
        stateRef.current = s;
        setBank(b);
      })
      .catch((e) => {
        console.error(e);
        setError('Could not load questions. Please reload the page.');
      });
  }, []);

  const update = useCallback((fn: (s: AppState) => void) => {
    if (!stateRef.current) return;
    fn(stateRef.current);
    store.save(stateRef.current);
    setTick((t) => t + 1);
  }, []);

  const reset = useCallback(() => {
    if (!bank) return;
    store.clear();
    const s = store.load();
    addSampleChild(s, bank);
    store.save(s);
    stateRef.current = s;
    setTick((t) => t + 1);
  }, [bank]);

  if (error) return <p className="loading">{error}</p>;
  if (!bank || !stateRef.current) return <p className="loading">Loading ReadySet…</p>;

  const state = stateRef.current;
  const byId = indexBank(bank);
  const value: Ctx = {
    state,
    bank,
    q: (id) => byId[id],
    child: state.children.find((c) => c.id === state.current),
    update,
    reset,
  };
  return <AppCtx.Provider value={value}>{children}</AppCtx.Provider>;
}
