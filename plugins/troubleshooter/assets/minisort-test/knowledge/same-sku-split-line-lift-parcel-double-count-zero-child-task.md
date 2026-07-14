# Same-SKU Split-line Lift-module Parcel Double-count Makes Child Task Zero

source_set: `minisort-test-pt-0019`
case_count: 1 Mini Plus same-SKU split-line quantity-cache case
status: runtime routing rules for same-SKU split-line / multi-piece delivery where mother-side completion makes the child-side inherited JOB display as zero because a lift-module parcel is counted twice in in-transit quantity

## Symptoms

- Mini Plus production mode has both stations enabled for multi-piece delivery.
- Both stations operate the same SKU in split-line mode.
- Mother side scans SKU such as `111111` and opens JOB options like `4`, `3`, and `1`.
- Child side inherits later JOBs after the mother side partially delivers.
- After mother side completes its current JOB and closes the popup, the child-side popup remains but the inherited JOB's task data displays as `0`.

## Fault Tree

1. Confirm same-SKU split-line state.
   - In `minisort-test-pt-0019`, station 1 is the mother side and station 2 is the child side.
   - Source steps use SKU `111111` with JOB quantities `4`, `3`, and `1`.
   - Local video frames show both operation desks in `当前分拣sku详情` popups for `111111`.
2. Confirm the boundary sequence.
   - Mother side delivers JOB `4` twice.
   - Child side scans the same SKU and inherits JOB `3`.
   - Child completes JOB `3` and inherits JOB `1`.
   - Mother side then completes JOB `4`.
3. Inspect split-line quantity formula.
   - Source formula: `可投递量 = 总量 - 已完成量 - 在途量`.
   - Source formula: `在途量 = 供包机上 + 机器人上数量`.
4. Inspect lift-module parcel ownership.
   - Source JSON shows a `111111` parcel on the lift module with `siteUuid: M123-SITE-1`, `trackName: HT2`, destination `M123-WALL-B-0-2-2`, and shuttle `M003L`.
   - Source analysis says the lift-module parcel is equivalent to a robot-side in-transit parcel.
   - The feeder-side quantity already includes lift-module parcels.
5. Identify double count.
   - If the same lift-module parcel is counted in feeder quantity and robot/in-transit quantity, one physical parcel is deducted twice.
   - The child-side inherited JOB can therefore display as `0` even though it should continue.

## Evidence Needed

- Raw backend logs for split-line cache calculation around the mother-side JOB completion and child-side popup refresh.
- DB/cache snapshots showing total quantity, completed quantity, feeder-side quantity, lift-module quantity, robot/shuttle quantity, and child inherited JOB.
- Query/code path defining whether feeder-side quantity includes lift-module parcels.
- Source diff proving lift-module parcels are filtered from the duplicated bucket.
- Post-fix retest where the same sequence leaves child-side JOB `1` deliverable instead of `0`.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0019-R0Kzw4lewi49N6kl6becR690nKb-2026-03-25-Mini-Plus-扫描同一SKU拆行模式下母侧完成任务后子侧任务的任务展示为0.md`.
- Local video: `assets/minisort-test-pt-0019/001-source-U1cjb53WroPsrQxKUr1c1LwVncc.mp4`.
- Extracted frames:
  - `training/minisort-test/evidence-frames/minisort-test-pt-0019/frame-00.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0019/frame-05.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0019/frame-10.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0019/frame-15.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0019/frame-20.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0019/frame-25.0s.jpg`
- Search terms: `minisort-test-pt-0019`, `111111`, `JOB为4`, `JOB为3`, `JOB为1`, `拆行计算缓存`, `在途量`, `供包机上`, `机器人上数量`, `提升模组上的包裹`, `过滤掉提升模组上的包裹`, `M003L`, `M123-WALL-B-0-2-2`.

## Likely Causes

- Split-line cache subtracts a broad feeder-side quantity that already includes parcels on the lift module.
- The same lift-module parcel is also added as robot-side / shuttle in-transit quantity.
- The duplicated in-transit deduction makes the child-side inherited JOB count fall to zero.
- The UI then displays a stale or impossible child task instead of allowing normal continuation.

## Exclusion Checks

- Do not route to same-SKU popup cache-key mismatch unless station 2 scan succeeds but the popup never opens.
- Do not route to duplicate `add-barcode` unless logs show repeated scan/add-barcode calls within milliseconds.
- Do not route to LockMission/order-group missing unless the popup closes and logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP`.
- Do not route to locked-sowing allocation branches; this is split-line/multi-piece delivery, not locked sowing.
- Do not diagnose scanner hardware when the source formula and JSON point to cache arithmetic and lift-module ownership.

## Confirmed Examples

- `minisort-test-pt-0019`: mother side operates SKU `111111` with JOB `4`; child side inherits JOB `3` and then JOB `1`. After mother side completes JOB `4`, child-side JOB `1` data displays as `0`. Source JSON shows a same-SKU parcel on the lift module, and source analysis says lift-module quantity was counted both in feeder-side and robot-side in-transit buckets. Resolution is to filter lift-module parcels during split-line cache calculation.

## Unresolved Examples

- `minisort-test-pt-0019`: local evidence lacks raw backend logs, cache/DB snapshots, code diff, automated regression, and post-fix retest. Video frames support the UI split-line count context; formula/root-cause proof comes from source analysis.

## Specialist Routing

- Start with `scheduler-traffic` for same-SKU split-line ownership, inherited JOB state, and quantity-cache formula.
- Add `embedded-software` for cache query/code review and regression tests around lift-module filtering.
- Add `vision-media` for UI video/frame confirmation only.
