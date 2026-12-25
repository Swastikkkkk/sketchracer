-- SketchRacer daily times. Only the sr-daily function (service role) touches these: row level security is on with no policies.
create table public.sr_names (name_key text primary key, name text not null, owner text not null, made timestamptz not null default now());
create table public.sr_starts (id uuid primary key default gen_random_uuid(), day date not null, owner text not null, at timestamptz not null default now());
create index sr_starts_owner on public.sr_starts (owner, at desc);
create table public.sr_runs (id bigint generated always as identity primary key, day date not null, name_key text not null references public.sr_names on delete cascade, name text not null, owner text not null, ms integer not null check (ms > 10000),
  start_id uuid references public.sr_starts on delete set null, tape text not null, tape_hash text not null, sim_ms integer not null, wall_ms integer not null, at timestamptz not null default now(), unique (day, name_key), unique (day, tape_hash));
create index sr_runs_board on public.sr_runs (day, ms);
create index sr_runs_name on public.sr_runs (name_key);
create index sr_runs_start on public.sr_runs (start_id);
alter table public.sr_names enable row level security; alter table public.sr_starts enable row level security; alter table public.sr_runs enable row level security;
revoke all on public.sr_names, public.sr_starts, public.sr_runs from anon, authenticated;
