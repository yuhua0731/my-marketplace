# Same-SKU Multi-piece Child Abnormal Site Cache

source_set: `minisort-test-pt-0050`
case_count: 1
status: runtime guidance for Mini Plus same-SKU mother/child abnormal-task ownership and cache target-site diagnosis

## Symptoms

- Two Mini Plus operation stations use multi-piece delivery for the same SKU.
- The first station is source-described as mother; the later station is source-described as child.
- A child-side final JOB's final parcel becomes abnormal.
- The mother-side abnormal list does not retain all expected child-side data.
- After mother-side redelivery and a child-side same-SKU reopen/rescan, the missing data appears under the child side.

## Evidence Boundary

- Direct UI evidence for SKU `111113`:
  - At `0s`, both desks show zero abnormal units.
  - At `30s`, desk 1 shows eight abnormal units attributed to desk 2 as quantities `5 + 3`; desk 2 shows zero.
  - At `81s`, desk 1 still shows eight and the pointer is on `重新投递`.
  - At `82s`, desk 1 shows zero.
  - At `89-95s`, desk 2 shows two abnormal units attributed to desk 2 while desk 1 remains zero.
- The source identifies desk 1 as mother, desk 2 as child, the quantity `2` as the final child-side JOB/parcel, and the later action as a same-SKU rescan.
- A source-provided code image shows a candidate change in `updateProductPackageSortDataCacheByTrashBin`:
  - initialize `targetSiteUuid = siteUuid`;
  - use `packageFatherSiteUuid` when `isSitePackageMultipleSortNow`;
  - otherwise find the site whose `lockProductUuid === productUuid` and use its `site.uuid`;
  - access `productPackageBusyDataCache[targetSiteUuid]`.
- No logs, cache/API snapshot, stable abnormal-task identity, complete diff, deployed build, or post-fix retest is available. Wrong `targetSiteUuid` is a strong candidate, not independently verified root cause or repair.

## Fault Tree

1. Establish product and task identity.
   - Preserve SKU/product UUID, JOB ID, parcel ID, abnormal-task ID, and event timestamps.
2. Establish station ownership.
   - Record current site UUID, mother/child role, `packageFatherSiteUuid`, and the site whose `lockProductUuid` matches the product.
   - Do not infer role solely from operation-desk number.
3. Trace target-site computation.
   - At `updateProductPackageSortDataCacheByTrashBin`, record input `siteUuid`, `isSitePackageMultipleSortNow`, father UUID, every lock-product match, and output `targetSiteUuid`.
4. Separate lifecycle layers.
   - Determine whether the abnormal record was written under the wrong site, read with the wrong key, moved during redelivery, exposed by stale refresh, or affected by final-JOB event ordering.
5. Reconcile one revision.
   - Compare DB, API response, cache/websocket state, and both station UIs for the same abnormal-task ID.
6. Exercise boundary cases.
   - Middle versus final parcel; middle versus final JOB; quantity one versus many; mother versus child abnormal; redelivery before/after completion; rescan; unlock/relock; refresh/restart.
7. Verify closure.
   - Capture exact code/build and runtime target UUIDs, then prove one stable owner with no lost, duplicate, or cross-station abnormal task.

## Diagnostic Rules

- Inspect abnormal-task ownership and cache target before scanner, robot, mechanical, or WRS branches.
- Log both input `siteUuid` and computed `targetSiteUuid`; current station is not necessarily owning station.
- When `isSitePackageMultipleSortNow` is true, validate `packageFatherSiteUuid`.
- Otherwise validate one unambiguous site whose `lockProductUuid === productUuid`; handle zero or multiple matches explicitly.
- Use one stable abnormal-task identity across create/write/read/redelivery/rescan and compare DB, API/cache, and UI at the same revision.
- Treat final-JOB/final-parcel abnormal as a mandatory regression boundary.
- Distinguish wrong write, wrong read key, redelivery migration, stale refresh, and event-order race before changing code.
- Treat source code-error/fixed wording and a code screenshot as leads until runtime values and a post-change reproduction confirm them.

## Prioritized Checks

1. Reproduce with the same SKU on two stations and preserve all station/product/task identities.
2. Capture the final child-side abnormal creation and `targetSiteUuid` calculation.
3. Query the abnormal record and `productPackageBusyDataCache` under current, father, and lock-owner UUIDs.
4. Before redelivery, compare both UIs with API/cache and verify expected mother ownership.
5. Execute redelivery and same-SKU rescan while tracing record owner, cache key, and refresh events.
6. If backend ownership is correct but UI differs, isolate read/refresh/subscription keys.
7. If ownership changes at redelivery, inspect migration and unlock/relock ordering.
8. Re-run the full boundary matrix on the exact deployed correction.

