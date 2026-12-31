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

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { PGlite } from "@electric-sql/pglite";
import {
  AUTH, SCHEMA, PUSH_FIXED, PULL, Server, Device, loadAppFold,
  newUser, uuid, iso, rng, randomHistory, deepEqual, sortKeys, diffKeys, here,
} from "./harness.mjs";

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
  await db.exec(PUSH_FIXED);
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
