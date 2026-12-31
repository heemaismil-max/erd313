// Proves that compacting the sync log does not change what any device ends up with.
//
// Run:  npm install @electric-sql/pglite   (once, in this folder)
//       node scripts/sync/test_sync_compaction.mjs
//
// It runs the real compact_progress_events() from compact_progress_events.sql against
// a Postgres (PGlite, in-process) carrying the real progress_events table, the real
// push_events / pull_events bodies, and folds the result with the app's own fold
// function, imported from the built chunk that ships to students.
//
// The fold is not re-implemented here. The test finds the chunk that exports it and
// uses that function, so the proof is about the code students actually run.

import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, join } from "node:path";
import { PGlite } from "@electric-sql/pglite";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..", "..");

// ---------------------------------------------------------------- the app's fold
// The chunk names carry a content hash that changes on every build, so the fold is
// located by what it does, not by its filename or its minified export name.
async function loadAppFold() {
  globalThis.window = globalThis.window || globalThis;
  globalThis.localStorage = globalThis.localStorage || {
    getItem: () => null, setItem: () => {}, removeItem: () => {},
  };
  const candidates = readdirSync(root).filter((f) => f.endsWith(".js"));
  for (const file of candidates) {
    const text = readFileSync(join(root, file), "utf8");
    if (!text.includes('case"cert"') || !text.includes('case"misses"')) continue;
    const mod = await import(pathToFileURL(join(root, file)).href);
    for (const value of Object.values(mod)) {
      if (typeof value === "function" && /case"cert"/.test(value.toString())) {
        return { fold: (state, events, clean) => value(state, events, clean).state, file };
      }
    }
  }
  throw new Error("could not find the app's fold function in any chunk");
}

// ---------------------------------------------------------------- the real schema
const AUTH = `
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

// Copied from the live database (pg_get_functiondef), with auth.uid() left in place:
// the stub above reads it from a session setting instead.
const PUSH = `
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

const PULL = `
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

const SCHEMA = `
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

// ---------------------------------------------------------------- the devices
const PAGE = 500;

