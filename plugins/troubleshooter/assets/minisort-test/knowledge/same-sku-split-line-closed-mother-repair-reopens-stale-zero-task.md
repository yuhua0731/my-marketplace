# Same-SKU Split-Line Closed Mother Rejoins And New Mother Becomes Zero

status: runtime diagnostic knowledge

runtime_area: `omnisort.minisort_test.same_sku_split_line_closed_mother_repair_reopens_stale_zero_task`

## Symptoms

Use this branch when:

- two stations share one SKU in split-line or multi-piece delivery;
- the original mother faults and explicitly closes its task;
- the child finishes or approaches its current JOB boundary and is expected to
  become the new mother;
- the repaired original mother unexpectedly re-enters a split popup or old
  task, especially without a visible new scan/admission;
- the new-mother projection becomes zero or the two station projections
  diverge.

Do not merge this with a still-active final-delivery exception. An active task
may legitimately reopen a popup; a task generation already committed as
closed must not be resurrected.

## Evidence Boundary

A representative reviewed UI sequence directly showed:

- one station presenting a same-SKU split popup, then a packaging-height fault
  and a closed-system page;
- the peer station later presenting a split popup;
- after recovery/notification activity, both split popups coexisting;
- one station ending at available/current/remaining `0/0/0`, while the peer
  showed available `98` and a next-delivery quantity `5` prompt.

That sequence confirms the fault/close/recovery boundary and divergent UI
projection. It does not prove backend mother/child roles, absence of a
sub-second scan, old-task resurrection, the callback that reopened a popup, or
the exact repair. Treat those as claims or hypotheses until correlated logs
and state are available.

## Evidence Needed

Freeze one incident timeline before refresh or manual recovery:

- operation ID, SKU/product identity and effective build/config;
- split generation and cache/publication version;
- task ID, lifecycle (`active`, `faulted`, `close_requested`, `closed`) and
  close commit time;
- station ID, role (`mother`/`child`) and role epoch before and after promotion;
- current JOB owner and highest unstarted JOB;
- scan input, admission result and new-child binding;
- fault, recovery, final-delivery and popup callback/event IDs;
- authoritative quantity vector and each station's API/UI projection version.

Preserve close intent and close commit separately. A dismissed popup, UI
refresh, screen transition or operator statement is not proof that backend
close committed.

## Logs And Files To Inspect

- Close-task request, commit, retry and terminal-state logs.
- Child current-JOB completion and child-to-mother promotion transaction.
- Repaired-station scan/admission and new-child binding.
- Final-delivery exception and popup-reopen callback guards.
- Cache build/commit/publication and station projection payloads.
- Delayed, duplicate and replayed event IDs with generation checks.
- DB/Redis rows for task lifecycle, station role epoch and JOB ownership.
- Source diff, effective build/config/deployment identity and exact post-change
  replay.
- UI recording for chronology only; it cannot prove authoritative ownership.

## Fault Tree

1. **Closed task resurrected**
   - A recovery or popup callback changes a committed `closed` generation back
     to an active presentation.
2. **Old generation accepted**
   - A delayed callback, cache value or UI publication from the old split
     generation passes after role promotion.
3. **Partial role promotion**
   - Old-mother removal, child promotion, JOB transfer and projections are
     committed or published from different versions.
4. **Invalid rejoin admission**
   - The repaired old mother is bound to the new split without an explicit
     scan/admission and new-child role epoch.
5. **Wrong branch gate**
   - The guard for an active last-delivery exception ignores task lifecycle
     and runs for a closed-task role transition.
6. **Projection-only defect**
   - Authoritative task/role state is correct but one station renders a stale
     or mixed-version quantity projection.

## Likely Causes

- An old-generation final-delivery or recovery callback passes an incomplete
  active-task guard after close.
- Child promotion and old-mother removal commit or publish from different
  role/cache versions.
- The repaired station is rebound without current-generation admission.
- Backend ownership is correct but one station keeps a stale popup projection.

These remain branches until task lifecycle, generation, role, admission and
callback evidence confirms one of them.

## State And Role Invariants

For every transition, correlate this identity tuple:

