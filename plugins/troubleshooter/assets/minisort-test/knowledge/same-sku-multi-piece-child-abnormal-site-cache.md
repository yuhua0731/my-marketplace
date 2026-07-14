# Same-SKU Multi-piece Child Abnormal Site Cache

source_set: `minisort-test-pt-0050`
case_count: 1 Mini Plus same-SKU multi-piece mother/child abnormal-mouth cache case
status: runtime routing rules for same-SKU multi-piece delivery where a child-side last JOB's abnormal parcel should display under the mother-side abnormal mouth but is cached/displayed under the child side after redelivery

## Symptoms

- Mini Plus / MiniSort production mode has two operation stations enabled for multi-piece delivery.
- Operation desk 1 scans SKU first and becomes the mother side; operation desk 2 scans the same SKU later and becomes the child side.
- Child side continuously delivers and the last parcel of the last child-side JOB becomes abnormal.
- Expected behavior: child-side abnormal parcel and abnormal data are shown in the mother-side abnormal mouth.
- Actual behavior: the abnormal data is not shown in the mother-side abnormal mouth; after redelivering the mother-side abnormal parcel and rescanning the same SKU on feeder 2, the last abnormal data appears in the child-side abnormal mouth.

## Fault Tree

1. Confirm same-SKU multi-piece mother/child mode.
   - Both stations have multi-piece delivery enabled.
   - The same SKU, observed as `111113` in local video frames, is scanned on both sides.
   - One side is the mother side and the later scanning side is the child side.
2. Confirm abnormal-mouth ownership symptom.
   - Child-side abnormal parcels should roll up to the mother-side abnormal mouth.
   - The failure appears on the last JOB's last parcel, which is a boundary condition for cache refresh and redelivery.
3. Inspect redelivery and rescan behavior.
   - If mother-side redelivery followed by child-side same-SKU scan causes abnormal data to appear under child side, suspect wrong cache target site.
4. Inspect `updateProductPackageSortDataCacheByTrashBin`.
   - Local code screenshot shows the fix around `targetSiteUuid`.
   - The function initializes `targetSiteUuid = siteUuid`.
   - If the current site is already `multipleSortModel.isSitePackageMultipleSortNow`, it uses `multipleSortModel.packageFatherSiteUuid`.
   - Otherwise, the fix scans `sitesInstance.instances` for `site.lockProductUuid === productUuid` and sets `targetSiteUuid = site.uuid`.
5. Confirm cache write/read target.
   - Abnormal data is read or updated through `productPackageBusyDataCache[targetSiteUuid]`.
   - A wrong `targetSiteUuid` explains why data appears under the child side instead of the mother/locked product side.

## Diagnostic Rules

- For same-SKU multi-piece mother/child abnormal-mouth display errors, inspect abnormal cache target-site selection before physical throwing, scanner, robot dispatch, or WRS accounting branches.
- Preserve `productUuid`, current `siteUuid`, computed `targetSiteUuid`, `packageFatherSiteUuid`, `lockProductUuid`, SKU, operation desk, JOB id, and abnormal-mouth counters before and after redelivery.
- If current site is not already in package multiple-sort mode, verify that the code resolves the owner/locked product site through `sitesInstance.instances` before touching `productPackageBusyDataCache`.
- Treat last-JOB/last-parcel abnormal as a required test case; normal middle-parcel abnormal handling can pass while the final cache refresh path still writes to the wrong site.
- Verify redelivery by checking both the visible abnormal-mouth list and the backing cache/API response; UI refresh alone can hide stale wrong-site data.

## Evidence Needed

- Frontend/backend logs for abnormal-mouth refresh, redelivery, and same-SKU rescan.
- DB/cache snapshots for `productPackageBusyDataCache`, site UUIDs, `lockProductUuid`, and abnormal parcel records.
- Full source diff and tests for `updateProductPackageSortDataCacheByTrashBin`.
- Post-fix retest covering child-side last JOB last abnormal parcel and mother-side abnormal-mouth display.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0050-UMJmwkmTniKdQbkXQKqcZ0mFnme-2026-04-07-Mini-Plus-多件投递模式下-子侧最后一件异常不展示在母侧的异常口未处理商品.md`.
- Local image: `assets/minisort-test-pt-0050/001-image-451c2b0090ee.png`.
  - 2822 x 542 PNG.
  - Shows `updateProductPackageSortDataCacheByTrashBin`, `targetSiteUuid`, `siteUuid`, `packageFatherSiteUuid`, `sitesInstance.instances`, `lockProductUuid`, and `productPackageBusyDataCache[targetSiteUuid]`.
- Local video: `assets/minisort-test-pt-0050/002-source-ISxQb9D8uoZr3fxn1rYcjugunvb.mp4`.
  - H.264/AAC MP4, 95.55 seconds, 2840 x 1616, 36,754,956 bytes.
  - Representative frames show operation desk 1/2 both handling SKU `111113`; mother-side abnormal-mouth controls remain visible while child-side scan/redelivery path eventually shows abnormal-mouth unhandled goods on operation desk 2.
- Search terms: `minisort-test-pt-0050`, `Mini Plus`, `多件投递模式`, `同一SKU`, `111113`, `母侧`, `子侧`, `最后一个JOB`, `异常口未处理商品`, `重新投递`, `targetSiteUuid`, `siteUuid`, `packageFatherSiteUuid`, `lockProductUuid`, `sitesInstance.instances`, `productPackageBusyDataCache`, `updateProductPackageSortDataCacheByTrashBin`, `isSitePackageMultipleSortNow`.

## Likely Causes

- Abnormal-mouth cache update uses the current child-side `siteUuid` when it should use the mother/locked product site as `targetSiteUuid`.
- The code path for sites not already in package multiple-sort mode did not resolve the owner site by `lockProductUuid`.
- Redelivery and same-SKU rescan reveal the stale/wrong owner because abnormal data later appears under the child-side abnormal mouth.

## Exclusion Checks

- Do not route to WRS timeout rollback or return-box batch exception unless evidence includes WRS return-box counters such as `剩余投递数量` / `在途中数量`.
- Do not route to same-SKU `LockMission` / `ORDER_NOT_FOUND_IN_ORDER_GROUP` unless logs show mission creation failure.
- Do not diagnose scanner failure when both stations scan and display the same SKU.
- Do not diagnose robot or mechanical abnormal-mouth motion first when the evidence is cache/UI ownership and the source fix targets `targetSiteUuid`.

## Confirmed Examples

- `minisort-test-pt-0050`: in Mini Plus same-SKU multi-piece mode, operation desk 1 is mother side and operation desk 2 is child side. The child-side last JOB's last abnormal parcel is expected under the mother-side abnormal mouth, but after redelivery/rescan the abnormal data appears under the child-side abnormal mouth. Source analysis says code error, and the local screenshot identifies the fix in `updateProductPackageSortDataCacheByTrashBin` target-site resolution.

## Unresolved Examples

- `minisort-test-pt-0050`: no raw logs, DB/cache snapshots, full source diff, exact site UUID values, or post-fix retest records are local.

## Specialist Routing

- Start with `scheduler-traffic` for same-SKU mother/child ownership, abnormal-mouth workflow, redelivery, and cache target-site rules.
- Add `embedded-software` for code-path review around cache/state-machine updates.
- Add `vision-media` for UI video/frame inspection.
