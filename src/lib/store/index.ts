// Where children, consent and results are saved.
// Today: this browser only (localStorage). Later: Supabase (Sydney region),
// see supabase/README.md. Swap the store by changing `store` below; the rest
// of the app only talks to the DataStore interface.
import type { AppState } from '../types';
import { localStore } from './local';

export interface DataStore {
  load(): AppState;
  save(state: AppState): void;
  clear(): void;
}

export const store: DataStore = localStore;
