// Who may use the AI routes, so the Anthropic key can't be spent by strangers.
// With Supabase set up: a signed-in parent only. Without it (demo mode): only when AI_DEMO=on
// (or the older WRITING_AI_DEMO=on) is set in Vercel.
import { createClient } from '@supabase/supabase-js';
import { normaliseSupabaseUrl } from '@/lib/store/supabase';

export type AiAccess = { ok: true } | { ok: false; error: 'sign-in' | 'not-configured'; status: 401 | 501 };

export async function aiAccess(req: Request): Promise<AiAccess> {
  if (!process.env.ANTHROPIC_API_KEY) return { ok: false, error: 'not-configured', status: 501 };
  const sbUrl = normaliseSupabaseUrl(process.env.NEXT_PUBLIC_SUPABASE_URL);
  const sbKey = (process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ?? '').trim();
  if (sbUrl && sbKey) {
    const token = req.headers.get('authorization')?.replace(/^Bearer\s+/i, '');
    if (!token) return { ok: false, error: 'sign-in', status: 401 };
    const { data, error } = await createClient(sbUrl, sbKey).auth.getUser(token);
    if (error || !data.user) return { ok: false, error: 'sign-in', status: 401 };
    return { ok: true };
  }
  if (process.env.AI_DEMO === 'on' || process.env.WRITING_AI_DEMO === 'on') return { ok: true };
  return { ok: false, error: 'not-configured', status: 501 };
}
