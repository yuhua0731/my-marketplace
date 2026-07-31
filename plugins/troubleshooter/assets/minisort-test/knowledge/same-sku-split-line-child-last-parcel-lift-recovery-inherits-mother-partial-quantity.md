# Same-SKU Split-Line Last-Parcel Lift Recovery Changes JOB Quantity

status: runtime diagnostic knowledge

runtime_area:
`omnisort.minisort_test.same_sku_split_line_child_last_parcel_lift_recovery_inherits_mother_partial_quantity`

## Symptoms

Use this branch when:

- two stations sort one SKU in split-line or multi-piece mode;
- the faulted station is reported as the child and the affected parcel is
  reported as the last parcel of its current JOB;
- a lift or transfer fault occurs, such as an upper-segment light-curtain
  trigger while the lift is moving;
- after recovery, the faulted station closes/advances unexpectedly or receives
  a new delivery quantity instead of resuming the interrupted JOB;
- the new visible quantity matches or resembles the peer station's current
  quantity.

Keep the station roles and JOB ownership evidence-bound. A quantity match is a
high-value correlation, not proof that backend ownership transferred.

## Evidence Boundary

A representative reviewed UI sequence directly showed:

- one station at available/current/remaining `3/3/1`, while its peer showed
  current/remaining `6/6`;
- the first station reporting a lift-moving upper-segment light-curtain fault;
- after recovery, that station changing through `6/0/0`;
- a quantity-change prompt announcing next quantity `6`;
- after acknowledgement, that station at `6/6/1`, while the peer remained at
  current/remaining `6/6`.

This confirms a recovery-time quantity/projection transition and visible
equality with the peer. It does not prove which station was authoritative
mother/child, whether the abnormal parcel was the last parcel, whether the JOB
closed, whether ownership was rebound, or which backend event caused the
transition. Preserve those as source claims or hypotheses until incident-linked
state is available.

## Evidence Needed

Freeze one incident timeline before refresh or manual correction:

- `operation_id`, SKU/product identity, effective build and configuration;
- `split_generation`, cache version and projection/publication version;
- `task_id`, task lifecycle and close/advance commit time;
- `job_id`, JOB owner, expected parcel count and terminal parcel count;
- `parcel_id`, physical location and disposition
  (`pending`, `in_transfer`, `abnormal`, `delivered`, `failed`,
  `quarantined`, `reassigned`);
- `site_id`, station role and `role_epoch`;
- exception, recovery acknowledgement, final-parcel and callback/event IDs;
- quantity inputs, authoritative quantity vector, peer projection and faulted
  station projection from the same committed version.

Do not collapse equipment recovery, parcel terminalization, JOB completion and
UI refresh into one event.

## Logs And Files To Inspect

- Lift/controller events around sensor trigger, transfer state and recovery.
- Parcel ownership/disposition transitions before and after recovery.
- JOB close/advance request, guard, commit and retry logs.
- Recovery/final-parcel callbacks with task, JOB, parcel, generation and role
  identities.
- Reassignment and split-line quantity-calculation inputs.
- DB/Redis/cache rows for task lifecycle, JOB owner, parcel owner and quantity
  vector.
- Both station API payloads and UI projections with publication versions.
- Delayed, duplicate and out-of-order callback replay.
- Source diff, effective build/deployment identity and exact post-change
  replay.
- UI recording for chronology only; it cannot prove authoritative ownership.

## Fault Tree

1. **Abnormal parcel marked terminal too early**
   - Recovery clears equipment state and incorrectly marks the last parcel
     delivered, removed or complete.
2. **Current JOB closes or advances prematurely**
   - A completion guard ignores the parcel's unresolved abnormal disposition.
3. **Wrong ownership/context rebound**
   - The recovered station binds to a peer JOB, next JOB, or wrong role/split
     generation before its interrupted JOB is reconciled.
4. **Stale or duplicate callback accepted**
   - A delayed recovery/final-parcel callback passes after lifecycle,
     ownership or generation changes.
5. **Non-atomic commit/publication**
   - Parcel disposition, JOB lifecycle, ownership, quantities, cache and the
     two station projections use different versions.
6. **Projection-only defect**
   - Authoritative parcel/JOB ownership is correct but one station renders
     stale or mixed-version data.
7. **Role or last-parcel attribution is wrong**
   - The operator/source label does not map cleanly to the visible panels, or
     the affected parcel was not actually the current JOB's last parcel.

## Likely Causes

Prioritize an unresolved abnormal parcel being treated as terminal, followed
by premature JOB close/advance, wrong ownership rebinding, stale callback
acceptance and mixed-version publication. Keep a projection-only defect open
until authoritative ownership and quantity state are compared.

## Ownership And Lifecycle Invariants

Correlate this tuple for every transition:

```text
operation_id
split_generation
task_id + task_lifecycle
job_id + job_owner
parcel_id + parcel_disposition
site_id
role + role_epoch
exception_id + recovery_id + callback_id
authoritative quantity vector
cache/publication/projection version
```

