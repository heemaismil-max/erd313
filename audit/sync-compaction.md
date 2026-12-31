# Sync-log compaction (approved 29 Dec, phonemsg-01MB0D6QH54FQ5ZQ2X5T38NNZG)

## What the log is
Supabase project `mdkqqbcbsyjrcgjmxzim`, schema `public`, reached by the app through two RPCs:
`push_events(batch)` and `pull_events(since_at, since_id, max_rows)` (chunk-AVXFXANO.js).
Tables, read from `information_schema.columns` on 30 Dec 2026:

    profiles(user_id uuid, created_at timestamptz, last_seen_at timestamptz)
    progress_events(user_id uuid, event_id uuid, kind text, item_key text, value jsonb,
                    client_at timestamptz, device text, received_at timestamptz)

The client keeps a cursor of (received_at, event_id) and folds every row it pulls into state with a
last-write-wins rule per (kind, item_key), so the log is an append-only history of the same key
written many times.

## Why no client change is needed
A compacted log is one row per (kind, item_key) carrying the newest value with a fresh `received_at`,
plus every row newer than the snapshot. A device that comes back with an old cursor pulls the
snapshot rows (their received_at is newer than its cursor) and then the later rows, so it lands on
the same state; a device whose cursor is already past the snapshot already has everything and pulls
only what is new. Nothing resurrects stale state because the snapshot carries the newest value and
the newest client_at, and nothing overwrites a newer value with an older one because the fold still
compares client_at.

## The way back
Every deleted row is copied into `progress_events_archive` with its original received_at plus an
`archived_at` stamp before it is deleted, in the same transaction. Retention on the archive is a
separate decision; nothing prunes it yet.

## Status 31 Dec 14:35 — superseded draft, see below

The script below was replaced. It picked the surviving row by `received_at` and then
wrote a new row with a fresh timestamp, which is wrong twice: the fold is by
`client_at`, so a row that arrived later but carries an older client time is not the
one the app ends up with, and a fresh row is a new event no device has seen. The
version that shipped is `scripts/sync/compact_progress_events.sql`; it keeps the row
the fold would end on, unchanged. See `scripts/sync/README.md`.

## Status 30 Dec 19:15
Function written, NOT executed. The dashboard is reachable (second config, signed in, SQL editor
works), the schema above is read from the live database, and nothing has been created or changed:
the one attempt to run this script failed at parse time (`security definer` lost its newline to the
editor's auto-indent), and a batch that fails at parse never executes, so no table and no function
exist yet.
Next: run the script as a single line, dry run (p_dry true) to count, then the two-device proof
before the first real run.

## The script as drafted
```sql

-- compaction: archive table + per-student snapshot function (additive, nothing dropped yet)
create table if not exists progress_events_archive (
  user_id uuid not null,
  event_id uuid not null,
  kind text not null,
  item_key text not null,
  value jsonb,
  client_at timestamptz,
  device text,
  received_at timestamptz not null,
  archived_at timestamptz not null default now(),
  primary key (event_id)
);

create or replace function compact_progress_events(p_dry boolean default true)
returns table(users_done int, rows_archived int, rows_written int)
language plpgsql
security definer
set search_path = public
as $$
declare
  u record;
  k record;
  v_users int := 0;
  v_arch int := 0;
  v_write int := 0;
  v_latest progress_events%rowtype;
  v_del int;
begin
  for u in select distinct user_id from progress_events loop
    v_users := v_users + 1;
    for k in
      select kind, item_key, count(*) as n
      from progress_events
      where user_id = u.user_id
      group by kind, item_key
      having count(*) > 1
    loop
      select * into v_latest
      from progress_events
      where user_id = u.user_id and kind = k.kind and item_key = k.item_key
      order by received_at desc, event_id desc
      limit 1;

      if p_dry then
        v_arch := v_arch + (k.n - 1);
        v_write := v_write + 1;
      else
        with gone as (
          delete from progress_events
          where user_id = u.user_id and kind = k.kind and item_key = k.item_key
            and event_id <> v_latest.event_id
          returning user_id, event_id, kind, item_key, value, client_at, device, received_at
        )
        insert into progress_events_archive
          (user_id, event_id, kind, item_key, value, client_at, device, received_at)
        select user_id, event_id, kind, item_key, value, client_at, device, received_at from gone;
        get diagnostics v_del = row_count;
        v_arch := v_arch + v_del;

        insert into progress_events (user_id, event_id, kind, item_key, value, client_at, device, received_at)
        values (u.user_id, gen_random_uuid(), v_latest.kind, v_latest.item_key,
                v_latest.value, v_latest.client_at, v_latest.device, clock_timestamp());
        v_write := v_write + 1;
      end if;
    end loop;
  end loop;
  return query select v_users, v_arch, v_write;
end;
$$;
```
