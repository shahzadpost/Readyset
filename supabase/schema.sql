-- ReadySet database setup (Supabase, Sydney region).
-- Paste this whole file into Supabase > SQL Editor > New query, then click Run.
-- Safe to run again: it only creates what is missing.

-- Parents: one row per login. Records which privacy notice they agreed to.
create table if not exists public.parent (
  id uuid primary key references auth.users on delete cascade,
  notice_version text,
  agreed_at timestamptz,
  created_at timestamptz not null default now()
);

-- Children: nickname and year only. No surname, birthday, school or photo.
create table if not exists public.child (
  id text primary key,
  parent_id uuid not null references public.parent on delete cascade default auth.uid(),
  nickname text not null check (char_length(nickname) between 1 and 20),
  year smallint not null check (year in (3, 5, 7, 9)),
  theme smallint not null default 0,
  created_at timestamptz not null default now()
);

-- Parental consent for each child: who agreed, when, which notice version.
create table if not exists public.consent (
  id bigint generated always as identity primary key,
  parent_id uuid not null references public.parent on delete cascade default auth.uid(),
  child_id text not null references public.child on delete cascade,
  notice_version text not null,
  method text not null default 'checkbox',
  agreed_at timestamptz not null default now()
);

-- Tests and practice sessions. Answers are kept in "data".
create table if not exists public.attempt (
  id text primary key,
  child_id text not null references public.child on delete cascade,
  domain text not null default 'numeracy',
  type text not null check (type in ('full', 'check', 'practice', 'focus')),
  done boolean not null default false,
  pathway text,
  started_at timestamptz,
  ended_at timestamptz,
  ability real,
  std_error real,
  score smallint,
  total smallint,
  data jsonb not null default '{}',
  updated_at timestamptz not null default now()
);
create index if not exists attempt_child_idx on public.attempt (child_id);

-- Site settings (branching rules, level cut-points, prices). Everyone reads, only admins change.
create table if not exists public.settings (
  key text primary key,
  value jsonb not null,
  updated_at timestamptz not null default now()
);

-- Site owners. Add yourself after signing up (see supabase/README.md).
create table if not exists public.admin (
  user_id uuid primary key references auth.users on delete cascade
);

-- Let signed-in parents use these tables through the website (row level security
-- below still limits each parent to their own rows). Newer Supabase projects
-- no longer grant this automatically.
grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on public.parent, public.child, public.consent, public.attempt, public.settings to authenticated;
grant select on public.admin to authenticated;
grant select on public.settings to anon;
grant usage, select on all sequences in schema public to authenticated;

alter table public.parent enable row level security;
alter table public.child enable row level security;
alter table public.consent enable row level security;
alter table public.attempt enable row level security;
alter table public.settings enable row level security;
alter table public.admin enable row level security;

-- Each parent sees and changes only their own rows.
drop policy if exists "own parent row" on public.parent;
create policy "own parent row" on public.parent for all to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

drop policy if exists "own children" on public.child;
create policy "own children" on public.child for all to authenticated
  using (parent_id = auth.uid()) with check (parent_id = auth.uid());

drop policy if exists "own consent" on public.consent;
create policy "own consent" on public.consent for all to authenticated
  using (parent_id = auth.uid()) with check (parent_id = auth.uid());

drop policy if exists "own attempts" on public.attempt;
create policy "own attempts" on public.attempt for all to authenticated
  using (exists (select 1 from public.child c where c.id = child_id and c.parent_id = auth.uid()))
  with check (exists (select 1 from public.child c where c.id = child_id and c.parent_id = auth.uid()));

drop policy if exists "read settings" on public.settings;
create policy "read settings" on public.settings for select using (true);

drop policy if exists "admins change settings" on public.settings;
create policy "admins change settings" on public.settings for all to authenticated
  using (exists (select 1 from public.admin a where a.user_id = auth.uid()))
  with check (exists (select 1 from public.admin a where a.user_id = auth.uid()));

drop policy if exists "see own admin row" on public.admin;
create policy "see own admin row" on public.admin for select to authenticated
  using (user_id = auth.uid());

-- Lets a parent delete their whole account (login, children, consent, results) from the Account page.
create or replace function public.delete_my_account()
returns void
language sql
security definer
set search_path = ''
as $$
  delete from auth.users where id = auth.uid();
$$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;
