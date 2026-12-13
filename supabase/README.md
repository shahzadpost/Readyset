# Supabase plan (not set up yet)

Parent logins, consent records and saved results will live in Supabase, in the
**Sydney region (ap-southeast-2)** so data stays in Australia.

Steps when ready:

1. Create a Supabase project, region **Sydney**.
2. Run `schema.sql` in the SQL editor.
3. In Authentication, turn on email sign-in with email confirmation (and Google/Apple later).
4. Add `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` to Vercel.
5. Implement the `DataStore` interface in `src/lib/store/supabase.ts` and switch
   `store` in `src/lib/store/index.ts`.

Row level security keeps each parent to their own children. Children have no
login of their own: they pick their profile inside the parent's account.