```text
operation_id
split_generation
task_id + task_lifecycle
site_id
role + role_epoch
SKU/product identity
JOB owner
cache/publication version
event/callback ID
```

Required invariants:

- `closed` is terminal for one task generation;
- exactly one active mother exists per split generation;
- each JOB has one owner;
- promotion creates or commits the current role epoch before publication;
- a repaired old mother joins only through explicit admission into the current
  generation as child;
- old-generation callbacks are rejected or reconciled idempotently;
- both station projections derive from one committed version.

## Diagnostic Procedure

1. Confirm from authoritative logs whether close committed and record the old
   task generation.
2. Align child JOB completion, promotion, new-mother assignment and projection
   publication.
3. Find every recovery/final-delivery/popup callback after close. Compare its
   task ID, split generation and role epoch with the current state.
4. Prove whether a scan/admission occurred before the repaired station joined.
   Do not infer this solely from a visible scan list.
5. Compare DB/cache ownership with both API payloads and both UI projections
   from the same version.
6. Replay delayed and duplicate old callbacks. They must produce a no-op or
   explicit reconcile result.
7. If backend state is correct, isolate frontend cache and popup projection;
   otherwise repair the first invalid lifecycle or role transition.

## Repair Guard

Separate the two flows explicitly:

```text
active task
+ current-generation ownership
+ valid final-delivery exception
=> popup reopen may be allowed

closed old-mother task
+ child promotion
+ repaired station rejoin
=> old task must remain closed;
   require new scan/admission and new-child binding
```

Safe implementation properties:

- guard popup reopen by task lifecycle, split generation and role epoch;
- treat stale callbacks as idempotent no-op/reconcile;
- commit old-mother removal, child promotion, JOB transfer and new projections
  atomically or behind one version gate;
- create the repaired station's child binding only after explicit admission;
- never fix this by suppressing every recovery popup, because the active-task
  branch remains valid.

## Acceptance Matrix

- active final-delivery exception where reopen is valid;
- explicit old-mother close followed by child promotion;
- old mother repairs before and after the child JOB boundary;
- repaired station scans, does not scan, scans a different SKU and repeats a
  scan;
- delayed, duplicate and out-of-order callbacks from the old generation;
- cache refresh, retry, restart and reconnect;
- both stations faulted;
- zero, one and multiple remaining JOBs;
- same SKU and different SKU;
- before/after DB/cache role state, API payloads and both UI projections;
- exactly one mother, unique JOB ownership, no closed-task resurrection and
  one current generation across repeated post-change runs.

## Exclusion Checks

- Do not diagnose scanner hardware first merely because the source says
  "without scanning"; prove admission and generation binding.
- Do not choose lift-parcel double-count without stable parcel-set overlap.
- Do not choose duplicate add-barcode without repeated operation requests and
  duplicate mutation.
- Do not choose LockMission/order-group miss without its lookup failure and
  mission timeline.
- Keep child last-parcel lift recovery and lift-route/feeder metadata reorder
  as separate branches.
- Do not treat popup appearance, zero fields, a route hit or source prose as
  proof of backend task resurrection.
- Do not call the repair verified without a diff, deployed identity and exact
  replay.

## Confirmed Examples

- A reviewed UI sequence showed one station fault and reach a closed-system
  page, then later showed both split popups with one station at `0/0/0` and
  the peer at available `98` plus next quantity `5`. This confirms the
  divergent projection after the fault/close/recovery boundary.

## Unresolved Examples

- When only that UI sequence and a source statement about no-scan old-task
  reentry are available, backend mother/child roles, close commit, scan
  admission, stale callback identity, exact root cause and repair remain
  unresolved.

## Evidence Boundary In Answers

State separately:

- what the UI directly showed;
- which station roles and no-scan behavior were source/operator claims;
- whether close commit, role epoch and split generation were captured;
- whether a stale callback or mixed projection was measured;
- which alternate branches remain open;
- whether the exact post-fix replay passed.

## Specialist Routing

- `scheduler-traffic`: task lifecycle, role ownership, JOB transfer,
  generation/callback gates and atomic publication.
- `embedded-software`: state-machine implementation, idempotency, cache/API
  versioning and regression tests.
- `vision-media`: UI chronology and projection-only evidence boundaries.