Required invariants:

- an equipment exception clearing does not make an abnormal parcel terminal;
- a JOB closes or advances only when all owned parcels have terminal
  dispositions in one committed version;
- each parcel and JOB has one owner;
- the interrupted JOB owner survives recovery unless reassignment is explicit,
  versioned and committed;
- quantity is conserved across mother, child, pending, abnormal, completed,
  quarantined and reassigned states;
- stale and duplicate callbacks converge idempotently;
- both station projections derive from one committed ownership/quantity
  version.

## Diagnostic Procedure

1. Confirm same-SKU split-line mode, station identities and whether the
   affected parcel is actually the current JOB's last parcel.
2. Align fault detection, physical parcel location, recovery acknowledgement
   and parcel disposition.
3. Inspect the JOB close/advance guard. Prove which terminal parcel set it
   evaluated and which version committed.
4. Compare JOB/parcel ownership before and after recovery. If reassigned,
   require an explicit transaction and audit record.
5. Trace every recovery and final-parcel callback. Reject mismatched task,
   JOB, parcel, split generation or role epoch.
6. Recompute the authoritative quantity vector from stable parcel identities,
   then compare both API payloads and UI projections from the same version.
7. If authoritative ownership and quantities are correct, isolate stale
   frontend/cache projection. Otherwise repair the first invalid disposition,
   close, advance or rebind transition.

## Repair Guard

```text
equipment recovered
+ parcel still abnormal/pending
=> retain parcel owner and interrupted JOB;
   do not close/advance;
   publish recoverable state

equipment recovered
+ parcel has explicit terminal disposition
+ all JOB parcels terminal in the same version
=> JOB close/advance may commit

explicit reassignment
+ current identities and version match
=> atomically change parcel/JOB owner and quantities;
   publish both station projections from that version
```

Safe implementation properties:

- separate equipment recovery from parcel and JOB completion;
- make recovery/final-parcel handlers idempotent;
- compare the full identity tuple before mutation;
- commit disposition, lifecycle, ownership, quantity and projections
  atomically or behind one version gate;
- never "fix" the issue by suppressing all JOB advancement or all recovery
  prompts, because normal completion and valid recovery paths must remain.

## Acceptance Matrix

- fault on the first, middle and last parcel of a JOB;
- fault before and after physical lift transfer;
- recovery before and after the peer JOB or quantity changes;
- delayed, duplicate and out-of-order recovery/final-parcel callbacks;
- retry, cache refresh, restart and reconnect;
- same SKU and different SKU;
- normal delivery, explicit failure, quarantine and reassignment;
- one and multiple remaining JOBs;
- both station roles and role handoff boundaries;
- before/after DB/cache ownership, API payloads and both UI projections;
- exactly one parcel owner, exactly one JOB owner, no premature close/advance,
  conserved quantity and one current projection version across repeated runs.

## Exclusion Checks

- Do not equate normal JOB completion with last-parcel fault recovery.
- Keep explicit old-mother close/repair/rejoin and role promotion as a separate
  branch.
- Do not choose lift-parcel double-count without stable parcel-ID overlap
  across feeder, lift and robot sets.
- Do not choose duplicate `add-barcode` without repeated requests and duplicate
  mutation.
- Do not choose LockMission/order-group miss without its lookup failure and
  mission timeline.
- Do not choose lift-route reorder/feeder metadata drift without destination
  reorder and unsynchronized order/track metadata.
- Do not diagnose scanner/RFID first when the observed boundary is lift
  recovery.
- Do not call peer-JOB inheritance proven because two visible quantities match.
- Do not call a repair verified without a diff, deployed identity and exact
  post-fix replay.

## Confirmed Examples

A faulted station changed from `3/3/1` through `6/0/0` to a next-quantity `6`
prompt and then `6/6/1`, while the peer remained at current/remaining `6/6`.
This confirms the projection transition after the lift-recovery boundary.

## Unresolved Examples

When only that UI sequence and source statements about child role, last parcel,
task close and peer-JOB inheritance are available, backend ownership, parcel
disposition, close/advance mechanism, exact root cause and repair remain
unresolved.

## Evidence Boundary In Answers

State separately:

- what the UI directly showed before and after recovery;
- which mother/child, last-parcel, task-close and inheritance facts are source
  claims;
- whether parcel disposition, JOB owner and lifecycle commit were captured;
- whether a stale callback, wrong generation or mixed projection was measured;
- which alternate branches remain open;
- whether the exact deployed post-fix replay passed.

## Specialist Routing

- `scheduler-traffic`: task/JOB lifecycle, parcel and JOB ownership,
  split/role generation, reassignment, quantity conservation and atomic
  publication.
- `embedded-software`: recovery/final-parcel state-machine guards,
  idempotency, cache/API versioning and regression tests.
- `vision-media`: UI chronology and projection-only evidence boundaries.