class Server {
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

class Device {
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
    const sameDevice = !!(meta && meta.d && row.device && meta.d === row.device);
    const metaAt = Date.parse((meta && meta.at) || "");
    const eventAt = Date.parse(row.at || "");
    const metaNewer = !Number.isNaN(metaAt) && (Number.isNaN(eventAt) || metaAt > eventAt);
    return !(meta && metaNewer);
  }
  async sync() {
    if (!this.online) throw new Error(`${this.name} is offline`);
    // Same order as the app's run(): pull, fold, move the cursor, then push.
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
  // a device that has never synced
  async firstSync() { this.cursor = null; return this.sync(); }
}

// ---------------------------------------------------------------- helpers
let uidSeq = 0;
const newUser = () => `00000000-0000-4000-8000-${String(++uidSeq).padStart(12, "0")}`;
const uuid = () => crypto.randomUUID();
const iso = (ms) => new Date(ms).toISOString();

function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

const KINDS = ["track", "answer", "review", "flag", "note", "written", "misses", "plan", "name", "cert", "ink"];

function randomHistory(rand, n) {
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

function diffKeys(a, b) {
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

function assert(cond, message) { if (!cond) throw new Error("FAILED: " + message); }
function deepEqual(a, b) { return JSON.stringify(sortKeys(a)) === JSON.stringify(sortKeys(b)); }
function sortKeys(v) {
  if (Array.isArray(v)) return v.map(sortKeys);
  if (v && typeof v === "object") {
    const out = {};
    for (const k of Object.keys(v).sort()) out[k] = sortKeys(v[k]);
    return out;
  }
  return v;
}

// ---------------------------------------------------------------- scenarios
async function main() {
  // PGlite reads the environment to pick node vs browser, so it starts before the
  // browser-ish globals the built chunk expects are stubbed in.
  const db = new PGlite();
  await db.query("select 1");
  const { fold, file } = await loadAppFold();
  console.log(`fold function: ${file}`);
  await db.exec(AUTH);
  await db.exec(SCHEMA);
  await db.exec(PUSH);
  await db.exec(PULL);
  await db.exec(readFileSync(join(here, "compact_progress_events.sql"), "utf8"));
  const server = new Server(db);

  const results = [];
  const record = (name, ok, note) => { results.push({ name, ok, note }); console.log(`${ok ? "ok  " : "FAIL"} ${name}${note ? " — " + note : ""}`); };

  // 1. the two-device proof the owner asked for
  {
    const uid = newUser();
    await db.query("insert into auth.users (id) values ($1)", [uid]);
    await db.query("insert into profiles (user_id) values ($1)", [uid]);
    const A = new Device("phone", server, fold, uid);
    const B = new Device("tablet", server, fold, uid);
    const base = Date.parse("2026-12-20T09:00:00Z");

    // A studies, syncs, then goes offline.
    A.local({ id: uuid(), kind: "track", key: "L1:studied", value: iso(base), at: iso(base) });
    A.local({ id: uuid(), kind: "misses", key: "q7", value: 1, at: iso(base + 1000) });
    A.local({ id: uuid(), kind: "note", key: "L1", value: "A note", at: iso(base + 2000) });
    await A.sync();

    A.online = false;
    // A keeps working for a week, offline.
    const aEvents = [];
    for (let d = 1; d <= 7; d += 1) {
      const ev = [
        { id: uuid(), kind: "track", key: "L2:studied", value: iso(base + d * 86400000), at: iso(base + d * 86400000) },
        { id: uuid(), kind: "misses", key: "q7", value: d + 1, at: iso(base + d * 86400000 + 1000) },
        { id: uuid(), kind: "note", key: "L2", value: `A day ${d}`, at: iso(base + d * 86400000 + 2000) },
      ];
      aEvents.push(...ev);
      ev.forEach((e) => A.local(e));
    }

    // B works the same week, online, and wins on the keys both touch from day 3 on.
    await B.firstSync();
    const bEvents = [];
    for (let d = 1; d <= 7; d += 1) {
      const at = base + d * 86400000 + 5000;
      const ev = [
        { id: uuid(), kind: "track", key: "L2:studied", value: iso(at), at: iso(at) },
        { id: uuid(), kind: "misses", key: "q7", value: d + 3, at: iso(at) },
        { id: uuid(), kind: "note", key: "L2", value: `B day ${d}`, at: iso(at) },
        { id: uuid(), kind: "answer", key: `q${d}`, value: { chosen: d % 4, right: d % 2 === 0 }, at: iso(at) },
      ];
      bEvents.push(...ev);
      ev.forEach((e) => B.local(e));
      await B.sync();
    }

    // Compaction runs while A is still away.
    const before = (await db.query("select count(*)::int n from progress_events")).rows[0].n;
    const dry = (await server.as(uid, "select * from public.compact_progress_events(true,$1)", [uid]))[0];
    const after0 = (await db.query("select count(*)::int n from progress_events")).rows[0].n;
    const run = (await server.as(uid, "select * from public.compact_progress_events(false,$1)", [uid]))[0];
    const after = (await db.query("select count(*)::int n from progress_events")).rows[0].n;
        record("compaction is idempotent under a dry run",
      dry.rows_kept === run.rows_kept && dry.rows_archived === run.rows_archived,
      `dry kept ${dry.rows_kept} archived ${dry.rows_archived}`);
    record("the dry run changed nothing", before === after0, `${before} rows before and after`);
    record("compaction actually dropped rows",
      after < before && Number(run.rows_archived) === before - after,
      `${before} rows -> ${after}, archived ${run.rows_archived}`);

    const again = (await server.as(uid, "select * from public.compact_progress_events(false,$1)", [uid]))[0];
    record("a second compaction finds nothing left to drop", Number(again.rows_archived) === 0, `${again.rows_archived} dropped`);

    // A comes back.
    A.online = true;
    await A.sync();
    await A.sync();
    await B.sync();

    const history = await db.query(
      `select user_id,event_id,kind,item_key,value,client_at,device,received_at from progress_events where user_id=$1
       union all
       select user_id,event_id,kind,item_key,value,client_at,device,received_at from progress_events_archive where user_id=$1`, [uid]);
    const expected = fold({}, history.rows.map((r) => ({
      id: r.event_id, kind: r.kind, key: r.item_key, value: r.value,
      at: r.client_at.toISOString(), device: r.device, received_at: r.received_at.toISOString(),
    })), (s) => s);

    record("both devices converge on the same state", deepEqual(A.state, B.state),
      deepEqual(A.state, B.state) ? "" : `A=${JSON.stringify(A.state).slice(0, 300)} B=${JSON.stringify(B.state).slice(0, 300)}`);
    record("the converged state is the fold of the whole history", deepEqual(A.state, expected));
    record("nothing A did is lost where A was newer",
      A.state.track.L1 && A.state.track.L1.studied && A.state.notes.L1 === "A note");
    record("B's newer week was not overwritten by A's stale entries",
      A.state.notes.L2 === "B day 7" && B.state.notes.L2 === "B day 7");
    record("A's offline misses were not resurrected over B's count",
      A.state.misses.q7 === 10 && B.state.misses.q7 === 10, `misses=${A.state.misses.q7}`);
    record("B's answers survived", Object.keys(B.state.answers).length === 7 && Object.keys(A.state.answers).length === 7);
    record("the archive can put the log back",
      (await server.as(uid, "select public.restore_progress_events($1) n", [uid]))[0].n > 0);
    const restoredCount = (await db.query("select count(*)::int n from progress_events")).rows[0].n;
    record("restored log folds to the same state", await (async () => {
      const rows = (await db.query("select * from progress_events where user_id=$1", [uid])).rows;
      const s = fold({}, rows.map((r) => ({
        id: r.event_id, kind: r.kind, key: r.item_key, value: r.value,
        at: r.client_at.toISOString(), device: r.device, received_at: r.received_at.toISOString(),
      })), (x) => x);
      return deepEqual(s, expected);
    })(), `${restoredCount} rows back`);
  }

  // 2. a fresh device after compaction sees the same state as before it
  {
    let checked = 0, failed = 0;
    for (let seed = 1; seed <= 40; seed += 1) {
      const rand = rng(seed);
      const uid = newUser();
      await db.query("insert into auth.users (id) values ($1)", [uid]);
      await db.query("insert into profiles (user_id) values ($1)", [uid]);
      const events = randomHistory(rand, 60);
      // arrival order is not the client order: shuffle so received_at disagrees with client_at
      const shuffled = [...events].sort(() => rand() - 0.5);
      for (const e of shuffled) await server.push(uid, [e]);

      const foldAll = async () => {
        const rows = (await db.query("select * from progress_events where user_id=$1", [uid])).rows;
        return fold({}, rows.map((r) => ({
          id: r.event_id, kind: r.kind, key: r.item_key, value: r.value,
          at: r.client_at.toISOString(), device: r.device, received_at: r.received_at.toISOString(),
        })), (x) => x);
      };
      const beforeState = await foldAll();
      await server.as(uid, "select public.compact_progress_events(false,$1)", [uid]);
      const afterState = await foldAll();
      checked += 1;
      if (!deepEqual(beforeState, afterState)) {
        failed += 1;
        console.log(`  seed ${seed}: state changed\n   before ${JSON.stringify(sortKeys(beforeState)).slice(0, 400)}\n   after  ${JSON.stringify(sortKeys(afterState)).slice(0, 400)}`);
      }
    }
    record("40 random histories fold identically before and after compaction", failed === 0, `${checked} checked`);
  }

  // 3. a device whose cursor sits in the middle of the log still lands on the same state
  {
    let bad = 0;
    for (let seed = 100; seed < 120; seed += 1) {
      const rand = rng(seed);
      const uid = newUser();
      await db.query("insert into auth.users (id) values ($1)", [uid]);
      await db.query("insert into profiles (user_id) values ($1)", [uid]);
      const events = randomHistory(rand, 40);
      for (const e of events) await server.push(uid, [e]);
      const D = new Device("phone", server, fold, uid);
      // pull only part of the way, then compaction happens, then finish
      D.cursor = null;
      const firstPage = await server.pull(uid, null, 7);
      D.state = fold({}, firstPage, (s) => s);
      D.cursor = { at: firstPage[firstPage.length - 1].received_at, id: firstPage[firstPage.length - 1].id };
      await server.as(uid, "select public.compact_progress_events(false,$1)", [uid]);
      await D.sync();
      const fresh = new Device("tablet", server, fold, uid);
      await fresh.firstSync();
      if (!deepEqual(D.state, fresh.state)) bad += 1;
    }
    record("a half-pulled device still converges with a fresh one", bad === 0, `${20 - bad}/20`);
  }

  // 4. nothing to do is not an error
  {
    const uid = newUser();
    await db.query("insert into auth.users (id) values ($1)", [uid]);
    const r = (await server.as(uid, "select * from public.compact_progress_events(false,$1)", [uid]))[0];
    record("an account with no events compacts cleanly", Number(r.rows_archived) === 0 && Number(r.rows_before) === 0);
  }

  const failures = results.filter((r) => !r.ok);
  console.log(`\n${results.length - failures.length}/${results.length} checks passed`);
  await db.close();
  process.exit(failures.length ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
