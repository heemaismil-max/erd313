# A device must not be able to miss a row because of commit order

## The defect

A device's cursor is the (received_at, event_id) of the last row it pulled, and
`pull_events` returns rows strictly greater than that pair. `received_at` defaults to
`now()`, which in Postgres is the **transaction start time**, not the moment of the
insert.

So two pushes that overlap can commit in the opposite order to the timestamps they
carry:

    push A starts at 10:00:00.9        (its now() is 10:00:00.9)
    push B starts at 10:00:01.0
    push B commits at 10:00:01.1       (received_at 10:00:01.0)
    a device pulls, sees B, cursor = 10:00:01.0
    push A commits at 10:00:01.2       (received_at 10:00:00.9)  <- below the cursor
    the device pulls again and gets nothing. A's row is never delivered to it.

The student on the other device sees progress that the phone never gets, and nothing
in the app reports it. Reproduced in the harness: two rows in the table, a cursor
between them, and the device pulls zero of them.

## The fix: one push at a time per account, timestamp taken inside the lock

`push_events` takes `pg_advisory_xact_lock(hashtextextended(uid::text, 0))` before it
inserts, and writes `received_at = clock_timestamp()` explicitly instead of relying on
the column default.

The lock is transaction-scoped, so it is held from the start of the push until that
push commits. That makes insert order equal to commit order for one account: no other
push for the same account can be between this insert and this commit, so the timestamp
written is above anything a reader could already have seen. A reader either sees the
row, or its cursor is below the row and it pulls it next time. There is no third case.

Cost: pushes for one account serialise. A student has a phone and a tablet, not a
fleet; a push is one small batch. Accounts do not contend with each other.

`restore_progress_events` takes the same lock, because it also writes rows with a
fresh `received_at`.

## The alternatives, and why they lost

**Overlap the cursor on the client (pull from `since_at - 30s`).** Small, and the fold
is idempotent so re-pulling is harmless. Rejected because it only helps a device that
has updated: a phone still on the old build keeps losing rows, and the gap stays open
for exactly the people least likely to notice. The window is also a guess — a
transaction longer than 30 seconds breaks it again — and it re-pulls rows on every
sync for ever.

**A per-user sequence column as the cursor.** Allocating from a sequence still happens
before commit, so a lower number can commit after a higher one; the same gap in a new
column. Fixing that needs the same lock anyway, and then it costs a schema change, a
backfill, a new index and a cursor the old clients do not send.

**Pull with `>=` and dedupe.** Does not help: the row is below the cursor, not equal
to it.

## What happens to a device on the old client

Nothing needs to change on the client. The cursor protocol, the RPC shapes and the
response fields are untouched; the fix is entirely in what the server writes and when.
A phone on the oldest build the site ever shipped is protected as soon as the function
is replaced, because the ordering is assigned by the database.

Rows that a device already skipped before this fix stay skipped — they are below its
cursor and no client will ask for them again. On this database that is not reachable
today: one account, ten rows, no duplicated keys, so no device can have skipped one.

## Status, 31 Dec 2026 15:10 UTC

Deployed to the live project. `pg_get_functiondef` reads back with the lock and
`clock_timestamp()`, `push_events` is still executable by `authenticated` (it must be,
or no student could save), and `restore_progress_events` carries the same lock.

Verified two ways. In PGlite, `test_cursor_order.mjs` drives the old body and the new
one through the same scenario and through the same device code the compaction suite
uses: the old body commits the row below the cursor and the device never receives it,
the new body commits above the cursor and the device does. Against the live database,
a rolled-back push for an account that does not exist reached the insert (the foreign
key error quotes the new statement, with `clock_timestamp()` in it) and wrote nothing.

Nothing was run against real progress. The next scheduled compaction is the first one
that will touch it, and the dry run before this change read 33 rows over 31 keys, so it
will archive 2.
