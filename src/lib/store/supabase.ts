// Placeholder for the Supabase store (parent logins, consent records, results).
// Not used yet: the Supabase project (Sydney region, ap-southeast-2) has not been
// created. When it is, set NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY
// in Vercel, run supabase/schema.sql, and implement DataStore here.
export const supabaseConfigured = () =>
  Boolean(process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY);