## Likely Causes

- Wrong initial target: current child `siteUuid` used instead of father/lock owner.
- Wrong read target: record is correct but the UI/cache lookup uses current station.
- Redelivery migration: record ownership changes when mother-side abnormal work is requeued.
- Stale refresh/subscription: backend is correct but one station displays an old cache revision.
- Final-JOB race: completion/unlock occurs before the final abnormal ownership update.
- Ambiguous owner resolution: no site or multiple sites match `lockProductUuid === productUuid`.

## Exclusion Checks

- Do not route to WRS timeout or return-box accounting without WRS counters and timeout lifecycle evidence.
- Do not route to `LockMission` / `ORDER_NOT_FOUND_IN_ORDER_GROUP` without mission-creation evidence.
- Do not diagnose scanner failure when both stations resolve SKU `111113`.
- Do not diagnose physical throw, robot, or abnormal-mouth mechanics from a data-ownership shift alone.
- Do not call wrong `targetSiteUuid` confirmed without runtime cache/API evidence.
- Do not assume `packageFatherSiteUuid` and lock-product owner are interchangeable.
- Do not call the issue UI-only until DB/API/cache state is compared.

## Evidence Needed

- Frontend/backend logs for scan, final JOB/parcel, abnormal create, cache write/read, redelivery, rescan, and refresh.
- Stable product/JOB/parcel/abnormal-task IDs and all relevant site UUIDs.
- DB/API/cache snapshots tied to one revision before and after redelivery.
- Full code diff, tests, deployment identity, and runtime target-site traces.
- Post-fix boundary matrix and normal-path regression.

## Logs And Files To Inspect

- Search event logs by SKU/product UUID, JOB/parcel/abnormal-task ID, current site UUID, mother/child role, and timestamp.
- Inspect `updateProductPackageSortDataCacheByTrashBin` call sites, target-site computation, cache write/read, redelivery mutation, and refresh/subscription paths.
- Compare `productPackageBusyDataCache`, DB abnormal records, API responses, websocket/cache payloads, and both station UIs at one revision.
- Preserve `isSitePackageMultipleSortNow`, `packageFatherSiteUuid`, every `sitesInstance.instances[*].lockProductUuid`, and the selected `targetSiteUuid`.

## Closure Criteria

- The final child-side abnormal record has one stable identity and one expected mother-side owner.
- Write, read, redelivery, rescan, API/cache, and both UIs agree on that owner.
- Runtime `targetSiteUuid` selection has an unambiguous father/lock-owner result and explicit failure handling.
- Final and non-final parcel/JOB cases, quantity boundaries, refresh, unlock/relock, retry, and restart pass.
- The source-described `8 -> 0` mother transition followed by child `2` no longer occurs on the deployed build.

## Confirmed Examples

- `minisort-test-pt-0050`: direct UI evidence shows desk 1 at abnormal `8` through `81s`, desk 1 at `0` after redelivery at `82s`, and desk 2 at abnormal `2` from `89s` while both use SKU `111113`.
- The source-provided code image directly shows an owner-site lookup added before `productPackageBusyDataCache[targetSiteUuid]`.

## Unresolved Examples

- `minisort-test-pt-0050`: wrong `targetSiteUuid` is not independently confirmed because runtime UUIDs, cache/API records, complete code/deployment evidence, and post-fix retest are absent.
- It remains unresolved whether the defect was a wrong write key, wrong read key, redelivery migration, stale refresh, or event-order race.

## Search Terms

`minisort-test-pt-0050`, `Mini Plus`, `多件投递模式`, `同一SKU`, `111113`, `母侧`, `子侧`, `最后一个JOB`, `最后一个包裹异常`, `异常口未处理商品`, `重新投递`, `targetSiteUuid`, `siteUuid`, `packageFatherSiteUuid`, `lockProductUuid`, `sitesInstance.instances`, `productPackageBusyDataCache`, `updateProductPackageSortDataCacheByTrashBin`, `isSitePackageMultipleSortNow`, `wrong owner`, `cache ownership`.

## Specialist Routing

- `scheduler-traffic`: mother/child ownership, abnormal-task lifecycle, redelivery, station-lock semantics.
- `embedded-software`: target-site selection, cache paths, ordering/race analysis, deployment verification.
- `vision-media`: UI state and timing-boundary inspection.
