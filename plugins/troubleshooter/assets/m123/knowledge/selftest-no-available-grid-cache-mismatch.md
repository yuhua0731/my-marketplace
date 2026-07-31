# M123 Self-test No Available Grid Candidate Exhaustion After Forced Discharge

source_set: `m123-pt-0015`
case_count: 1 M123 Mini Pro self-test / forced-discharge grid-allocation case
status: runtime rules for `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` based on candidate accounting across persistent grid state, active test orders/missions, runtime box binding, and WCS synchronization

## Symptoms

- M123 / Mini Pro is running self-test or test-order mode.
- Repeated conveyor exceptions are handled with forced discharge.
- A following parcel reaches the station exit, but random test-order creation reports
  `任务失败，格口不可用` / `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`.
- The same generated query may fail at both stations while old test missions remain listed.

## Evidence Boundary

- `m123-pt-0015` confirms two failures for `HT1` and
  `sampleWallId in A0/B0/A1/B1` at 09:56:53 and 09:58:47.
- Six immediately preceding test missions were reset to `already` after abnormal
  handling but were not released. The warning list grew to eight test missions and
  remained unchanged at both failures.
- A 10:03 forced system reset explicitly removed those eight test orders and reset
  their busy grids. This strongly supports candidate exhaustion by retained
  test-order/grid ownership.
- The code has a second branch in which DB rows exist but none has a runtime cache
  entry with `boxUuid`. No incident-time cache snapshot proves that branch here.
- A later DB screenshot and later binding synchronization are not same-time evidence
  for the failure second.

## Fault Tree

1. Confirm the terminal error and generated query.
   - Record site, shuttle, `trackName`, `sampleWallId`, and exact failure time.
2. Account for persistent-grid candidates at that same time.
   - Query `systemId`, `status`, `ban`, `type`, track, wall group, `orderUuids`, and
     stable grid UUIDs.
3. Reconcile active test orders and missions against the candidate UUIDs.
   - A mission reset to `already` is not proof that its order and grid were released.
   - Require `mission-finish`, `takeSingleOrder`, `updateGridWhenOrderFinish`, or an
     equivalent explicit cleanup marker.
4. Only after DB/ownership accounting, inspect runtime cache and box binding.
   - Compare DB candidates with `findGridByGridUuid(...).boxUuid` at the failure
     second and record rejected UUIDs.
5. Inspect WCS/usable-state synchronization if cache entries are missing.
   - Correlate WCS registration, box-binding sync generation, usable changes, and
     process epoch with the same incident window.
6. Keep trigger and recovery separate.
   - Scan timeout may initiate no-scan self-test flow but does not explain why the
     candidate set is empty.
   - A reset that clears orders is operational recovery evidence, not a permanent
     fix without a same-query retest.

## Diagnostic Rules

- Treat `mission length > 1` as diagnostic state, not harmless noise, when its grid
  UUIDs overlap the generated query and the list grows after forced discharge.
- Forced discharge and `mission reset to already` do not imply order/grid cleanup;
  verify the terminal release markers explicitly.
- Build a per-grid candidate ledger:
  `DB query -> status/orderUuids -> active mission/order -> cache boxUuid -> WCS/usable`.
- Do not use a later DB screenshot with empty `orderUuids` to exclude a DB-empty or
  busy-grid branch at an earlier failure.
- Distinguish the two code branches with structured logging: query, DB candidate
  UUIDs/count, cache candidate UUIDs/count, and per-candidate rejection reason.
- Require an incident-time cache dump before diagnosing unbound boxes or stale WCS
  synchronization as the cause.
- Search both station contexts; the same depleted candidate pool can fail first at
  `M123-SITE-1-CONVEYOR` and then at `M123-SITE-2-CONVEYOR`.
- Treat scanner timeout as trigger context unless independent scanner evidence links
  it to candidate selection.

## Logs And Files To Inspect

- `createRandomTestOrderAndSet`, `create random test order`, query and site/shuttle.
- `mission length > 1`, mission/order/grid UUIDs and mission status.
- `mission reset to already`, `mission-finish`, `takeSingleOrder`,
  `updateGridWhenOrderFinish`, `remove test orders`, `resetBusyGridAboutTest`.
- Grid `status`, `ban`, `type`, `orderUuids`, `trackName`, `sampleWallId`, `systemId`.
- `gridsInCache`, `findGridByGridUuid`, `boxUuid`, cache generation/epoch.
- `/box/usable/change`, `syncBoxesBindingRelation`, `gridBindingBoxMap count`, WCS
  registration and process start/restart.

## Likely Causes

1. Retained test orders/missions keep all matching grids busy after repeated forced
   discharge or reset-to-already handling.
2. Failure-time DB criteria remove every candidate because status, scope, ban, type,
   track, or wall-group state differs from the later snapshot.
3. DB candidates exist but runtime cache entries lack `boxUuid`.
4. WCS enable, usable-state, or box-binding synchronization is stale for the current
   process epoch.

## Exclusion Checks

- Do not call persistent DB absence excluded without a failure-time snapshot using
  the exact application query, including `systemId` and ownership fields.
- Do not call cache mismatch confirmed from the code path alone.
- Do not infer incident-time WCS health from a synchronization or registration more
  than an hour later.
- Do not call physical grid shortage when retained software ownership accounts for
  the candidate set.
- Do not diagnose scanner hardware from `scan timeout` plus a downstream no-grid
  return.
- Do not claim permanent correction from forced reset alone.

## Evidence Needed

- No branch-specific failure payload with DB candidate UUIDs/count and cache
  candidate UUIDs/count at 09:56:53 or 09:58:47.
- No same-second DB snapshot including candidate status and `orderUuids`.
- No same-second runtime cache/`boxUuid`, WCS-enable, or binding-generation snapshot.
- No code diff proving the intended cleanup semantics after forced discharge.
- No same-query post-reset or post-fix successful test-order retest.

## Confirmed Examples

- `m123-pt-0015`: six B0 test missions created between 09:54:17 and 09:56:21
  were reset to `already` after abnormal handling but remained in the active mission
  list. Both later random-order attempts failed against the same query. At 10:03 the
  forced reset removed eight test orders and reset their grids, including the six
  recent B0 grids.

## Unresolved Examples

- `m123-pt-0015`: retained test-order ownership is the strongest supported failure
  branch, but the exact internal branch remains unconfirmed because failure-time DB
  and cache candidate lists were not logged and no same-query retest is available.

## Specialist Routing

- Start with `scheduler-traffic` for test-order generation, mission/order ownership,
  grid selection, and forced-reset cleanup.
- Add `embedded-software` for cache generation, branch logging, process epoch, WCS,
  or binding synchronization.
- Add `vision-media` when UI, code, DB, or log screenshots are the only evidence.
