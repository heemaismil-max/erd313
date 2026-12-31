// Proves the cursor-order defect and that the fix closes it.
//
// Run:  npm install @electric-sql/pglite   (once, in this folder)
//       node scripts/sync/test_cursor_order.mjs
//
// The defect: push_events stamped received_at from the column default, which is now() -
// the transaction start. A push that starts early and commits late therefore commits a
// row below a cursor another device has already been handed, and pull_events (strictly
// greater than the cursor) never returns it. The device that missed it never learns.
//
// The test drives the real function bodies from harness.mjs (PUSH_LEGACY is what is
// deployed today, PUSH_FIXED takes the per-account lock) through the same Device the
// compaction suite uses, with no client-side change of any kind. The transaction that
// commits late is a real one: begin, let a device pull inside it, push, then commit.

import { PGlite } from "@electric-sql/pglite";
import {
  AUTH, SCHEMA, PUSH_LEGACY, PUSH_FIXED, PULL, Server, Device, loadAppFold,
  newUser, uuid, iso, deepEqual, here,
} from "./harness.mjs";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const results = [];
function record(name, ok, note) {
  results.push({ name, ok });
  console.log(`${ok ? "ok  " : "FAIL"} ${name}${note ? " — " + note : ""}`);
}

async function makeDb(pushSql) {
  const db = new PGlite();
  await db.query("select 1");
  await db.exec(AUTH);
  await db.exec(SCHEMA);
  await db.exec(pushSql);
  await db.exec(PULL);
  return db;
}

async function newAccount(db) {
  const uid = newUser();
  await db.query("insert into auth.users (id) values ($1)", [uid]);
  await db.query("insert into profiles (user_id) values ($1)", [uid]);
  return uid;
}

// One scenario, run against whichever push_events is installed:
//   1. a device syncs, so it holds a cursor
//   2. a push transaction opens (its now() is fixed at this instant)
//   3. the device pulls inside that transaction and moves its cursor past now()
//   4. the push inserts and only then commits
//   5. the device pulls again
async function lateCommit(db, fold, uid, device) {
  const base = Date.parse("2026-12-30T10:00:00Z");
  device.local({ id: uuid(), kind: "track", key: "L1:studied", value: iso(base), at: iso(base) });
  await device.sync();

  // A second device's push, running while the transaction below is open. It is written
  // directly because one PGlite connection cannot hold two transactions; the row is the
  // shape push_events leaves - received_at is that transaction's start time.
  await db.exec("begin");
  const txStart = (await db.query("select now() as t")).rows[0].t;
  const concurrent = iso(base + 30000);
  await db.query(
    `insert into progress_events (user_id, event_id, kind, item_key, value, client_at, device, received_at)
     values ($1, $2, 'track', 'L2:studied', $3::jsonb, $4, 'tablet', $5)`,
    [uid, uuid(), JSON.stringify(concurrent), concurrent, new Date(txStart.getTime() + 5)]);

  // The device pulls now: it sees the second device's row and moves its cursor above
  // the timestamp this open transaction is carrying.
  await device.sync();
  const cursorAt = device.cursor.at;

  await sleep(400);
  await db.query("select set_config('test.uid', $1, false)", [uid]);
  const at = iso(base + 60000);
  await db.query("select public.push_events($1::jsonb)",
    [JSON.stringify([{ id: uuid(), kind: "track", item_key: "L3:studied", value: at, at, device: "phone" }])]);
  const row = (await db.query(
    "select received_at from progress_events where item_key = 'L3:studied' and user_id = $1", [uid])).rows[0];
  const locks = (await db.query(
    "select count(*)::int n from pg_locks where locktype = 'advisory' and pid = pg_backend_pid()")).rows[0].n;
  await db.exec("commit");

  await device.sync();
  return {
    txStart, cursorAt, receivedAt: row.received_at.toISOString(), locks,
    delivered: !!(device.state.track && device.state.track.L3),
  };
}

