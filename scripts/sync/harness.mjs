// Shared harness for the sync tests: the real schema, the real RPC bodies, and a
// device that syncs the way the app does.
//
// The SQL here is copied from the live database (pg_get_functiondef), not invented:
// PUSH_LEGACY is what is deployed today, PUSH_FIXED is the version that takes the
// per-account lock (see cursor-order.md). Everything else - tables, constraints,
// indexes, RLS - matches information_schema on the live project.

import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, join } from "node:path";

export const here = dirname(fileURLToPath(import.meta.url));
export const root = join(here, "..", "..");

// ---------------------------------------------------------------- the app's fold
// The chunk names carry a content hash that changes on every build, so the fold is
// located by what it does, not by its filename or its minified export name.
export async function loadAppFold() {
  // The chunk expects a browser. PGlite picks node or browser from the same globals, so
  // whatever is stubbed in here is put back afterwards and the database still starts as
  // node.
  const hadWindow = "window" in globalThis;
  const hadStorage = "localStorage" in globalThis;
  globalThis.window = globalThis.window || globalThis;
  globalThis.localStorage = globalThis.localStorage || {
    getItem: () => null, setItem: () => {}, removeItem: () => {},
  };
  for (const file of readdirSync(root).filter((f) => f.endsWith(".js"))) {
    const text = readFileSync(join(root, file), "utf8");
    if (!text.includes('case"cert"') || !text.includes('case"misses"')) continue;
    const mod = await import(pathToFileURL(join(root, file)).href);
    for (const value of Object.values(mod)) {
      if (typeof value === "function" && /case"cert"/.test(value.toString())) {
        const fold = (state, events, clean) => value(state, events, clean).state;
        if (!hadWindow) delete globalThis.window;
        if (!hadStorage) delete globalThis.localStorage;
        return { fold, file };
      }
    }
  }
  throw new Error("could not find the app's fold function in any chunk");
}

export const AUTH = `
  create schema if not exists auth;
  create table if not exists auth.users (id uuid primary key, email text);
  create or replace function auth.uid() returns uuid language sql stable as $$
    select nullif(current_setting('test.uid', true), '')::uuid
  $$;
  do $$ begin
    if not exists (select 1 from pg_roles where rolname='anon') then create role anon; end if;
    if not exists (select 1 from pg_roles where rolname='authenticated') then create role authenticated; end if;
    if not exists (select 1 from pg_roles where rolname='service_role') then create role service_role; end if;
  end $$;
`;

export const SCHEMA = `
create table public.profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  last_seen_at timestamptz
);
create table public.progress_events (
  user_id uuid not null references auth.users(id) on delete cascade,
  event_id uuid not null,
  kind text not null check (kind in ('track','answer','review','flag','note','written','misses','plan','name','cert','ink')),
  item_key text not null check (char_length(item_key) between 1 and 40),
  value jsonb check (value is null or pg_column_size(value) <= 16384),
  client_at timestamptz not null,
  device text check (device is null or char_length(device) <= 40),
  received_at timestamptz not null default now(),
  primary key (user_id, event_id)
);
create index progress_events_cursor on public.progress_events (user_id, received_at, event_id);
create index progress_events_item on public.progress_events (user_id, kind, item_key, client_at desc);
alter table public.progress_events enable row level security;
alter table public.progress_events force row level security;
alter table public.profiles enable row level security;
`;

// Exactly what is deployed on 31 Dec 2026: received_at comes from the column default,
// which is now() - the transaction start.
export const PUSH_LEGACY = `
create or replace function public.push_events(batch jsonb) returns jsonb
language plpgsql security definer set search_path to 'public','pg_temp' as $function$
declare uid uuid := auth.uid(); total int; recent int; accepted uuid[] := '{}'; item jsonb;
  v_id uuid; v_kind text; v_key text; v_at timestamptz; v_device text;
begin
  if uid is null then raise exception 'not signed in' using errcode = '28000'; end if;
  if batch is null or jsonb_typeof(batch) <> 'array' then raise exception 'the batch must be a JSON array'; end if;
  total := jsonb_array_length(batch);
  if total = 0 then return jsonb_build_object('accepted','[]'::jsonb,'server_time',now()); end if;
  if total > 500 then raise exception 'send at most 500 changes in one call'; end if;
  select count(*) into recent from public.progress_events where user_id = uid and received_at > now() - interval '10 minutes';
  if recent + total > 10000 then raise exception 'too many changes in a short time, try again in a few minutes'; end if;
  for item in select * from jsonb_array_elements(batch) loop
    v_id := (item ->> 'id')::uuid; v_kind := item ->> 'kind'; v_key := item ->> 'item_key';
    v_at := coalesce((item ->> 'at')::timestamptz, now());
    v_device := left(coalesce(item ->> 'device',''), 40);
    insert into public.progress_events (user_id, event_id, kind, item_key, value, client_at, device)
    values (uid, v_id, v_kind, v_key, item -> 'value',
            least(greatest(v_at, now() - interval '400 days'), now() + interval '1 minute'),
            nullif(v_device,''))
    on conflict (user_id, event_id) do nothing;
    accepted := accepted || v_id;
  end loop;
  update public.profiles set last_seen_at = now() where user_id = uid;
  return jsonb_build_object('accepted', to_jsonb(accepted), 'server_time', now());
end; $function$;
`;

