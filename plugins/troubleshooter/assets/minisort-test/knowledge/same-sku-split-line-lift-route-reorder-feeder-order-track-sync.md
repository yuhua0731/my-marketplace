# Same-SKU Split-Line Route Reorder And Feeder Metadata Divergence

status: runtime diagnostic knowledge

runtime_area:
`omnisort.minisort_test.same_sku_split_line_lift_route_reorder_feeder_order_track_sync`

## Symptoms

Use this branch when:

- two stations process one SKU in split-line or multi-piece mode;
- lift/route optimization changes parcel delivery order or destination layer;
- a later recovery, in-transit ownership pass, or split-cache recalculation
  leaves one order contribution visible on both stations;
- feeder-side parcel order/layer metadata may not match the effective route
  order;
- station projections diverge after a route-order or cache-refresh boundary.

Do not infer shared JOB ownership from matching SKU or quantities. Require
explicit JOB and parcel identities.

## Evidence Boundary

A representative reviewed screenshot directly showed:

- two simultaneous current-sort dialogs for product `123455`;
- one station at available/current/remaining `146/4/36`;
- the other station at available/current/remaining `3/2/1`;
- three unhandled abnormal-mouth items associated with the second station on
  the first dialog, versus zero on the second;
- no visible JOB ID, parcel ID, destination layer, owner, or state version.

This confirms simultaneous same-SKU projections with divergent quantities.
It does not prove that both panels represent the same JOB, that route
optimization occurred, that feeder metadata was stale, or that cache
recalculation caused the state.

A representative source analysis describes a two-parcel destination order
being changed after lift entry while feeder-side order/layer records remain on
an older sequence. It attributes later overlapping station partitions to that
divergence and proposes synchronized metadata updates. Preserve this as a
source-supported mechanism until logs, state snapshots, code, and replay
confirm it.

## Evidence Needed

Freeze one incident timeline before refresh or manual correction:

- `operation_id`, SKU/product identity, effective build and configuration;
- `split_generation`, task/JOB lifecycle and station roles;
- stable `parcel_id`, `order_id`, parcel owner and disposition;
- original and optimized route position plus destination layer;
- feeder order-number/destination-layer metadata and its revision;
- route revision, ownership-ledger revision, cache revision, and projection
  revision;
- in-transit station-marking inputs and outputs;
- mother and child parcel/order partitions before and after recomputation;
- recovery, route-update, cache-refresh, and callback event IDs.

## Logs And Files To Inspect

- Route optimizer input/output keyed by stable parcel ID.
- Feeder metadata writer and acknowledgement for order number and destination
  layer.
- Lift/controller and robot-handoff events around route reorder, fault, and
  recovery.
- In-transit ledger and station-marking decisions.
- Split-cache recomputation inputs, version checks, partition output, commit,
  and retries.
- DB/Redis/cache rows for parcel, order, destination, owner, split generation,
  route revision, metadata revision, and cache revision.
- Both station API payloads and UI projections from the same publication
  version.
- Source diff, effective deployed build/configuration, and exact post-change
  replay.

## Fault Tree

1. **Route reordered but feeder metadata not synchronized**
   - Effective route order/destination changes while feeder shadow state keeps
     an older order number or layer.
2. **Positional identity corruption**
   - A list-index update follows the reordered position instead of the stable
     parcel/order identity.
3. **Stale in-transit station marking**
   - Ownership marking consumes feeder queue order or stale metadata rather
     than one authoritative parcel ledger.
4. **Overlapping split-cache partition**
   - Mother and child outputs contain the same parcel/order contribution, or
     their union differs from the authoritative active set.
5. **Mixed-version recomputation**
   - Route, metadata, ownership, split generation, or cache inputs come from
     different revisions.
6. **Duplicate or delayed callback**
   - Route/recovery/cache replay applies a second mutation after the current
     version has advanced.
7. **Projection-only defect**
   - Authoritative partition is correct but one or both station projections
     are stale.
8. **JOB-identity interpretation error**
   - Matching SKU or quantity is mistaken for proof that two panels refer to
     one JOB.

## Likely Causes

When route-order and feeder-metadata evidence are present, prioritize a
route/metadata revision split, positional parcel update, stale in-transit
marking, and overlapping cache partition. Keep callback replay,
mixed-version publication, and projection-only state open until exact
identities and revisions are compared.

## Identity And Version Invariants

Correlate this tuple for every mutation:

```text
operation_id
split_generation
task_id + task_lifecycle
job_id
parcel_id + parcel_owner + parcel_disposition
order_id
original_route_position + effective_route_position
destination_layer
site_id + station_role
route_revision
feeder_metadata_revision
ownership_ledger_revision
cache_revision
projection_revision
event_id + callback_id
```

Required invariants:

- route order, order identity, and destination layer remain bound to stable
  `parcel_id`;
- route and feeder metadata become visible under one committed revision or a
  consumer-visible version gate;
