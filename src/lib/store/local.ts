import { DEFAULT_SETTINGS } from '../config';
import type { AppState } from '../types';
import type { DataStore } from './index';

const KEY = 'readyset.v1';

export const emptyState = (): AppState => ({
  version: 1,
  children: [],
  current: null,
  attempts: [],
  settings: structuredClone(DEFAULT_SETTINGS),
  seeded: false,
});

export const localStore: DataStore = {
  remote: false,
  async load() {
    let s: AppState | null = null;
    try {
      s = JSON.parse(localStorage.getItem(KEY) || 'null');
    } catch {
      s = null;
    }
    if (!s) return emptyState();
    s.settings = { ...structuredClone(DEFAULT_SETTINGS), ...(s.settings || {}) };
    s.version = 1;
    return s;
  },
  save(state) {
    try {
      localStorage.setItem(KEY, JSON.stringify(state));
    } catch {
      /* storage full or blocked: keep going in memory */
    }
  },
  async flush() {},
};

export function clearLocal() {
  try {
    localStorage.removeItem(KEY);
  } catch {}
}