// The fix: one push at a time per account, and the timestamp taken inside that lock
// rather than from the transaction start.
export const PUSH_FIXED = `
create or replace function public.push_events(batch jsonb) returns jsonb
language plpgsql security definer set search_path to 'public','pg_temp' as $function$
declare uid uuid := auth.uid(); total int; recent int; accepted uuid[] := '{}'; item jsonb;
  v_id uuid; v_kind text; v_key text; v_at timestamptz; v_device text;
begin
  if uid is null then raise exception 'not signed in' using errcode = '28000'; end if;
  if batch is null or jsonb_typeof(batch) <> 'array' then raise exception 'the batch must be a JSON array'; end if;
  total := jsonb_array_length(batch);
  if total = 0 then return jsonb_build_object('accepted','[]'::jsonb,'server_time',now()); end if;
  if total > 500 then raise exception 'send at most 500 changes in one call'; end if;
  -- One push at a time per account, held until this push commits. A device's cursor is
  -- a (received_at, event_id) pair, so a row must never commit below a cursor already
  -- handed out. With this lock the insert order for an account is its commit order, and
  -- the timestamp below is taken inside it, so that cannot happen.
  perform pg_advisory_xact_lock(hashtextextended(uid::text, 0));
  select count(*) into recent from public.progress_events where user_id = uid and received_at > now() - interval '10 minutes';
  if recent + total > 10000 then raise exception 'too many changes in a short time, try again in a few minutes'; end if;
  for item in select * from jsonb_array_elements(batch) loop
    v_id := (item ->> 'id')::uuid; v_kind := item ->> 'kind'; v_key := item ->> 'item_key';
    v_at := coalesce((item ->> 'at')::timestamptz, now());
    v_device := left(coalesce(item ->> 'device',''), 40);
    insert into public.progress_events (user_id, event_id, kind, item_key, value, client_at, device, received_at)
    values (uid, v_id, v_kind, v_key, item -> 'value',
            least(greatest(v_at, now() - interval '400 days'), now() + interval '1 minute'),
            nullif(v_device,''), clock_timestamp())
    on conflict (user_id, event_id) do nothing;
    accepted := accepted || v_id;
  end loop;
  update public.profiles set last_seen_at = now() where user_id = uid;
  return jsonb_build_object('accepted', to_jsonb(accepted), 'server_time', now());
end; $function$;
`;

export const PULL = `
create or replace function public.pull_events(
  since_at timestamptz default '1970-01-01 00:00:00+00',
  since_id uuid default '00000000-0000-0000-0000-000000000000',
  max_rows integer default 1000)
returns table(event_id uuid, kind text, item_key text, value jsonb, client_at timestamptz,
              device text, received_at timestamptz)
language plpgsql security definer set search_path to 'public','pg_temp' as $function$
declare uid uuid := auth.uid();
begin
  if uid is null then raise exception 'not signed in' using errcode = '28000'; end if;
  return query select e.event_id, e.kind, e.item_key, e.value, e.client_at, e.device, e.received_at
    from public.progress_events e
   where e.user_id = uid
     and (e.received_at, e.event_id) > (coalesce(since_at,'epoch'), coalesce(since_id,'00000000-0000-0000-0000-000000000000'::uuid))
   order by e.received_at asc, e.event_id asc
   limit least(greatest(coalesce(max_rows,1000),1),2000);
end; $function$;
`;

export const PAGE = 500;

export class Server {
  constructor(db) { this.db = db; }
  async as(uid, sql, params = []) {
    await this.db.query("select set_config('test.uid', $1, false)", [uid]);
    return (await this.db.query(sql, params)).rows;
  }
  async push(uid, events) {
    return this.as(uid, "select public.push_events($1::jsonb) as r",
      [JSON.stringify(events.map((e) => ({
        id: e.id, kind: e.kind, item_key: e.key, value: e.value, at: e.at, device: e.device,
      })))]);
  }
  async pull(uid, cursor, limit = PAGE) {
    const rows = await this.as(uid,
      "select * from public.pull_events($1,$2,$3)",
      [cursor ? cursor.at : "1970-01-01T00:00:00Z",
       cursor ? cursor.id : "00000000-0000-0000-0000-000000000000", limit]);
    return rows.map((r) => ({
      id: r.event_id, kind: r.kind, key: r.item_key, value: r.value,
      at: r.client_at.toISOString(), device: r.device, received_at: r.received_at.toISOString(),
    }));
  }
}

