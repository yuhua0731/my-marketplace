# Same-SKU Split-line Child Last Parcel Lift Recovery Inherits Mother Partial Quantity

source_set: `minisort-test-pt-0023`
case_count: 1 Mini Plus same-SKU split-line / multi-piece recovery case
status: runtime routing rules for child-side current-JOB last-parcel lift-module exception recovery where the child task closes and inherits part of the mother-side current JOB quantity

## Symptoms

- Mini Plus production mode has both stations enabled for multi-piece delivery.
- Mother and child sides are sorting the same SKU.
- Child side reaches the last parcel of its current JOB.
- A lift-module exception occurs on that child-side last parcel.
- After lift-module abnormal recovery, the child task is closed instead of resuming the same JOB.
- The child side inherits part of the mother-side current JOB quantity.

## Fault Tree

1. Confirm same-SKU split-line and child-side last-parcel trigger.
   - In `minisort-test-pt-0023`, source steps explicitly say the child side faults while delivering the current JOB's last parcel.
   - Local frames show both stations in same-SKU UI for SKU `111116`.
2. Confirm lift-module recovery boundary.
   - The triggering abnormal state is lift-module failure/recovery, not a normal scan retry or mother-side close.
   - The interrupted parcel should remain associated with the child-side current JOB until recovery resolves it.
3. Inspect task close.
   - Actual source result says the current task is closed.
   - A close at this point can detach the child side from its interrupted JOB before the abnormal last parcel is reconciled.
4. Inspect inherited mother quantity.
   - Source says the child inherits part of the mother-side current JOB quantity.
   - Frame 25.0s shows a next-delivery quantity prompt for `6` while the peer station still shows current/remaining `6/6`, supporting a quantity inheritance symptom.
5. Separate nearby same-SKU branches.
   - This is not the mother-closed repair stale-task branch unless the mother explicitly closed and repaired.
   - This is not the lift-parcel double-count branch unless logs/source show lift parcel counted in both feeder and robot in-transit buckets.

## Evidence Needed

- Frontend/backend logs for lift exception, exception recovery, task close, task inheritance, and quantity recalculation.
- Lift-module controller logs for the abnormal last parcel.
- Cache/DB snapshots for child current JOB id, mother current JOB id, abnormal parcel id, closed task id, and inherited quantity source.
- Source analysis or code diff showing the recovery branch.
- Post-fix retest proving child resumes its interrupted JOB and does not inherit mother partial quantity.

## Logs And Files To Inspect

- Case body: `cases/needs-assets/minisort-test/0023-YdEHwRjoWiKhaekyISRcek0qnae-2026-03-26-Mini-Plus-扫描同一SKU拆行模式下子侧当前JOB最后一件出现故障修复后数据异常.md`.
- Local video: `assets/minisort-test-pt-0023/001-source-Z1kRbuTeAomzcAxsIEiczoyXn5d.mp4`.
- Extracted frames:
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-00.0s.png`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-05.0s.png`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-10.0s.png`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-15.0s.png`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-20.0s.png`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-25.0s.png`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0023/frame-30.0s.png`
- Search terms: `子侧当前JOB最后一件`, `提升模组故障`, `提升模组异常恢复`, `当前任务被关闭`, `继承了母侧当前JOB的部分数量`, `接下来投递的商品数量为`, `111116`, `child last parcel`, `inherits mother quantity`.

## Likely Causes

- Lift-module recovery closes the child-side current task before the abnormal last parcel is reconciled.
- Same-SKU split-line cache rebinds the child side to the mother current JOB after recovery.
- Current JOB ownership is inferred from the peer station instead of the interrupted child-side abnormal parcel.
- Quantity recomputation uses mother-side current JOB residual quantity as the child-side next quantity.

## Exclusion Checks

- Do not route to closed-mother stale task unless source/logs show the mother side closed the task, repaired, and directly re-entered an old task without scanning.
- Do not route to lift-module double-count unless source/logs show lift-module parcels are counted in both feeder-side and robot-side in-transit buckets.
- Do not route to duplicate `add-barcode` unless repeated scan API calls occur within milliseconds.
- Do not route to LockMission/order-group missing unless logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP` or mission creation failure.
- Do not diagnose scanner/RFID first when the trigger is lift-module abnormal recovery at the child current JOB last parcel.

## Confirmed Examples

- `minisort-test-pt-0023`: source says child side faults on the current JOB's last parcel due to lift-module failure. Expected behavior is mother side continues sorting and child side resumes the abnormal last-parcel JOB after recovery. Actual behavior is current task closure and inheritance of part of the mother current JOB quantity. Local video frames show same-SKU UI for SKU `111116` and a recovery-time quantity prompt consistent with the inherited quantity symptom.

## Unresolved Examples

- `minisort-test-pt-0023`: local evidence lacks backend/frontend logs, lift-module controller logs, DB/cache snapshots, source analysis, code diff, automated regression, and post-fix retest. Root cause remains likely rather than confirmed.

## Specialist Routing

- Start with `scheduler-traffic` for split-line task ownership, current JOB state, task close, and peer quantity inheritance.
- Add `embedded-software` for lift recovery state-machine branch and cache rebinding implementation.
- Add `vision-media` for UI/video frame confirmation only.
