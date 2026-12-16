// Saves children, consent and results to Supabase (Sydney region).
// Row level security (supabase/schema.sql) makes sure a parent only ever
// reaches their own children.
import { createClient, type SupabaseClient } from '@supabase/supabase-js';
import { PRIVACY_NOTICE_VERSION, withDefaults } from '../config';
import { isTest, type AppState, type Attempt, type Child, type Settings } from '../types';
import type { DataStore } from './index';
import { emptyState } from './local';

const clean = (v?: string) => (v ?? '').trim().replace(/^['"]|['"]$/g, '').trim();

/**
 * Accepts the Project URL as pasted from Supabase, and forgives common slips:
 * missing https://, a trailing slash or /rest/v1, or just the project id.
 */
export function normaliseSupabaseUrl(raw?: string): string {
  let u = clean(raw);
  if (!u) return '';
  if (/^[a-z0-9]{20}$/.test(u)) u = `${u}.supabase.co`; // project id only
  const dash = u.match(/supabase\.com\/dashboard\/project\/([a-z0-9]{20})/); // dashboard link
  if (dash) u = `${dash[1]}.supabase.co`;
  if (!/^https?:\/\//i.test(u)) u = `https://${u}`;
  return u.replace(/\/(rest|auth)\/v1.*$/i, '').replace(/\/+$/, '');
}

const SUPABASE_URL = normaliseSupabaseUrl(process.env.NEXT_PUBLIC_SUPABASE_URL);
const SUPABASE_KEY = clean(process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY);

export const supabaseConfigured = () => Boolean(SUPABASE_URL || SUPABASE_KEY);

/** A plain-words problem with the two Vercel settings, or '' if they look fine. */
export function supabaseConfigProblem(): string {
  if (!SUPABASE_URL) return 'NEXT_PUBLIC_SUPABASE_URL is empty.';
  if (!SUPABASE_KEY) return 'NEXT_PUBLIC_SUPABASE_ANON_KEY is empty.';
  try {
    new globalThis.URL(SUPABASE_URL);
  } catch {
    return `NEXT_PUBLIC_SUPABASE_URL is not a web address (it is "${SUPABASE_URL}").`;
  }
  if (/^sb_secret_/.test(SUPABASE_KEY) || /service_role/.test(SUPABASE_KEY))
    return 'NEXT_PUBLIC_SUPABASE_ANON_KEY is the secret key. Use the publishable (anon) key instead.';
  return '';
}

let client: SupabaseClient | null = null;
export function supabase(): SupabaseClient {
  if (!client) client = createClient(SUPABASE_URL, SUPABASE_KEY, { auth: { persistSession: true, autoRefreshToken: true } });
  return client;
}

const iso = (t?: number) => (t ? new Date(t).toISOString() : null);
const CURRENT_KEY = 'readyset.currentChild';

const childRow = (c: Child) => ({ id: c.id, nickname: c.name, year: c.year, theme: c.theme ?? 0 });

function attemptRow(a: Attempt) {
  const t = isTest(a) ? a : null;
  return {
    id: a.id,
    child_id: a.childId,
    domain: a.domain,
    // Writing rows are stored with type 'practice' (domain 'writing' tells them apart), so the
    // live database needs no change; the full attempt, with its real type, is kept in "data".
    type: a.type === 'writing' ? 'practice' : a.type,
    done: a.done,
    pathway: t?.pathway ?? null,
    started_at: iso(a.start),
    ended_at: iso(a.end),
    ability: t?.th ?? null,
    std_error: t?.se ?? null,
    score: t?.score ?? null,
    total: t?.total ?? null,
    data: a,
    updated_at: new Date().toISOString(),
  };
}

export function createSupabaseStore(userId: string, onError: (msg: string) => void): DataStore {
  const sb = supabase();
  // What the database already holds, so we only send rows that changed.
  const sent = new Map<string, string>();
  let pending: AppState | null = null;
  let timer: ReturnType<typeof setTimeout> | null = null;
  let running: Promise<void> = Promise.resolve();

  async function push(state: AppState) {
    // Children first (attempts point at them).
    const childIds = new Set(state.children.map((c) => c.id));
    for (const c of state.children) {
      const row = childRow(c);
      const k = 'c:' + c.id;
      const json = JSON.stringify(row);
      if (sent.get(k) === json) continue;
      const isNew = !sent.has(k);
      const { error } = await sb.from('child').upsert(row);
      if (error) throw error;
      if (isNew && c.consent) {
        const { error: e2 } = await sb.from('consent').insert({
          child_id: c.id,
          notice_version: c.consent.notice,
          agreed_at: iso(c.consent.at),
        });
        if (e2) throw e2;
      }
      sent.set(k, json);
    }
    for (const k of [...sent.keys()].filter((k) => k.startsWith('c:') && !childIds.has(k.slice(2)))) {
      const { error } = await sb.from('child').delete().eq('id', k.slice(2)); // cascades to consent and attempts
      if (error) throw error;
      sent.delete(k);
    }
    const attemptIds = new Set(state.attempts.map((a) => a.id));
    const changed = state.attempts.filter((a) => sent.get('a:' + a.id) !== JSON.stringify(a));
    if (changed.length) {
      const { error } = await sb.from('attempt').upsert(changed.map(attemptRow));
      if (error) throw error;
      for (const a of changed) sent.set('a:' + a.id, JSON.stringify(a));
    }
    const gone = [...sent.keys()].filter((k) => k.startsWith('a:') && !attemptIds.has(k.slice(2)));
    if (gone.length) {
      const { error } = await sb.from('attempt').delete().in('id', gone.map((k) => k.slice(2)));
      if (error) throw error;
      gone.forEach((k) => sent.delete(k));
    }
    const sj = JSON.stringify(state.settings);
    if (state.isAdmin && sent.get('settings') !== sj) {
      const { error } = await sb.from('settings').upsert({ key: 'app', value: state.settings, updated_at: new Date().toISOString() });
      if (error) throw error;
      sent.set('settings', sj);
    }
  }

  const store: DataStore = {
    remote: true,
    async load() {
      const { data: user } = await sb.auth.getUser();
      const meta = user.user?.user_metadata ?? {};
      // Make sure the parent row exists, with the notice they agreed to at sign-up.
      const { data: parent } = await sb.from('parent').select('id').eq('id', userId).maybeSingle();
      if (!parent) {
        const { error } = await sb.from('parent').insert({
          id: userId,
          notice_version: meta.notice_version ?? PRIVACY_NOTICE_VERSION,
          agreed_at: meta.agreed_at ?? new Date().toISOString(),
        });
        if (error) throw error;
      }
      const [kids, atts, consents, settings, admin] = await Promise.all([
        sb.from('child').select('*').order('created_at'),
        sb.from('attempt').select('data').order('started_at'),
        sb.from('consent').select('child_id, notice_version, agreed_at'),
        sb.from('settings').select('value').eq('key', 'app').maybeSingle(),
        sb.from('admin').select('user_id').eq('user_id', userId).maybeSingle(),
      ]);
      for (const r of [kids, atts, consents]) if (r.error) throw r.error;
      const s = emptyState();
      s.seeded = true;
      s.isAdmin = !!admin.data;
      s.settings = withDefaults(settings.data?.value as Partial<Settings> | null);
      sent.set('settings', JSON.stringify(s.settings));
      for (const k of kids.data!) {
        const cons = consents.data!.find((c) => c.child_id === k.id);
        const c: Child = {
          id: k.id,
          name: k.nickname,
          year: k.year,
          theme: k.theme,
          consent: cons ? { at: Date.parse(cons.agreed_at), notice: cons.notice_version } : undefined,
        };
        s.children.push(c);
        sent.set('c:' + c.id, JSON.stringify(childRow(c)));
      }
      for (const r of atts.data!) {
        const a = r.data as Attempt;
        s.attempts.push(a);
        sent.set('a:' + a.id, JSON.stringify(a));
      }
      const cur = localStorage.getItem(CURRENT_KEY);
      s.current = s.children.find((c) => c.id === cur)?.id ?? s.children[0]?.id ?? null;
      return s;
    },
    save(state) {
      try {
        if (state.current) localStorage.setItem(CURRENT_KEY, state.current);
      } catch {}
      pending = state;
      if (timer) clearTimeout(timer);
      timer = setTimeout(() => void store.flush(), 1500);
    },
    flush() {
      if (timer) clearTimeout(timer);
      timer = null;
      const st = pending;
      pending = null;
      if (!st) return running;
      running = running
        .then(() => push(st))
        .catch((e) => {
          console.error(e);
          pending = pending ?? st; // try again next time
          onError('Could not save to your account. Check your internet connection; we will keep trying.');
        });
      return running;
    },
  };
  return store;
}
