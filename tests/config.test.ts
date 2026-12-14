import { describe, expect, it } from 'vitest';
import { normaliseSupabaseUrl } from '@/lib/store/supabase';

describe('Supabase URL setting', () => {
  const good = 'https://ypbjmtepyphgibtahmxg.supabase.co';
  it.each([
    good,
    ' ypbjmtepyphgibtahmxg.supabase.co ',
    '"https://ypbjmtepyphgibtahmxg.supabase.co/"',
    'https://ypbjmtepyphgibtahmxg.supabase.co/rest/v1/',
    'ypbjmtepyphgibtahmxg',
    'https://supabase.com/dashboard/project/ypbjmtepyphgibtahmxg/settings/api',
  ])('fixes %s', (raw) => expect(normaliseSupabaseUrl(raw)).toBe(good));
});
