# Locked-sowing Close-site Clear-pool Feedback Order

source_set: `minisort-test-pt-0045`
case_count: 1 Mini Plus locked-sowing station-close inheritance case
status: runtime routing rules for same-SKU locked-sowing cases where closing one station clears or unlocks the other station instead of transferring remaining quantity

## Symptoms

- Mini Plus same-SKU locked-sowing mode is active on both operation stations.
- One station enters exception/close-task handling after partial delivery.
- Expected: the still-active station receives a popup that the other station closed sorting, and the closed station's remaining sorting quantity is merged into the current station.
- Actual/source symptom: after one locked-sowing station is closed, the other station also closes or becomes unlocked instead of inheriting the remaining quantity.
- Local video frames show both stations initially locked with barcode `111116` and supply status `0/48`; the final frame shows a `锁定条码可投递数量发生变化` toast and operation station 2 no longer in locked-sowing state.

## Fault Tree

1. Confirm the two-station locked-sowing precondition.
   - Both stations should be in same-SKU locked-sowing mode before closing one side.
   - Preserve both stations' locked/unlocked toggles and current supply counts.
2. Check the close-task transition.
   - Source scenario: station 1 delivered `1/2`, station 2 delivered `2/18`, then the task was closed after an exception.
   - Expected behavior is remaining quantity inheritance, not closing the peer station.
3. Inspect product barcode pool cleanup and feedback order.
   - Source resolution says to first loop through both stations and execute `clearProductBarcodePool`, then execute `feedLockModelBack`.
   - Code screenshot shows old logic clearing a station barcode pool and immediately calling `feedLockModelBack(barcodePool)` inside the same site loop.
   - Code screenshot shows the corrected shape: collect `{ conveyor, barcodePool }` in `feedBackList`, finish clearing all station `productBarcodePool` values, then loop `feedBackList` and call `conveyor.feedLockModelBack(barcodePool)`.
4. Fault branch.
   - Interleaving clear and feedback creates order-dependent data dependency between station barcode pools.
   - The first station feedback can run while another station's pool or locked state is not yet normalized, so the peer side is closed/unlocked instead of inheriting the remaining quantity.
5. Fix branch.
   - Make cleanup two-phase: clear all station barcode pools first, then perform locked-mode feedback/merge.
   - Regression-test one-side close with the peer station still locked, verifying the peer receives inherited quantity and remains locked as intended.

## Diagnostic Rules

- When one locked-sowing station closes and the other station also closes/unlocks, inspect the ordering between `clearProductBarcodePool` and `feedLockModelBack`.
- Do not diagnose scanner hardware or barcode recognition when scan records already show the same SKU and the symptom appears during station-close/feedback handling.
- Treat `锁定条码可投递数量发生变化` as a locked-sowing cache/accounting transition signal; compare station locked state and inherited quantity before and after the close.
- The key implementation check is whether all station `productBarcodePool` values are cleared before any `feedLockModelBack` call is allowed to merge/return locked quantity.
- Preserve `siteUuid`, station locked-mode flags, `productBarcodePool`, `barcodePool`, `feedBackList`, and before/after supply counts.

## Evidence Needed

- Raw frontend/backend logs for the station close, exception handling, barcode-pool clear, and feedback calls.
- Cache/DB snapshots for both stations' `productBarcodePool`, locked barcode, locked quantity, remaining quantity, and station locked-mode flags before and after close.
- Source diff proving `clearProductBarcodePool` is completed for all stations before `feedLockModelBack`.
- Post-fix retest showing one station can close while the other station stays locked and receives inherited remaining quantity.
- Exact source code file path/function name is not local; the local code screenshot and source markdown visible alt text are the available evidence.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0045-IhUmw45oQi4cWkkcLhkc862Unmh-2026-03-30-Mini-Plus-扫描同一SKU锁定播种模式下关闭一侧任务另一侧不会自动继承.md`.
- Local image: `assets/minisort-test-pt-0045/001-image-87484b11ad2d.png`.
  - Shows old loop calling `site.conveyor.clearProductBarcodePool()` and then `await site.conveyor.feedLockModelBack(barcodePool)` inside the same site branch.
  - Shows corrected two-phase logic with comments saying to clear all stations' barcode pools before unified `feedLockModelBack`; collects `{ conveyor, barcodePool }` into `feedBackList`.
- Local video: `assets/minisort-test-pt-0045/002-source-H3lObFltvo7EJuxxccrcpPiwnph.mov`.
  - 18.067s QuickTime/H.264 MOV, 960 x 540.
  - AVFoundation frame at `0s`/`2s` shows operation stations 1 and 2 both in locked-sowing mode, barcode `111116`, scan records, and `0/48`.
  - AVFoundation frame at `17.9s` shows toast `锁定条码可投递数量发生变化` and station 2 displayed as unlocked / not locked-sowing.
- Source-visible resolution: `先循环一遍执行clearProductBarcodePool，再进行feedLockModelBack的操作`.
- Search terms: `minisort-test-pt-0045`, `关闭一侧任务`, `另一侧不会自动继承`, `clearProductBarcodePool`, `feedLockModelBack`, `feedBackList`, `productBarcodePool`, `锁定条码可投递数量发生变化`.

## Likely Causes

- Locked-sowing station-close cleanup performs feedback before all station barcode pools are cleared, causing order-dependent cache reuse.
- The peer station is treated as also closed/unlocked because feedback sees stale or partially cleared product barcode pool state.
- Less likely as primary cause: scanner/RFID hardware, because the failure occurs after station close and source code evidence points to cleanup/feedback sequencing.

## Exclusion Checks

- Do not route to trash-bin mission barcode filtering unless the symptom is a scan blocked by abnormal-mouth tasks for another barcode.
- Do not route to locked-sowing allocation/in-transit count mismatch unless the symptom is a quantity split mismatch during allocation.
- Do not route to dual-exception preallocation count shift unless both stations enter exception handling and final counts shift while both remain active.
- Do not accept a one-station close as successful until the peer station's locked mode and inherited remaining quantity are checked after feedback.

## Confirmed Examples

- `minisort-test-pt-0045`: source says station 1 delivered `1/2`, station 2 delivered `2/18`, then one side closed after an exception. Expected remaining quantity inheritance on the other station, but the other side also closed/unlocked. Source analysis says the code should clear all station barcode pools before running `feedLockModelBack`.

## Unresolved Examples

- `minisort-test-pt-0045`: no raw logs, cache snapshots, exact source file path/function name, automated regression, source diff, or post-fix retest video is local.

## Specialist Routing

- Start with `scheduler-traffic` for locked-sowing close-task state, remaining quantity inheritance, and station ownership.
- Add `embedded-software` for code ordering around `clearProductBarcodePool`, `productBarcodePool`, `feedBackList`, and `feedLockModelBack`.
- Add `vision-media` for before/after locked-state and toast confirmation from local video frames.
