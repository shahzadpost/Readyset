// Where children, consent and results are saved.
// - No Supabase settings: this browser only (localStorage), with a sample child.
// - NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY set: parent logins,
//   and everything is saved in Supabase (Sydney region). See supabase/README.md.
// The rest of the app only talks to the DataStore interface.
import type { AppState } from '../types';

export interface DataStore {
  /** true when data is saved to the parent's online account */
  remote: boolean;
  load(): Promise<AppState>;
  /** Save the latest state. May be delayed and batched. */
  save(state: AppState): void;
  /** Send anything still waiting to be saved. */
  flush(): Promise<void>;
}
