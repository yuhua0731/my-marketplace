# Locked-sowing Start Quantity Abnormal-mouth Exclusion Missing

source_set: `minisort-test-pt-0048`
case_count: 1 Mini Plus locked-sowing start/allocation quantity case
status: runtime routing rules for same-SKU locked-sowing cases where allocatable quantity includes abnormal-mouth unhandled parcels and later scan/delivery fails

## Symptoms

- Mini Plus same-SKU locked-sowing mode is active on two operation stations.
- After 50%/50% station allocation and closing station 1 while one parcel is on the feeder, station 2 should show the corrected inherited quantity.
- Expected/source result: station 1 `0/3`, station 2 `0/3`, then remaining parcels all shown on station 2 as `0/5`.
- Actual/source result: station count shows `0/6`; after station 1 parcel drops, it remains `0/6`; when station 2 continues and delivers the second parcel, scanning fails and the system stops.
- Source says 4 parcels from split-line delivery belong to abnormal-mouth/unhandled abnormal packages.

## Fault Tree

1. Confirm locked-sowing allocation context.
   - Both stations are in locked-sowing mode.
   - The station allocation is 50%/50%.
   - One station is closed while a parcel is already on the feeder.
2. Compare expected versus actual station quantity.
   - Expected inherited quantity after close is `0/5`.
   - Actual station 2 quantity is `0/6`.
   - A one-unit excess can be a symptom of abnormal-mouth quantity not being excluded from the allocatable pool.
3. Inspect abnormal-mouth / split-line unhandled parcels.
   - Source analysis says 4 delivery quantities in split-line delivery were unhandled abnormal-mouth goods.
   - Local DB/filter screenshot shows `status = already`, `siteUuid = M123-SITE-2`, `orderGroupUuid = 260326170336`, `productBarcode = 111114`, and `specification = 4`.
4. Fault branch.
   - Locked-sowing start/allocation uses total delivery quantity without subtracting abnormal-mouth unhandled quantity.
   - Later scan/delivery fails because the UI/locked quantity includes parcels that are not eligible for normal delivery.
5. Fix branch.
   - Before enabling locked sowing or calculating allocatable quantity, query delivery quantity after removing abnormal-mouth unhandled quantity.
   - Regression-test allocation/close with abnormal-mouth unhandled parcels present and verify station 2 shows `0/5`, not `0/6`.

## Diagnostic Rules

- When locked-sowing station quantity is one or more higher than expected after 50%/50% allocation and one-side close, check abnormal-mouth unhandled quantity before scanner/RFID.
- If scan fails on the next delivery while counts include abnormal-mouth/split-line unhandled parcels, suspect missing exclusion from locked-sowing allocatable quantity.
- Preserve station allocation ratio, before/after station counts, feeder in-transit state, abnormal-mouth unhandled count, `siteUuid`, `orderGroupUuid`, `productBarcode`, and mission status.
- Treat source-reported `扫码失败` as a downstream symptom unless logs prove scanner hardware or barcode parsing failure.
- Do not include abnormal-mouth unhandled parcels in normal locked-sowing quantity; calculate on deliverable quantity only.

## Evidence Needed

- Raw frontend/backend logs for allocation, station close, feeder parcel drop, station 2 second delivery, scan failure, and system stop.
- DB/cache snapshots for locked quantity, abnormal-mouth unhandled quantity, split-line abnormal parcels, station allocation, and feeder in-transit parcel.
- Source diff proving locked-sowing start/allocation now subtracts abnormal-mouth unhandled quantity.
- Post-fix retest showing station 2 displays `0/5` and continues delivery without scan failure.
- Local video does not clearly show the failure toast/system-stop moment; the failure sequence is from source text.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0048-Xz9dw0w8PiWy07knZalcPJE9nsb-2026-03-31-Mini-Plus-扫描同一SKU锁定播种模式下投递包裹投递失败-报扫码失败.md`.
- Local image: `assets/minisort-test-pt-0048/001-image-06f306a091f1.png`.
  - Shows a DB/filter view with `status = already`, `siteUuid = M123-SITE-2`, `orderGroupUuid = 260326170336`, `productBarcode = 111114`, and `specification = 4`.
- Local video: `assets/minisort-test-pt-0048/002-source-AdAybrhIqoqZBmxqLb8cDCclnh1.mov`.
  - 13.908s QuickTime/H.264 MOV, 540 x 960.
  - AVFoundation frame at `0s` shows station 2 locked on SKU `111114`, locked count `5/6`, current wave supply state `1/117`, and scan failure record for `111114`.
  - Later frames mainly show the physical conveyor and do not clearly show the failure toast/system stop.
- Source-visible resolution: `在开启锁定播种前，查询一下去除异常口数量之后的投递量`.
- Search terms: `minisort-test-pt-0048`, `投递包裹投递失败`, `扫码失败`, `0/6`, `0/5`, `50%`, `异常口未处理`, `去除异常口数量`, `status = already`, `M123-SITE-2`, `111114`.

## Likely Causes

- Locked-sowing start/allocation counted abnormal-mouth unhandled parcels as deliverable quantity.
- After closing station 1, station 2 inherited an inflated quantity and later attempted to scan/deliver an ineligible parcel.
- Less likely as primary cause: scanner hardware, because source analysis ties the failure to abnormal-mouth quantity exclusion.

## Exclusion Checks

- Do not route to trash-bin mission barcode filtering unless scan is blocked by another barcode's abnormal-mouth task warning.
- Do not route to clear-pool feedback order unless one-side close makes the peer station close/unlock instead of staying active.
- Do not route to allocation in-transit count mismatch unless the excess is caused by in-transit parcels rather than abnormal-mouth unhandled quantity.
- Do not call the station count correct until abnormal-mouth unhandled quantity is explicitly subtracted.

## Confirmed Examples

- `minisort-test-pt-0048`: after 50%/50% locked-sowing allocation and closing station 1 with one parcel on the feeder, expected station 2 `0/5` became `0/6`; source says 4 split-line parcels were abnormal-mouth unhandled and resolution is to subtract abnormal-mouth quantity before enabling locked sowing.

## Unresolved Examples

- `minisort-test-pt-0048`: no raw logs, DB/cache snapshots, source diff, automated regression, or post-fix retest video is local; local MOV only clearly supports the UI count/scan-record context, not the full stop sequence.

## Specialist Routing

- Start with `scheduler-traffic` for locked-sowing allocation, station close, inherited quantity, and abnormal-mouth accounting.
- Add `embedded-software` for the quantity query before locked-sowing start and regression tests.
- Add `vision-media` for UI count and physical feeder state confirmation from local video frames.
