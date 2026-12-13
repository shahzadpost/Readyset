-- ReadySet database plan (Supabase / Postgres, Sydney region).
-- Matches the developer brief, section 8. Not applied yet.

create table parent (
  id uuid primary key references auth.users on delete cascade,
  created_at timestamptz not null default now()
);

create table child (
  id uuid primary key default gen_random_uuid(),
  parent_id uuid not null references parent on delete cascade,
  nickname text not null check (char_length(nickname) <= 20),
  year smallint not null check (year in (3, 5, 7, 9)),
  avatar text,
  theme smallint default 0,
  pin_hash text,
  created_at timestamptz not null default now()
);

create table consent (
  id uuid primary key default gen_random_uuid(),
  parent_id uuid not null references parent on delete cascade,
  child_id uuid not null references child on delete cascade,
  notice_version text not null,
  method text not null default 'checkbox',
  agreed_at timestamptz not null default now()
);

-- One row per test or practice session. Detailed answers stay in jsonb for now.
create table attempt (
  id uuid primary key default gen_random_uuid(),
  child_id uuid not null references child on delete cascade,
  domain text not null default 'numeracy',
  type text not null check (type in ('full', 'check', 'practice', 'focus')),
  pathway text,
  started_at timestamptz not null default now(),
  ended_at timestamptz,
  ability real,
  std_error real,
  score smallint,
  total smallint,
  data jsonb not null default '{}'
);

create table settings (
  key text primary key,
  value jsonb not null,
  updated_at timestamptz not null default now()
);

alter table parent enable row level security;
alter table child enable row level security;
alter table consent enable row level security;
alter table attempt enable row level security;
alter table settings enable row level security;

create policy "own parent row" on parent for all using (id = auth.uid()) with check (id = auth.uid());
create policy "own children" on child for all using (parent_id = auth.uid()) with check (parent_id = auth.uid());
create policy "own consent" on consent for all using (parent_id = auth.uid()) with check (parent_id = auth.uid());
create policy "own attempts" on attempt for all
  using (exists (select 1 from child c where c.id = child_id and c.parent_id = auth.uid()))
  with check (exists (select 1 from child c where c.id = child_id and c.parent_id = auth.uid()));
create policy "settings readable" on settings for select using (true);
