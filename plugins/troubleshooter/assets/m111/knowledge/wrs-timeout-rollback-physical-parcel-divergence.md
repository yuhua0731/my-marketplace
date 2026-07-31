# M111 WRS Timeout Rollback Versus Physical Parcel Delivery Divergence

source_set: `m111-pt-0104`
case_count: 1 reviewed M111 WRS/RCS timeout and parcel-ownership case
status: runtime diagnostic rules with direct counter-transition evidence and explicit closure boundaries

## Symptoms

Use this branch when all or most of these signals coexist:

- WRS return-box flow has two or more parcels in flight.
- A robot load failure or recovery leaves a physical parcel on the feeder/RCS side.
- WRS reports timeout and returns in-transit quantity to remaining quantity.
- A physical parcel can still continue after the logical rollback.
- Remaining, in-transit, entered, or abnormal counts disagree with the observed
  physical disposition after recovery.

Keep this separate from a generic conveyor recovery race. The discriminator is
WRS timeout rollback plus a later physical/logical ownership split.

## Reviewed Evidence Pattern

- Current source claims WRS rolls back return-box pending quantity when a parcel
  times out and proposes propagating timeout to RCS for a throw-time expiry check.
- The reviewed video directly shows `sku002/upc002` changing from plan/remaining/
  in-transit/entered/abnormal `50/42/2/6/0` to `50/44/0/6/0`.
- The same clip shows `WCS超时；分拣任务已超时处理` and a D003 `upc002` load
  failure, then a black item moving into an unlabeled white bin area.
- Both counter states sum to plan `50`. Aggregate conservation therefore hides,
  rather than excludes, a physical/logical transaction split.
- The video lacks stable parcel/task IDs and a destination label. It does not prove
  which parcel reached normal or exception, and its roughly one-minute visible
  clock span does not prove the source's four-minute wait.
- The audio stream was decoded for integrity but speech was not transcribed. Do
  not infer spoken diagnostics or closure claims from the audio track.

## Fault Tree

1. **WRS rollback is real and locally expected**
   - Confirm the timeout and rollback transaction in service/API/database state.
2. **Deadline is not propagated**
   - RCS receives parcel identity but no authoritative absolute expiry/deadline.
3. **Deadline is propagated but not enforced at the decisive point**
   - RCS may check too early and still throw normally after expiry.
4. **Late terminal event is not idempotent or compensated**
   - Normal completion arrives after rollback and is silently accepted.
5. **Cross-service identity or ownership diverges**
   - WRS, feeder, robot, and RCS terminalize different parcel/task identities.
6. **Stored state is correct but UI is stale**
   - Keep open until API/database values are aligned to the visible UI transition.
7. **Physical feedback or destination is wrong**
   - Requires barcode/task/port evidence; an unlabeled handheld frame is insufficient.

## First Checks

1. Capture one stable tuple across systems: return box, SKU/barcode, parcel ID,
   task ID, feeder/station, robot, throw target, and transaction/version key.
2. Record plan, remaining, in-transit, entered, and abnormal values from both UI
   and backend before timeout, after rollback, after recovery, and after physical
   terminal action.
3. Search WRS for barcode add, deadline, timeout, rollback, counter transaction,
   retry, and late terminal event using the stable tuple.
4. Search RCS/feeder/robot for receive, load failure, recovery, ownership, expiry
   evaluation, throw decision, destination, acknowledgement, and retry.
5. Align occurrence time, display time, rollback commit, RCS decision, and physical
   destination time. Popup display order is not event order.

## Diagnostic Rules

- `remaining + in-transit + entered + abnormal == plan` proves aggregate arithmetic
  only; it does not prove physical parcel ownership or destination consistency.
- Timeout must be a cross-service transaction contract. Prefer a versioned absolute
  deadline or equivalent authoritative expiry over an uncorrelated local duration.
- Recheck expiry at the decisive throw/route point. An expired parcel must be
  rejected, sent to exception, or processed by an explicit compensation path.
