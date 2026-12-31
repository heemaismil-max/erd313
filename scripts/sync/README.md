# Sync-log compaction

The site keeps a log of progress changes so two devices signed into one account
converge. The log is append-only and grows with every change, so it is compacted to
one row per (kind, item_key) — the snapshot — with the entries the snapshot accounts
for moved to `progress_events_archive`.

- `compact_progress_events.sql` — the archive table, the compaction function, the
  restore function and the archive purge. This is the file that runs on the database.
- `test_sync_compaction.mjs` — the proof. It runs the real SQL against an in-process
  Postgres (PGlite) and folds the result with the app's own fold function, taken from
  the built chunk, so it tests the code students actually run rather than a copy of it.

## Why it is safe

The client sorts every event by (client_at at millisecond precision, event_id) and
applies them in that order. Every kind is last-write-wins in that order except two:
`misses` keeps the highest count and `cert` keeps the earliest date. Compaction keeps
exactly the rows that still decide each key's value under that rule, so a device that
folds the compacted log lands where it would have landed on the full log.

Nothing is re-stamped and no row is invented: a surviving row keeps its `event_id` and
its `received_at`, so a device's (received_at, event_id) cursor still points where it
pointed and no device can skip a row it has never seen. A device that was offline
pulls the survivors and the newer rows, folds them by `client_at`, and lands on the
newest value — its own stale entries lose, as they would have without compaction.

Dropped rows are copied to `progress_events_archive` first, in the same statement, and
`restore_progress_events(user_id)` puts them back with a fresh `received_at` so every
device picks them up again.

## The undo window

The archive is kept for 30 days and then purged weekly by
`purge_progress_events_archive('30 days')`. That number is one argument in one cron
job: `cron.unschedule('erd313-purge-sync-archive')` stops the purge, and the interval
is the default of the function. Shortening it shortens how long a wrong compaction can
be undone; lengthening it keeps more of each student's history in the database.

Compaction itself runs daily at 03:25 UTC (`erd313-compact-progress-events`). Stop it
with `select cron.unschedule('erd313-compact-progress-events');`.

## The cursor order fix

`push_events.sql` is the deployed `push_events`, and it holds a per-account lock while
it inserts. Without it a push that started early and committed late left a row below a
cursor another device had already been handed, and that device never pulled it. See
`cursor-order.md` for the design, the alternatives and what it means for a device on
an old client (nothing: the fix is entirely server-side).

`test_cursor_order.mjs` runs the same scenario against the old body and the new one and
asserts the old one loses the row and the new one does not.

## Running it

    python3 -c "import subprocess" # nothing; the SQL is applied through the dashboard
    select public.compact_progress_events(true);   -- dry run: counts only
    select public.compact_progress_events(false);  -- archive and drop

    npm install @electric-sql/pglite
    node scripts/sync/test_sync_compaction.mjs   # 15 checks
    node scripts/sync/test_cursor_order.mjs      # 11 checks
