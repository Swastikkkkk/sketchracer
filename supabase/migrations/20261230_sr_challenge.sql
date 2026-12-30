-- Laps sent to friends as a link. Only the sr-challenge function (service role) touches this: row level security is on with no policies. To take one down, delete its row.
create table public.sr_challenge (code text primary key, track text not null check (char_length(track) <= 1500), light text not null, car text not null, ms integer not null check (ms between 10000 and 1200000), name text not null check (char_length(name) <= 14), a jsonb not null, g text not null check (char_length(g) <= 120000), src text not null, opens integer not null default 0, seen timestamptz not null default now(), at timestamptz not null default now());
create index sr_challenge_src on public.sr_challenge (src, at desc);
create index sr_challenge_seen on public.sr_challenge (seen);
alter table public.sr_challenge enable row level security;
revoke all on public.sr_challenge from anon, authenticated;
