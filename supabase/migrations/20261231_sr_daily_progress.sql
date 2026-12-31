-- how far a daily run got: laps driven, clean ones, seconds. Tells whether people give up before their first time
alter table public.sr_starts add column laps smallint, add column clean smallint, add column secs integer;