- Make rollback and late completion idempotent by stable parcel/task transaction key.
  A terminal event must not silently apply after its inverse transaction.
- Preserve physical ownership until logical rollback and RCS terminal state are
  reconciled; do not release only because one service timed out.
- Separate source claims, UI observations, service state, and physical observations.
  Never identify a parcel or port from an unlabeled frame.
- Close only with exact payload/code/version and repeated pre-deadline,
  post-deadline, recovery, retry, and late-completion tests.

## Evidence Needed

- One stable return-box, barcode, parcel, task, station, robot, destination, and
  transaction/version tuple across WRS and RCS.
- WRS timeout and rollback transaction plus before/after API/database counters.
- RCS deadline receipt, final throw-time expiry decision, destination, and terminal
  acknowledgement for the same tuple.
- Labeled physical destination and a transcript if spoken details affect diagnosis.
- Exact payload/code/version and repeated pre/post-deadline recovery/retry evidence.

## Logs And Files To Inspect

- WRS: `add barcode`, parcel ID, absolute deadline/timeout, return-box ID,
  `剩余投递数量`, `在途中数量`, `已录入数量`, `异常数量`, rollback transaction,
  idempotency key, version, late completion, compensation.
- RCS/feeder/robot: parcel/task/barcode, D003 or actual robot, load failure,
  recovery, ownership, timeout/deadline received, expiry check, throw target,
  exception route, terminal acknowledgement, retry.
- UI/API/database: the same four counters and version at each timeline boundary.
- Media: visible barcode/parcel identity, robot, destination label, and event clock.

## Likely Causes

- WRS performs its local rollback while RCS has no authoritative deadline.
- RCS receives expiry metadata but does not re-evaluate it at final routing.
- A late normal completion applies after rollback without idempotent rejection or
  an explicit compensating transaction.
- Cross-service identity, ownership, or version keys refer to different parcels.
- UI state is stale while backend state is internally correct; this remains a
  lower-confidence branch until API/database evidence is available.

## Exclusion Checks

- Exclude pure UI display defect only after backend values remain correct through
  the same transition.
- Exclude operator error when the permitted recovery path exposes a missing
  deadline, ownership, idempotency, or compensation invariant.
- Exclude sensor/mechanical root cause without correlated feedback and stable IDs.
- Exclude a claimed normal or exception destination when the media has no port label.
- Exclude the exact four-minute timing when only the shorter video clock is available.
- Exclude untranscribed speech as evidence; obtain a transcript when spoken details
  would change parcel identity, timing, destination, or fix confidence.
- Exclude permanent fix closure from a source solution statement alone.

## Closure Criteria

- WRS emits one stable parcel/task identity and authoritative deadline to RCS.
- RCS records the received deadline and re-evaluates it at final routing.
- Expired parcels cannot normally terminalize after rollback without a deliberate,
  idempotent compensating transaction.
- UI, API/database, RCS terminal state, and labeled physical destination agree.
- Repeated recovery and retry permutations show no duplicate rollback, late normal
  completion, counter divergence, or orphaned physical parcel.

## Confirmed Examples

- `m111-pt-0104`: reviewed video directly changes `sku002/upc002` from
  `50/42/2/6/0` to `50/44/0/6/0` while showing WCS timeout processing and later
  physical movement. Both states sum to `50`, proving that aggregate arithmetic
  can remain balanced while physical/logical consistency is still unresolved.

## Unresolved Examples

- `m111-pt-0104`: no stable parcel/task identity, labeled destination, WRS/RCS
  transaction logs, backend snapshot, payload/code/version, post-fix repeated test,
  reconciled four-minute timing, or audio transcript is available. Root cause and
  fix therefore remain unconfirmed.

## Specialist Routing

- Start with `scheduler-traffic` for WRS/RCS lifecycle, ownership, timeout,
  rollback, late completion, and compensation.
- Add `vision-media` to verify counter transitions and bounded physical movement.
- Add `embedded-software` when controller state, payload parsing, deadline storage,
  or command/ack behavior remains after the service-contract branch is checked.
