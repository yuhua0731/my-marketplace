# Same-SKU Split-line Closed Mother Repair Reopens Stale Zero Task

source_set: `minisort-test-pt-0022`
case_count: 1 Mini Plus same-SKU split-line role-switch recovery case
status: runtime routing rules for same-SKU split-line / multi-piece delivery where a repaired original mother side continues a previously closed task without scanning and causes the new mother data to become zero

## Symptoms

- Mini Plus production mode has both stations enabled for multi-piece delivery.
- Mother and child sides are sorting the same SKU.
- Mother side faults after completing some deliveries and then closes the task.
- Child side scans/continues the same SKU and should become the new mother after its current JOB boundary.
- After the original mother repairs the fault, it enters the previously closed split-line task without scanning.
- The new mother-side data becomes `0`.

## Fault Tree

1. Confirm same-SKU split-line role state.
   - In `minisort-test-pt-0022`, source steps explicitly involve mother and child sides sorting concurrently.
   - Local video frames show operation desks 1 and 2 in same-SKU multi-piece popup/fault flows.
2. Confirm mother-side close before repair.
   - Source says the mother side closes the task after fault.
   - This should remove that station from the active mother role for the closed split-line task.
3. Confirm intended role switch.
   - Child side should finish the current JOB, then stop next JOB because mother had a fault and close the split-line window.
   - Child side then becomes the new mother and can perform JOB `4`.
   - Original mother should become the new child only after scanning the same SKU and inheriting the highest not-started JOB.
4. Inspect stale task reopen.
   - Actual behavior is that the repaired original mother directly enters the previously closed split-line task without scanning.
   - Source says this leads to new mother data becoming `0`.
5. Distinguish the conflicting flow.
   - Source analysis says this scene collided with a separate flow: when both sides are delivering and one side reaches the "one more delivery can complete" timing, the last delivery completion with exception needs to reopen the delivery popup.
   - That branch is valid only for still-active task ownership; it must not be reused for a closed-mother role-switch recovery.

## Evidence Needed

- Frontend/backend logs for close-task, repair, scan, popup reopen, and role-switch events.
- Cache/DB snapshots for active mother site, child site, closed task id, active split-line task id, popup cache, and current JOB ownership.
- Code diff for branch separation between last-delivery abnormal popup reopen and closed-mother role-switch recovery.
- Post-fix retest proving the repaired original mother must scan and becomes a child rather than reopening the closed task.
- UI video or logs showing the new mother data remains nonzero after role switch.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0022-JCszwUMmsizmCNk3O9KcGRVLn9g-2026-03-26-Mini-Plus-扫描同一SKU拆行模式下母侧关闭任务修复故障后出现异常.md`.
- Local video: `assets/minisort-test-pt-0022/001-source-Od3nbj7inoBPHixWgRtcG5mUn13.mp4`.
- Extracted frames:
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-00.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-05.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-10.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-15.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-20.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-25.0s.jpg`
  - `training/minisort-test/evidence-frames/minisort-test-pt-0022/frame-30.0s.jpg`
- Search terms: `母侧关闭任务`, `母侧修复故障`, `未扫码直接进行之前关闭的拆行任务`, `新的母侧数据都为0`, `重新打开投递弹窗`, `当前未开始的最高JOB任务`, `role switch`, `closed split-line task`.

## Likely Causes

- The repaired original mother station reuses stale closed task state.
- A popup-reopen branch intended for active last-delivery abnormal recovery is applied to a closed-mother role-switch path.
- Role ownership/cache is not reset or re-bound before the repaired station rejoins.
- Quantity display for the new mother is calculated from stale/closed task state and becomes zero.

## Exclusion Checks

- Do not route to lift-module double-count unless source/logs show lift parcels duplicated in feeder and robot in-transit quantity.
- Do not route to duplicate `add-barcode` unless repeated scan API calls appear within milliseconds.
- Do not route to LockMission/order-group missing unless logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP` or mission creation failure.
- Do not diagnose scanner/RFID hardware when the repaired station enters a closed task without a scan; this is a state/role ownership bug.
- Do not treat a popup reopening as automatically correct; first prove the task was still active and owned by that station.

## Confirmed Examples

- `minisort-test-pt-0022`: mother and child sides sort same-SKU tasks. After mother side faults and closes the task, child side scans the SKU. Expected role switch makes the child the new mother and the original mother a new child after scanning. Actual behavior is that the repaired original mother enters the previously closed split-line task without scanning, causing the new mother data to become `0`. Source analysis says this incorrectly reused the last-delivery abnormal popup-reopen flow.

## Unresolved Examples

- `minisort-test-pt-0022`: local evidence lacks raw logs, cache/DB snapshots, code diff, automated regression, and post-fix retest. Video frames support the UI flow but do not prove backend role/cache state by themselves.

## Specialist Routing

- Start with `scheduler-traffic` for split-line task ownership, mother/child role transition, close-task semantics, and popup reopen gates.
- Add `embedded-software` for frontend/backend state-machine branch separation and regression tests.
- Add `vision-media` for UI/video frame confirmation only.
