-- push_events, with the per-account ordering lock.
--
-- The only change from the version before 31 Dec 2026 is the advisory lock and the
-- explicit received_at: the column default is now(), which is the transaction start,
-- so a push that started early and committed late left a row below a cursor another
-- device had already been handed, and pull_events (strictly greater than the cursor)
-- never returned it. See cursor-order.md.
--
-- The lock is transaction-scoped: held from here until this push commits. That makes
-- the insert order for one account its commit order, so the timestamp written here is
-- above anything a reader can already have seen.

create or replace function public.push_events(batch jsonb) returns jsonb
language plpgsql security definer set search_path to 'public', 'pg_temp' as $function$
declare
  uid uuid := auth.uid();
  total int;
  recent int;
  accepted uuid[] := '{}';
  item jsonb;
  v_id uuid;
  v_kind text;
  v_key text;
  v_at timestamptz;
  v_device text;
begin
  if uid is null then raise exception 'not signed in' using errcode = '28000'; end if;
  if batch is null or jsonb_typeof(batch) <> 'array' then raise exception 'the batch must be a JSON array'; end if;
  total := jsonb_array_length(batch);
  if total = 0 then return jsonb_build_object('accepted', '[]'::jsonb, 'server_time', now()); end if;
  if total > 500 then raise exception 'send at most 500 changes in one call'; end if;

  perform pg_advisory_xact_lock(hashtextextended(uid::text, 0));

  -- A first sign-in imports a whole device: a few thousand rows at once is
  -- legitimate. Ten thousand in ten minutes is a loop, and it is stopped here
  -- rather than in the client, where it could be skipped.
  select count(*) into recent from public.progress_events where user_id = uid and received_at > now() - interval '10 minutes';
  if recent + total > 10000 then raise exception 'too many changes in a short time, try again in a few minutes'; end if;

  for item in select * from jsonb_array_elements(batch) loop
    v_id := (item ->> 'id')::uuid;
    v_kind := item ->> 'kind';
    v_key := item ->> 'item_key';
    v_at := coalesce((item ->> 'at')::timestamptz, now());
    v_device := left(coalesce(item ->> 'device', ''), 40);
    -- A clock that is days ahead would win every conflict for ever, so the
    -- event time is pulled back to just after "now". A clock that is behind is
    -- left alone: offline changes pushed later keep their real order.
    insert into public.progress_events (user_id, event_id, kind, item_key, value, client_at, device, received_at)
    values (uid, v_id, v_kind, v_key, item -> 'value',
            least(greatest(v_at, now() - interval '400 days'), now() + interval '1 minute'),
            nullif(v_device, ''), clock_timestamp())
    on conflict (user_id, event_id) do nothing;
    accepted := accepted || v_id;
  end loop;
  update public.profiles set last_seen_at = now() where user_id = uid;
  return jsonb_build_object('accepted', to_jsonb(accepted), 'server_time', now());
end; $function$;
