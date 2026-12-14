'use client';
import { usePathname } from 'next/navigation';
import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { DOMAINS } from '@/lib/config';
import { indexBank } from '@/lib/engine/adaptive';
import { addSampleChild } from '@/lib/engine/sample';
import type { DataStore } from '@/lib/store';
import { clearLocal, localStore } from '@/lib/store/local';
import { createSupabaseStore, supabase, supabaseConfigured } from '@/lib/store/supabase';
import type { AppState, Child, Question, QuestionBank } from '@/lib/types';
import { AuthGate } from './AuthGate';

interface Ctx {
  state: AppState;
  bank: QuestionBank;
  q: (id: string) => Question;
  child: Child | undefined;
  /** Change the saved data. The function may mutate the state it is given. */
  update: (fn: (s: AppState) => void) => void;
  /** true when signed in and saving to the parent's online account */
  remote: boolean;
  email?: string;
  saveError: string;
  /** Browser-only mode: wipe and re-add the sample child */
  reset: () => void;
  signOut: () => Promise<void>;
  flush: () => Promise<void>;
}

const AppCtx = createContext<Ctx | null>(null);

export function useApp(): Ctx {
  const c = useContext(AppCtx);
  if (!c) throw new Error('useApp must be used inside <AppProvider>');
  return c;
}

// Pages that work without signing in or loading questions.
const PUBLIC_PATHS = ['/privacy'];

export function AppProvider({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  if (PUBLIC_PATHS.includes(path)) return <>{children}</>;
  if (!supabaseConfigured()) return <DataProvider makeStore={() => localStore}>{children}</DataProvider>;
  return (
    <AuthGate>
      {(user) => (
        <DataProvider key={user.id} email={user.email} makeStore={(onErr) => createSupabaseStore(user.id, onErr)}>
          {children}
        </DataProvider>
      )}
    </AuthGate>
  );
}

let bankPromise: Promise<QuestionBank> | null = null;
function loadBank(): Promise<QuestionBank> {
  // Only Numeracy is ready today; other domains plug in through DOMAINS.
  const dom = DOMAINS.find((d) => d.ready && d.dataUrl)!;
  bankPromise ??= fetch(dom.dataUrl!).then((r) => {
    if (!r.ok) throw new Error(`Could not load ${dom.dataUrl}`);
    return r.json();
  });
  return bankPromise;
}

function DataProvider({
  children,
  makeStore,
  email,
}: {
  children: React.ReactNode;
  makeStore: (onError: (m: string) => void) => DataStore;
  email?: string;
}) {
  const stateRef = useRef<AppState | null>(null);
  const storeRef = useRef<DataStore | null>(null);
  const [bank, setBank] = useState<QuestionBank | null>(null);
  const [, setTick] = useState(0);
  const [error, setError] = useState('');
  const [saveError, setSaveError] = useState('');

  useEffect(() => {
    const store = makeStore(setSaveError);
    storeRef.current = store;
    Promise.all([loadBank(), store.load()])
      .then(([b, s]) => {
        if (!store.remote && !s.seeded && !s.children.length) addSampleChild(s, b);
        if (!s.current && s.children.length) s.current = s.children[0].id;
        if (!store.remote) store.save(s);
        stateRef.current = s;
        setBank(b);
      })
      .catch((e) => {
        console.error(e);
        const m = e?.message || String(e);
        setError(
          /permission denied/i.test(m)
            ? `The database isn't fully set up yet (${m}). Run the latest supabase/schema.sql in Supabase's SQL Editor, then reload this page.`
            : /relation .* does not exist|could not find the table/i.test(m)
              ? `The database tables are missing (${m}). Run supabase/schema.sql in Supabase's SQL Editor, then reload this page.`
              : `Something went wrong while loading: ${m}`,
        );
      });
    // Send any unsaved answers when the tab is hidden or closed.
    const onHide = () => void store.flush();
    window.addEventListener('pagehide', onHide);
    document.addEventListener('visibilitychange', onHide);
    return () => {
      window.removeEventListener('pagehide', onHide);
      document.removeEventListener('visibilitychange', onHide);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const update = useCallback((fn: (s: AppState) => void) => {
    if (!stateRef.current || !storeRef.current) return;
    fn(stateRef.current);
    storeRef.current.save(stateRef.current);
    setSaveError('');
    setTick((t) => t + 1);
  }, []);

  const reset = useCallback(() => {
    if (!bank || storeRef.current?.remote) return;
    clearLocal();
    localStore.load().then((s) => {
      addSampleChild(s, bank);
      localStore.save(s);
      stateRef.current = s;
      setTick((t) => t + 1);
    });
  }, [bank]);

  const signOut = useCallback(async () => {
    await storeRef.current?.flush();
    await supabase().auth.signOut();
  }, []);

  const flush = useCallback(async () => {
    await storeRef.current?.flush();
  }, []);

  if (error)
    return (
      <section className="wrap" style={{ padding: '40px 0', maxWidth: 640 }}>
        <h1>ReadySet couldn&apos;t load</h1>
        <p className="fbk no">{error}</p>
        <div className="actions">
          <button className="btn yl" onClick={() => window.location.reload()}>
            Try again
          </button>
          {email && (
            <button className="btn alt" onClick={() => supabase().auth.signOut()}>
              Sign out
            </button>
          )}
        </div>
      </section>
    );
  if (!bank || !stateRef.current) return <p className="loading">Loading ReadySet…</p>;

  const state = stateRef.current;
  const byId = indexBank(bank);
  const value: Ctx = {
    state,
    bank,
    q: (id) => byId[id],
    child: state.children.find((c) => c.id === state.current),
    update,
    remote: !!storeRef.current?.remote,
    email,
    saveError,
    reset,
    signOut,
    flush,
  };
  return <AppCtx.Provider value={value}>{children}</AppCtx.Provider>;
}