- in-transit ownership derives from one identity-ledger snapshot;
- mother and child partitions are disjoint;
- their union equals the authoritative active parcel/order set;
- quantity is conserved through reorder, recovery, recomputation, and
  publication;
- stale and duplicate events converge idempotently;
- both station projections derive from one committed partition version.

## Diagnostic Procedure

1. Confirm same-SKU split-line mode and identify exact operation, split
   generation, stations, tasks, JOBs, parcels, and orders.
2. Reconstruct original and optimized route order by stable parcel ID, not
   list position.
3. Compare effective destination layer with feeder-side order/layer metadata
   and their revisions.
4. Trace the metadata writer acknowledgement before any in-transit marking or
   cache recomputation.
5. Rebuild mother/child sets from the authoritative parcel ledger. Calculate
   intersection, union, missing members, duplicate members, and conserved
   quantities.
6. Verify the recomputation read one route, metadata, ownership, and split
   generation version.
7. Replay route, recovery, and cache callbacks delayed, duplicated, and out of
   order; reject mismatched identities and revisions.
8. Compare DB/cache partition, both API payloads, and both UI projections from
   one publication version.
9. If authoritative sets are correct, isolate projection/cache visibility.
   Otherwise repair the earliest invalid route/metadata/ownership mutation.

## Repair Guard

```text
route reorder requested
+ stable parcel identities resolved
=> atomically update effective order and destination layer;
   publish a new route/metadata revision

cache recomputation requested
+ route_revision == feeder_metadata_revision
+ split_generation and ownership ledger are current
=> derive disjoint mother/child partitions from one ledger snapshot;
   conserve union and quantity;
   publish both projections from one committed cache revision

version or identity mismatch
=> reject, retry, or reconcile;
   do not publish a partial partition
```

Safe implementation properties:

- update by stable parcel ID, never by reordered list index alone;
- make route/update/recovery/cache handlers idempotent;
- require metadata-write acknowledgement before dependent recomputation;
- commit route, metadata, ownership partition, cache, and projections
  atomically or behind explicit version gates;
- do not hide the symptom by forcing a refresh or deleting one side's cache.

## Acceptance Matrix

- reorder enabled and disabled;
- first, middle, and last parcel in the route;
- same destination layer and cross-layer reorder;
- fault before reorder, after reorder, after metadata acknowledgement, and
  during cache recomputation;
- delayed, duplicate, and out-of-order route/recovery/cache callbacks;
- retry, cache rebuild, restart, reconnect, and role handoff;
- same SKU and different SKU;
- one and multiple active JOBs/orders;
- stable parcel IDs with reordered positions;
- metadata-write success, failure, timeout, and partial response;
- exact partition assertions: mother/child intersection empty, union complete,
  no missing/duplicate contribution, quantity conserved;
- DB/cache/API/UI state from one committed route/metadata/cache version;
- repeated exact post-change replay on the effective deployed build.

## Exclusion Checks

- Do not choose lift bucket double-count without stable parcel-ID overlap
  across feeder, lift, and robot sets.
- Keep generic last-parcel close/rebind separate when no route-order or feeder
  metadata divergence exists.
- Keep explicit old-mother close/promotion/rejoin as a separate lifecycle
  branch.
- Do not choose duplicate add-barcode without repeated operation requests and
  duplicate committed mutation.
- Do not choose LockMission/order-group miss without its lookup failure and
  mission timeline.
- Do not diagnose scanner/RFID first when the boundary is post-scan route
  optimization.
- Do not call a same JOB proven from simultaneous same-SKU dialogs without
  explicit JOB IDs.
- Do not stop at a UI refresh explanation before comparing authoritative sets
  and versions.
- Do not call the synchronization remedy verified without a diff, deployed
  identity, and exact replay.

## Confirmed Examples

A reviewed UI state showed simultaneous product `123455` dialogs with
available/current/remaining `146/4/36` on one station and `3/2/1` on the
other. This confirms divergent same-SKU projections only; it does not confirm
shared JOB ownership or the backend mechanism.

## Unresolved Examples

When a source reports destination reorder, stale feeder order/layer metadata,
overlapping station partitions, and a synchronization remedy without
incident-linked logs, state snapshots, code diff, or post-fix replay, treat
the mechanism as source-supported and operationally useful but not
independently confirmed.

## Evidence Boundary In Answers

State separately:

- what each station UI directly displays;
- whether explicit JOB and parcel IDs prove shared ownership;
- which route-order, feeder-metadata, station-marking, and cache facts are
  source claims;
- whether route and metadata revisions were captured;
- whether partition intersection/union and quantity conservation were checked;
- whether projection-only, callback, and mixed-version branches remain open;
- whether the exact deployed post-fix replay passed.

## Specialist Routing

- `scheduler-traffic`: parcel/JOB ownership, in-transit station marking,
  split-cache partition, version gates, and atomic publication.
- `embedded-software`: route optimizer, feeder metadata writer,
  idempotent callbacks, commit ordering, and regression tests.
- `vision-media`: visible station chronology and UI evidence boundaries.
