-- Sync-log compaction for the ERD 313 study site.
-- Approved by the site owner on 29 Dec 2026 (phonemsg-01MB0D6QH54FQ5ZQ2X5T38NNZG):
-- keep a per-student snapshot of the current state and drop the log entries the
-- snapshot accounts for. Old rows are archived first, so the change is undoable.
--
-- What "accounts for" means here is the client's own fold, not a guess:
-- the app sorts every event by (client_at at millisecond precision, event_id) and
-- applies them in that order. Every kind is last-write-wins in that order except
-- two, which are not: `misses` keeps the highest count and `cert` keeps the
-- earliest date. Those two are compacted to the rows that still decide their
-- value, and every other kind to its last row.
--
-- Nothing is re-stamped and no row is invented: the surviving row keeps its
-- event_id and its received_at, so a device's (received_at, event_id) cursor
-- still points where it pointed and no device can skip a row it has not seen.

create table if not exists public.progress_events_archive (
  user_id     uuid        not null references auth.users(id) on delete cascade,
  event_id    uuid        not null,
  kind        text        not null,
  item_key    text        not null,
  value       jsonb,
  client_at   timestamptz not null,
  device      text,
  received_at timestamptz not null,
  archived_at timestamptz not null default now(),
  primary key (user_id, event_id)
);

alter table public.progress_events_archive enable row level security;
revoke all on public.progress_events_archive from anon, authenticated;

create index if not exists progress_events_archive_age
  on public.progress_events_archive (archived_at);
create index if not exists progress_events_archive_user
  on public.progress_events_archive (user_id, received_at);

create or replace function public.compact_progress_events(
  p_dry  boolean default true,
  p_user uuid    default null
)
returns table (users_scanned int, groups_seen int, rows_before bigint, rows_kept bigint, rows_archived bigint)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_before bigint;
  v_kept   bigint;
  v_arch   bigint;
  v_users  int;
  v_groups int;
begin
  select count(*), count(distinct (user_id, kind, item_key)), count(distinct user_id)
    into v_before, v_groups, v_users
    from public.progress_events e
   where p_user is null or e.user_id = p_user;

  drop table if exists pg_temp._compact_pick;
  create temp table _compact_pick as
  with w1 as (
    select e.user_id, e.event_id, e.kind, e.item_key, e.value, e.client_at, e.device, e.received_at,
           row_number() over (
             partition by e.user_id, e.kind, e.item_key
             order by date_trunc('milliseconds', e.client_at) asc, e.event_id::text asc
           ) as rn
      from public.progress_events e
     where p_user is null or e.user_id = p_user
  ),
  w2 as (
    select w1.*,
           max(rn) over g as last_rn,
           max(case when value is null or jsonb_typeof(value) = 'null' then rn end) over g as last_null_rn,
           case when w1.kind = 'misses' and w1.value is not null and jsonb_typeof(w1.value) <> 'null'
                      and (w1.value #>> '{}') ~ '^[0-9]+(\.[0-9]+)?$'
                then (w1.value #>> '{}')::numeric end as cand_num,
           case when w1.kind = 'cert' and jsonb_typeof(w1.value) = 'string'
                      and (w1.value #>> '{}') ~ '^\d{4}-\d{2}-\d{2}$'
                then (w1.value #>> '{}') end as cand_txt
      from w1 window g as (partition by w1.user_id, w1.kind, w1.item_key)
  ),
  w3 as (
    select w2.*,
           max(cand_num) filter (where rn > coalesce(last_null_rn, 0)) over g as best_max,
           min(cand_txt) filter (where rn > coalesce(last_null_rn, 0)) over g as best_min
      from w2 window g as (partition by w2.user_id, w2.kind, w2.item_key)
  ),
  w4 as (
    select w3.*,
           max(rn) filter (
             where rn > coalesce(last_null_rn, 0)
               and case kind when 'misses' then cand_num = best_max
                              when 'cert'   then cand_txt = best_min end
           ) over g as best_rn
      from w3 window g as (partition by w3.user_id, w3.kind, w3.item_key)
  )
  select user_id, event_id,
         case kind
           when 'misses' then coalesce(rn = last_null_rn, false) or coalesce(rn = best_rn, false)
                              or (last_null_rn is null and best_rn is null and rn = last_rn)
           when 'cert'   then coalesce(rn = last_null_rn, false) or coalesce(rn = best_rn, false)
                              or (last_null_rn is null and best_rn is null and rn = last_rn)
           else rn = last_rn
         end as keep
    from w4;

  select count(*) into v_kept from _compact_pick where keep;
  select v_before - v_kept into v_arch;

  if p_dry then
    return query select v_users, v_groups, v_before, v_kept, v_arch;
    return;
  end if;

  with gone as (
    delete from public.progress_events e
     using _compact_pick p
     where p.keep = false
       and e.user_id = p.user_id
       and e.event_id = p.event_id
    returning e.user_id, e.event_id, e.kind, e.item_key, e.value, e.client_at, e.device, e.received_at
  ), archived as (
    insert into public.progress_events_archive
      (user_id, event_id, kind, item_key, value, client_at, device, received_at)
    select user_id, event_id, kind, item_key, value, client_at, device, received_at from gone
    on conflict (user_id, event_id) do nothing
    returning 1
  )
  select count(*) into v_arch from archived;

  return query select v_users, v_groups, v_before, v_kept, v_arch;
end;
$$;

revoke all on function public.compact_progress_events(boolean, uuid) from public, anon, authenticated;
grant execute on function public.compact_progress_events(boolean, uuid) to service_role;

-- Undo: put archived rows back. They come back with a fresh received_at so every
-- device pulls them again; each carries its original client_at, so the fold lands
-- on the same values it would have landed on without the compaction.
create or replace function public.restore_progress_events(
  p_user  uuid,
  p_since timestamptz default '1970-01-01 00:00:00+00'
)
returns bigint
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare v_n bigint;
begin
  -- Same ordering rule as push_events: a restored row gets a fresh received_at, so it
  -- must be taken under the same per-account lock or it can land below a cursor.
  perform pg_advisory_xact_lock(hashtextextended(p_user::text, 0));
  with back as (
    insert into public.progress_events (user_id, event_id, kind, item_key, value, client_at, device, received_at)
    select user_id, event_id, kind, item_key, value, client_at, device, clock_timestamp()
      from public.progress_events_archive
     where user_id = p_user and archived_at >= p_since
    on conflict (user_id, event_id) do nothing
    returning 1
  )
  select count(*) into v_n from back;
  return v_n;
end;
$$;

revoke all on function public.restore_progress_events(uuid, timestamptz) from public, anon, authenticated;
grant execute on function public.restore_progress_events(uuid, timestamptz) to service_role;

-- Retention on the archive. The window is 30 days; nothing calls this on its own
-- until the schedule below exists, so a mistake stays recoverable meanwhile.
create or replace function public.purge_progress_events_archive(p_keep interval default '30 days')
returns bigint
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare v_n bigint;
begin
  delete from public.progress_events_archive where archived_at < now() - p_keep;
  get diagnostics v_n = row_count;
  return v_n;
end;
$$;

revoke all on function public.purge_progress_events_archive(interval) from public, anon, authenticated;
grant execute on function public.purge_progress_events_archive(interval) to service_role;
