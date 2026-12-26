-- SketchRacer campus races. Only the sr-campus function (service role) touches these: row level security is on with no policies.
-- To take an entry off the board, tick hidden on its row in sr_campus, or delete the row. A hidden name stays off, whatever it drives next.
create table public.sr_campus_starts (id uuid primary key default gen_random_uuid(), race text not null, owner text not null, tries smallint not null default 0, at timestamptz not null default now());
create index sr_campus_starts_owner on public.sr_campus_starts (owner, at desc);
create index sr_campus_starts_at on public.sr_campus_starts (at);
create table public.sr_campus (id bigint generated always as identity primary key, race text not null, name_key text not null, name text not null, year smallint not null check (year between 0 and 6), course text not null default '' check (char_length(course) <= 24), car text not null, ms integer not null check (ms > 10000),
  owner text not null, tape text not null, tape_hash text not null, sim_ms integer not null, hidden boolean not null default false, at timestamptz not null default now(), unique (race, name_key), unique (race, tape_hash));
create index sr_campus_board on public.sr_campus (race, ms) where not hidden;
create index sr_campus_name on public.sr_campus (name_key);
create index sr_campus_owner on public.sr_campus (owner);
alter table public.sr_campus_starts enable row level security; alter table public.sr_campus enable row level security;
revoke all on public.sr_campus_starts, public.sr_campus from anon, authenticated;
