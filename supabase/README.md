# Supabase setup

Parent logins, consent records and saved results live in Supabase, in the
**Sydney region** so data stays in Australia. Until the two Supabase settings
are added to Vercel, the site runs in demo mode (browser only, sample child).

## One-time steps

1. **Create the tables.** Supabase > SQL Editor > New query. Paste all of
   `schema.sql`, click **Run**. It is safe to run again later.
2. **Email sign-in.** Authentication > Sign In / Providers > Email: keep it
   on, and keep **Confirm email** on.
3. **Website address.** Authentication > URL Configuration: set **Site URL**
   to the Vercel address (for example `https://readyset-xxxx.vercel.app`) and
   add the same address to **Redirect URLs**. This makes the links in
   confirmation and password emails open the site.
4. **Connect Vercel.** Supabase > Project Settings > API (or Data API): copy the
   Project URL and the anon / publishable key. In Vercel > Project > Settings >
   Environment Variables add `NEXT_PUBLIC_SUPABASE_URL` and
   `NEXT_PUBLIC_SUPABASE_ANON_KEY`, then **Redeploy**.
5. **Make yourself the site owner** (so you can see Settings). Sign up on the
   site first, then run in the SQL editor, with your email:

   ```sql
   insert into public.admin (user_id)
   select id from auth.users where email = 'you@example.com';
   ```

## How it is protected

Row level security means each parent can only read and change their own
children, consent records and results. Settings can be read by everyone but
changed only by people in the `admin` table. `delete_my_account()` lets a
signed-in parent delete their own login, which removes everything linked to it.

## Before public launch

Supabase's built-in email sender is limited to a few emails an hour. Set up a
proper email service (Authentication > Emails > SMTP Settings) before real
families sign up.
