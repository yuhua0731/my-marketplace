# Same-SKU Split-line Lift Route Reorder Feeder Order Track Sync

source_set: `minisort-test-pt-0024`
case_count: 1 Mini Plus same-SKU split-line lift-route optimization/cache recalculation case
status: runtime routing rules for same-SKU split-line cases where lift-module route/order optimization changes parcel destination order but feeder-side order number and track/layer metadata are not synchronized

## Symptoms

- Mini Plus production mode has both stations enabled for multi-piece delivery.
- Child side is sorting while mother side is not actively sorting.
- Child side reaches the last parcel of its current JOB.
- The parcel has already been handed from the lift module to the robot, then a lift-module fault occurs.
- After lift-module exception recovery, child side still displays that JOB and mother side also displays that JOB.
- Screenshot shows both operation desks with SKU `123455`; left side has large remaining quantity while right side still has the split quantity.

## Fault Tree

1. Confirm same-SKU split-line and lift-route trigger.
   - In `minisort-test-pt-0024`, the abnormal parcel had already gone through the lift module to the robot before the lift fault.
   - Source analysis says split-line efficiency optimization changed the parcel's possible destination track/layer.
2. Confirm feeder metadata synchronization.
   - After route order changes on the lift side, the feeder-side parcel order number and destination track/layer must be updated together.
   - Source resolution explicitly requires synchronizing the feeder parcel order number and target track/layer after step 4.
3. Inspect cache recalculation.
   - Later split-line cache recalculation stamps in-transit parcels with station ownership.
   - If feeder-side metadata still has the old order/layer sequence, cache redistribution can split the same order across both stations.
4. Compare expected and actual split.
   - Source expected distribution after recalculation: left `4[A,A,A]`, right `1[C]`.
   - Source abnormal distribution: left `4[A,A],2[A]`, right `2[A],1[C]`.
5. Separate nearby lift branches.
   - This is route/order metadata synchronization, not lift parcel double-count.
   - This is also different from child last-parcel recovery inheriting mother quantity without source-level order/layer analysis.

## Evidence Needed

- Backend/frontend logs for route reorder, feeder parcel metadata update, split-line cache recalculation, and in-transit station marking.
- Lift-module/controller logs for parcel handoff to robot and the exception timing.
- DB/cache snapshots for feeder parcel order number, destination track/layer, order id, station marker, and split-line cache before/after recalculation.
- Code diff proving feeder-side order number and track/layer are synchronized after lift route reorder.
- Post-fix retest with the same split specification proving both sides no longer display the same JOB.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0024-JHeEwiQqjiXMB6kZfkvciuV1nRg-2026-04-01-Mini-Plus-扫描同一SKU拆行模式下子侧当前JOB触发提升模组异常两边数据展示异常.md`.
- Screenshot: `assets/minisort-test-pt-0024/001-image-3b22a58d96dc.jpg`.
- Search terms: `供包机包裹上的包裹订单号`, `要去的轨道层`, `拆行效率优化`, `在途量`, `站点标记`, `拆行缓存`, `提升模组已经给机器人`, `左边4[A,A,A]`, `右边1[C]`.

## Likely Causes

- Lift-route optimization changes destination order but leaves feeder-side parcel order/track metadata stale.
- In-transit station marking reads stale feeder-side metadata during cache recalculation.
- Split-line cache redistributes an order that should stay on the mother side into both mother and child side buckets.
- UI displays the same JOB on both sides because the recalculated cache contains the split order on both sides.

## Exclusion Checks

- Do not route to lift parcel double-count unless the evidence says lift-module parcels are counted in both feeder-side and robot-side in-transit quantity.
- Do not route to child last-parcel lift recovery inheritance unless source lacks the route-order/track-layer synchronization analysis and mainly shows child task close/inherits mother quantity.
- Do not route to closed-mother repair stale task unless the mother side closed, repaired, and re-entered a previous task without scanning.
- Do not diagnose scanner/RFID first when the source analysis names route order and destination layer synchronization.
- Do not treat both-side JOB display as a generic UI refresh issue until feeder metadata and cache recalculation are checked.

## Confirmed Examples

- `minisort-test-pt-0024`: source analysis says split efficiency optimization changed parcel delivery order after the parcel reached the lift module, but the feeder-side parcel order number and destination track/layer were not updated. Cache recalculation then incorrectly redistributed the order, causing both child and mother sides to display the same JOB. Screenshot shows both operation desks on SKU `123455` with inconsistent quantities.

## Unresolved Examples

- `minisort-test-pt-0024`: local evidence lacks raw logs, cache/DB snapshots, controller logs, source diff, and post-fix retest. Source text provides the analysis and resolution, while screenshot only confirms the visible UI symptom.

## Specialist Routing

- Start with `scheduler-traffic` for split-line cache ownership, in-transit station marking, and JOB redistribution.
- Add `embedded-software` for route optimization, feeder metadata update ordering, and regression tests.
- Add `vision-media` only to confirm the UI screenshot state.