export class Device {
  constructor(name, server, fold, uid) {
    this.name = name; this.server = server; this.fold = fold; this.uid = uid;
    this.state = {}; this.outbox = []; this.cursor = null; this.online = true;
    this.pulled = 0; this.meta = {};
  }
  local(event) { this.outbox.push({ ...event, device: this.name }); this.stamp([event], this.name); }
  // The app keeps a small per-key stamp so a device does not overwrite a newer note
  // with its own older copy when it pulls its own push back. Same rule as applyRows.
  stamp(events, from) {
    for (const e of events) {
      if (e.kind !== "note" && e.kind !== "written") continue;
      this.meta[`${e.kind}:${e.key}`] = { d: from, at: e.at };
    }
  }
  keep(row) {
    if (row.kind !== "note" && row.kind !== "written") return true;
    const bucket = row.kind === "note" ? (this.state.notes || {}) : (this.state.written || {});
    const current = bucket[row.key];
    const value = typeof row.value === "string" ? row.value : null;
    if (!current || value === null || current === value) return true;
    const meta = this.meta[`${row.kind}:${row.key}`];
    const metaAt = Date.parse((meta && meta.at) || "");
    const eventAt = Date.parse(row.at || "");
    return !(meta && !Number.isNaN(metaAt) && (Number.isNaN(eventAt) || metaAt > eventAt));
  }
  async sync() {
    if (!this.online) throw new Error(`${this.name} is offline`);
    for (let page = 0; page < 40; page += 1) {
      const rows = (await this.server.pull(this.uid, this.cursor)).filter((r) => this.keep(r));
      if (!rows.length) break;
      this.state = this.fold(this.state, [...rows, ...this.outbox], (s) => s);
      this.stamp(rows, "server");
      this.pulled += rows.length;
      const last = rows[rows.length - 1];
      this.cursor = { at: last.received_at, id: last.id };
      if (rows.length < PAGE) break;
    }
    if (this.outbox.length) {
      await this.server.push(this.uid, this.outbox);
      this.outbox = [];
    }
    return this.state;
  }
  async firstSync() { this.cursor = null; return this.sync(); }
}

// ---------------------------------------------------------------- helpers
let uidSeq = 0;
export const newUser = () => `00000000-0000-4000-8000-${String(++uidSeq).padStart(12, "0")}`;
export const uuid = () => crypto.randomUUID();
export const iso = (ms) => new Date(ms).toISOString();

export function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

export const KINDS = ["track", "answer", "review", "flag", "note", "written", "misses", "plan", "name", "cert", "ink"];

export function randomHistory(rand, n) {
  const events = [];
  let t = Date.parse("2026-12-01T08:00:00Z");
  for (let i = 0; i < n; i += 1) {
    t += Math.floor(rand() * 3600 * 1000);
    const kind = KINDS[Math.floor(rand() * KINDS.length)];
    const key = `${kind === "track" ? "L" + (1 + Math.floor(rand() * 4)) : "k" + Math.floor(rand() * 6)}`
      + (kind === "track" ? ":" + ["studied", "reviewed", "solved"][Math.floor(rand() * 3)] : "");
    let value;
    switch (kind) {
      case "track": value = rand() < 0.2 ? null : iso(t); break;
      case "answer": value = rand() < 0.2 ? null : { chosen: Math.floor(rand() * 4), right: rand() < 0.5 }; break;
      case "review": value = rand() < 0.2 ? null : { stage: Math.floor(rand() * 5), due: iso(t + 86400000) }; break;
      case "flag": value = rand() < 0.3 ? null : true; break;
      case "note": case "written": value = rand() < 0.2 ? null : "note " + Math.floor(rand() * 5); break;
      case "misses": value = rand() < 0.2 ? null : Math.floor(rand() * 5); break;
      case "plan": value = rand() < 0.2 ? null : "plan " + Math.floor(rand() * 3); break;
      case "name": value = rand() < 0.2 ? null : "name " + Math.floor(rand() * 3); break;
      case "cert": value = rand() < 0.2 ? null : `2026-0${1 + Math.floor(rand() * 9)}-1${Math.floor(rand() * 9)}`; break;
      case "ink": value = rand() < 0.2 ? null : [{ c: "Red", p: [[0, 0, 1, 1]] }]; break;
      default: value = null;
    }
    events.push({ id: uuid(), kind, key, value, at: iso(t), device: "seed" });
  }
  return events;
}

export function assert(cond, message) { if (!cond) throw new Error("FAILED: " + message); }
export function deepEqual(a, b) { return JSON.stringify(sortKeys(a)) === JSON.stringify(sortKeys(b)); }
export function sortKeys(v) {
  if (Array.isArray(v)) return v.map(sortKeys);
  if (v && typeof v === "object") {
    const out = {};
    for (const k of Object.keys(v).sort()) out[k] = sortKeys(v[k]);
    return out;
  }
  return v;
}
export function diffKeys(a, b) {
  const out = {};
  for (const section of Object.keys(a)) {
    if (JSON.stringify(sortKeys(a[section])) === JSON.stringify(sortKeys(b[section]))) continue;
    if (a[section] && typeof a[section] === "object" && !Array.isArray(a[section])) {
      out[section] = {};
      for (const k of Object.keys(a[section])) {
        if (JSON.stringify(a[section][k]) !== JSON.stringify((b[section] || {})[k])) out[section][k] = [a[section][k], (b[section] || {})[k]];
      }
    } else out[section] = [a[section], b[section]];
  }
  return out;
}
