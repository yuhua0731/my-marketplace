# Same-SKU Split-Line Child Quantity Becomes Zero At Mother Completion

status: runtime diagnostic knowledge

runtime_area: `omnisort.minisort_test.same_sku_split_line_lift_parcel_double_count_zero_child_task`

## Symptoms

Use this branch when:

- two stations are sharing one SKU in split-line or multi-piece delivery;
- the child has inherited a later JOB and its popup is already open;
- the mother completes its current JOB and closes normally;
- the child popup remains but available quantity, current quantity, or
  remaining count unexpectedly becomes zero;
- a lift/feeder/robot handoff or in-transit quantity calculation is involved.

The UI zero is a projection, not proof that the parcel, task, or backend
allocation is absent.

## Evidence Needed

Freeze one incident snapshot before refresh or recovery:

- operation ID, split generation, cache version, SKU, mother site, child site;
- total eligible quantity and completed quantity;
- stable parcel IDs in feeder, lift, robot/shuttle, abnormal/quarantine, and
  completed states;
- mother and child JOB ownership and remaining quantities;
- source event ID, callback/retry ID, commit version, publication version, and
  UI projection version;
- effective build/config identity.

Print each set and every intersection. Aggregate counts alone cannot prove
which physical parcel was counted twice.

## Logs And Files To Inspect

- Split-line cache calculation inputs and output for one operation/generation.
- Feeder, lift, robot/shuttle, completed, abnormal, mother, and child
  stable-identity ledgers.
- Mother-completion and child-inheritance event/transaction logs.
- Cache commit and publication versions plus API/UI projection payloads.
- Query/code paths defining bucket membership and de-duplication keys.
- Effective build/config identity, change diff, and exact post-change replay.
- UI recording for chronology only; it cannot prove backend membership.

## Fault Tree

1. **Overlapping in-transit sets**
   - One stable parcel ID appears in feeder-side and robot-side subtraction in
     the same generation.
   - Lift ownership is represented in more than one bucket.
2. **Mixed snapshots**
   - Feeder, robot, completed, mother, and child values come from different
     cache generations.
3. **Non-atomic transfer**
   - Mother completion commits before child inheritance, or one projection is
     published from an intermediate state.
4. **Identity error**
   - Barcode is used as parcel identity, duplicate records represent one
     physical parcel, or distinct same-SKU parcels are collapsed.
5. **Formula or projection error**
   - A valid state is placed on the wrong side of the quantity equation, or
     the UI renders stale/partial fields.

## Likely Causes

- The same stable parcel identity is subtracted through overlapping feeder and
  robot/lift memberships.
- A handoff is read across two cache generations.
- Mother completion and child inheritance are committed or published
  non-atomically.
- Barcode- or location-based identity handling duplicates one physical parcel
  or collapses distinct same-SKU parcels.
- The backend quantity is valid but one UI projection is stale or partial.

## Quantity And Ownership Invariants

Use one authoritative ownership ledger or a union of stable parcel identities.
Do not calculate in-transit quantity by summing buckets that may overlap.

For one SKU, operation, and generation, define business-approved,
identity-disjoint states such as:

```text
eligible total
= completed
+ unique in-transit
+ mother remaining
+ child remaining
+ abnormal/quarantined
+ explicitly excluded
```

The exact terms may differ by implementation, but each physical parcel may
contribute to only one ownership state at a time. Every transition must retain
the same parcel and operation identity.

## Diagnostic Procedure

1. Confirm that the child popup opened and held a non-zero inherited JOB before
   mother completion.
2. Align mother completion, child inheritance, backend commits, cache
   publication, and UI refresh by operation and generation.
3. Export stable IDs for feeder, lift, and robot/shuttle sets from the same
   snapshot.
4. Calculate pairwise and full intersections.
5. Recompute the projected quantity from the identity ledger and compare it
   with the API and UI values.
6. If the sets are disjoint, test stale generation and non-atomic publication
   before changing the formula.
7. If overlap is proven, remove duplicate membership or redefine ownership so
   the sets are mutually exclusive.
8. Replay the exact boundary and verify both mother and child projections plus
   the conservation invariant.

## Repair Guard

"Filter lift-module parcels" is safe only when evidence proves those records
are already represented in another authoritative bucket. Do not remove every
lift parcel by location label alone:

- a lift parcel may be counted only once;
- it may still own deliverable or recovery work;
- a location comment or shuttle field does not prove current physical
  ownership;
- filtering by barcode can collapse distinct same-SKU parcels.

Prefer stable-ID de-duplication, mutually exclusive state transitions, one
versioned snapshot, and atomic mother/child publication.

## Acceptance Matrix

- no lift parcel;
- parcel present only in feeder, only in lift, or only in robot;
- one proven feeder/robot overlap;
- rapid feeder -> lift -> robot transition during recalculation;
- distinct same-SKU parcels with equal quantity;
- duplicate callback, retry, and stale cache generation;
- mother completion while child changes from one inherited JOB to the next;
- abnormal/quarantine and recovery states;
- restart/rebuild of the cache;
- before/after stable-ID ledger, API projection, UI projection, and quantity
  conservation;
- effective build/config identity and repeated post-change runs.

## Exclusion Checks

- Scanner hardware is not the first branch when both scans were accepted and
  both stations entered the split-line flow.
- A product UUID/barcode popup-key defect normally prevents the child popup
  from opening; it does not match a popup that opened and later became zero.
- Require repeated operation evidence before choosing duplicate add-barcode.
- Require the matching order-group lookup error before choosing LockMission.
- Keep closed-mother repair/reopen role corruption, child last-parcel recovery,
  and lift-route reorder/feeder-metadata synchronization as separate branches.
- Do not call the backend cause or repair confirmed from UI video, source
  prose, a location comment, or a route hit alone.

## Confirmed Examples

- A mother popup closes after completing its current JOB while a child popup,
  which previously held a non-zero inherited JOB, remains open with available,
  current, and remaining quantities all zero. This confirms the projection
  boundary and justifies ownership/cache investigation.

## Unresolved Examples

- If only a UI recording and a source statement about lift filtering are
  available, stable-ID overlap, active cache generation, deployed repair, and
  post-fix conservation remain unresolved. Preserve overlap, mixed-snapshot,
  non-atomic-transfer, identity, formula, and projection branches.

## Evidence Boundary In Answers

State separately:

- what the UI directly showed;
- what the source or operator claimed;
- whether stable-ID set overlap was measured;
- which generation and build were active;
- what remains unknown;
- whether the exact post-fix replay passed.

## Specialist Routing

- `scheduler-traffic`: parcel ownership, split generation, conservation,
  mother/child transaction, and cache publication.
- `embedded-software`: query membership, identity keys, de-duplication,
  version gates, and regression implementation.
- `vision-media`: UI chronology and projection-only evidence boundaries.