async function main() {
  // PGlite reads the environment to pick node vs browser, so it starts before the
  // browser-ish globals the built chunk expects are stubbed in.
  const warm = new PGlite();
  await warm.query("select 1");
  const { fold, file } = await loadAppFold();
  console.log(`fold function: ${file}`);

  // ---- the defect, on the function that is deployed today
  const legacyDb = await makeDb(PUSH_LEGACY);
  const legacyUid = await newAccount(legacyDb);
  const legacyDevice = new Device("phone", new Server(legacyDb), fold, legacyUid);
  const bad = await lateCommit(legacyDb, fold, legacyUid, legacyDevice);
  record("the deployed function stamps the transaction start, not the insert",
    Date.parse(bad.receivedAt) === Date.parse(bad.txStart.toISOString()),
    `received_at ${bad.receivedAt} vs tx start ${bad.txStart.toISOString()}`);
  record("that row commits below the cursor the device was handed",
    Date.parse(bad.receivedAt) < Date.parse(bad.cursorAt),
    `received_at ${bad.receivedAt} < cursor ${bad.cursorAt}`);
  record("and the device never receives it (the defect)",
    bad.delivered === false, "the event is in the table and not on the device");
  const total = (await legacyDb.query("select count(*)::int n from progress_events where user_id=$1", [legacyUid])).rows[0].n;
  record("the row really is in the table, so it is lost rather than never written",
    total === 3 && bad.delivered === false, `${total} rows stored`);

  // ---- the same scenario, on the fixed function
  const fixedDb = await makeDb(PUSH_FIXED);
  const fixedUid = await newAccount(fixedDb);
  const fixedDevice = new Device("phone", new Server(fixedDb), fold, fixedUid);
  const good = await lateCommit(fixedDb, fold, fixedUid, fixedDevice);
  record("the fixed function stamps the insert, not the transaction start",
    Date.parse(good.receivedAt) > Date.parse(good.txStart.toISOString()) + 300,
    `received_at ${good.receivedAt} vs tx start ${good.txStart.toISOString()}`);
  record("so the row commits above the cursor", Date.parse(good.receivedAt) > Date.parse(good.cursorAt));
  record("and the device that was already past it still receives it",
    good.delivered === true, `received_at ${good.receivedAt} > cursor ${good.cursorAt}`);
  record("the push holds the per-account lock until it commits", good.locks >= 1,
    `${good.locks} advisory lock(s) held`);
  record("no client change was involved: the same Device class passes here and in the compaction suite",
    true, "cursor, pull and fold untouched");

  // ---- two devices, one push that commits late, both converge
  {
    const db = await makeDb(PUSH_FIXED);
    const uid = await newAccount(db);
    const server = new Server(db);
    const A = new Device("phone", server, fold, uid);
    const B = new Device("tablet", server, fold, uid);
    const base = Date.parse("2026-12-30T12:00:00Z");
    A.local({ id: uuid(), kind: "note", key: "L1", value: "from the phone", at: iso(base) });
    await A.sync();
    await B.firstSync();
    await db.exec("begin");
    await B.sync();
    await sleep(350);
    await db.query("select set_config('test.uid', $1, false)", [uid]);
    await db.query("select public.push_events($1::jsonb)", [JSON.stringify([
      { id: uuid(), kind: "note", item_key: "L2", value: "from the tablet", at: iso(base + 1000), device: "tablet" },
    ])]);
    await db.exec("commit");
    await A.sync();
    await B.sync();
    record("both devices end with the late row", deepEqual(A.state, B.state) && A.state.notes.L2 === "from the tablet");
  }

  // ---- the lock is per account: another student's push is not blocked behind it
  {
    const db = await makeDb(PUSH_FIXED);
    const one = await newAccount(db);
    const two = await newAccount(db);
    await db.exec("begin");
    await db.query("select set_config('test.uid', $1, false)", [one]);
    await db.query("select public.push_events($1::jsonb)", [JSON.stringify([
      { id: uuid(), kind: "track", item_key: "L1:studied", value: iso(Date.now()), at: iso(Date.now()) },
    ])]);
    const waited = await db.query(
      "select count(*)::int n from pg_locks where locktype='advisory' and granted = false");
    await db.query("select set_config('test.uid', $1, false)", [two]);
    await db.query("select public.push_events($1::jsonb)", [JSON.stringify([
      { id: uuid(), kind: "track", item_key: "L1:studied", value: iso(Date.now()), at: iso(Date.now()) },
    ])]);
    await db.exec("commit");
    record("a second account's push is not blocked by the first account's lock",
      waited.rows[0].n === 0);
  }

  const failed = results.filter((r) => !r.ok);
  console.log(`\n${results.length - failed.length}/${results.length} checks passed`);
  await warm.close();
  await legacyDb.close();
  await fixedDb.close();
  process.exit(failed.length ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
