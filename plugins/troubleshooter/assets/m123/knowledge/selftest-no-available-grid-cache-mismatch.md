# M123 Self-test Order No Available Grid From Runtime Cache Mismatch

source_set: `m123-pt-0015`
case_count: 1 M123 Mini Pro self-test / forced-discharge grid availability case
status: runtime routing rules for `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` where DB has matching grids but the runtime grid cache path returns no available grid

## Symptoms

- M123 / Mini Pro is running self-test or test-order mode.
- After an exception and forced discharge, a new parcel is placed into the station.
- UI reports `任务失败，格口不可用`.
- The detailed error is `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`.
- Logs show `create random test order` for a shuttle and site, then immediate no-available-grid return.

## Fault Tree

1. Confirm the terminal error is no available grid.
   - `m123-pt-0015` UI shows `任务失败，格口不可用` and `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` at `2026-03-19 09:56:53`.
2. Capture the generated test-order query.
   - At `09:56:53.049`, the app logs `{"trackName":"HT1","sampleWallId":{"$in":["A0","B0","A1","B1"]}}`.
3. Split persistent DB from runtime cache.
   - Code screenshots show `randomCreateTestOrder` queries DB grids, then filters into `gridsInCache` through runtime cache / box binding.
   - Empty `gridsInCache` returns `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`.
4. Exclude the DB-empty branch.
   - The DB screenshot uses the same `HT1` / `A0,B0,A1,B1` query with `status:'already'`, `ban:false`, `type:'normal'` and returns five B-side grids.
5. Inspect runtime cache, WCS enable, and box binding.
   - Source analysis says the cache-empty branch can happen when WCS is not enabled or boxes are not bound.
   - Check `/api//box/usable/change`, `syncBoxesBindingRelation`, `gridBindingBoxMap count`, and WCS registration logs.

## Diagnostic Rules

- Do not stop at `格口不可用`; extract the exact `create random test order` query.
- If DB has matching grids but the system returns no available grid, inspect runtime grid cache, box binding, WCS enable state, and sync timing.
- Keep `status: already` versus `status: READY` naming differences explicit; screenshots/logs may reflect code enum versus DB string.
- Search both station logs because the error can repeat from `M123-SITE-1-CONVEYOR` to `M123-SITE-2-CONVEYOR`.
- Require a cache dump or added log around `gridsInCache.length` before claiming the exact cache miss mechanism.
- Treat scan timeout as trigger context, not the root cause, unless scanner logs independently show barcode/trigger failure.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0015-NVGEwgDhdi3l3nktZz0cdoecnOf-2026-03-19-M123-Mini-pro格口不可用.md`.
- Images:
  - `assets/m123-pt-0015/001-image-a8949d315d5b.jpg`: UI errors at `09:56:53`.
  - `assets/m123-pt-0015/003-image-6df8917d07d2.png`: empty `gridsInCache` returns the no-available-grid error.
  - `assets/m123-pt-0015/004-image-7e98627bd3ce.png`: log screenshot with failed query.
  - `assets/m123-pt-0015/007-image-dbce7da30062.png`: DB query returns five matching grids.
  - `assets/m123-pt-0015/008-image-31e3e2ff0bc5.png`: usable-change and binding-sync evidence.
- Logs:
  - `assets/m123-pt-0015/009-source-QoCcbcJR7oLrZ3x2Mr9cXWktn4b.log:69643-69670`: parcel event, query, and error.
  - `assets/m123-pt-0015/009-source-QoCcbcJR7oLrZ3x2Mr9cXWktn4b.log:70268-70273`: repeated no-available-grid error on the other station.
  - `assets/m123-pt-0015/009-source-QoCcbcJR7oLrZ3x2Mr9cXWktn4b.log:72444-72448`: later `syncBoxesBindingRelation` with `gridBindingBoxMap count: 80`.
  - `assets/m123-pt-0015/010-source-HlChbf8GPokFK7xQbU7cEWB6ntc.log:1032`: WCS registration evidence.

## Evidence Needed

- Runtime grid-cache dump or added log around `gridsInCache.length` for the failed query.
- DB query result for the same `trackName`, `sampleWallId`, `status`, `ban`, and `type` values.
- WCS enable state and box-binding sync logs around the failure second.
- `/api//box/usable/change` requests immediately before the failure.
- Code diff or final fix commit for added logging or cache/sync behavior.
- Post-fix retest showing the same generated query creates a test order successfully.

## Likely Causes

- Runtime grid cache / box binding did not contain the DB grids matching the generated test-order query.
- WCS enable or box-binding sync state was stale relative to the database grid state.
- Forced-discharge or usable-change handling left one side's grid/cache state inconsistent with persistent grid records.

## Exclusion Checks

- Exclude persistent DB absence by running the exact query against grid records.
- Exclude physical grid-wall shortage when the DB query returns matching normal grids.
- Exclude scanner hardware unless independent scanner trigger/barcode logs explain the terminal no-grid error.
- Exclude generic WCS restart/sync failure unless logs show WCS unavailable or binding sync missing around the incident window.

## Evidence Gaps

- No live runtime cache dump at `09:56:53`.
- No code diff or final fix commit.
- No post-fix retest showing the same query succeeds.
- Exact WCS enable/binding state at the failure second is not fully proven by local logs.

## Confirmed Examples

- `m123-pt-0015`: M123 Mini Pro self-test flow selected shuttle `M002L` and generated a test-order query for `HT1` / `A0,B0,A1,B1`; the app returned `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`. The DB screenshot shows matching B-side grids exist, so the reusable diagnostic branch is runtime cache / box binding / WCS sync mismatch rather than persistent grid absence.

## Unresolved Examples

- `m123-pt-0015`: the exact in-memory `gridsInCache` content at `09:56:53`, the final fix, and post-fix retest are not local.

## Specialist Routing

- Start with `scheduler-traffic` for test-order generation, grid selection, grid cache, site/shuttle state, and forced-discharge sequence.
- Add `embedded-software` only if WCS/box-binding transport or runtime sync logs indicate service restart, sync failure, or state-machine rejection.
- Add `vision-media` for UI/photo evidence of the station and grid wall.
