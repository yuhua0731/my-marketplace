# Locked-sowing Trash-bin Mission Barcode Filter Missing

source_set: `minisort-test-pt-0029`
case_count: 1 Mini Plus locked-sowing cross-barcode abnormal-mouth mission count case
status: runtime routing rules for locked-sowing scans that fail because abnormal-mouth / trash-bin mission counting is not filtered by the scanned barcode

## Symptoms

- Mini Plus same-SKU locked-sowing mode is active.
- Operator scans barcode `111116`.
- Expected: scan succeeds because barcode `111116` has no unhandled abnormal-mouth parcel.
- Actual/source symptom: scan fails with `有多件投递未处理的异常口任务，请先处理再开启投递`.
- Another barcode, `111112`, has an unhandled multi-piece abnormal-mouth task.
- Local UI evidence shows `111112` has `异常口未处理商品(4)` on operation desk 2, while video frames show `111116` detail has `异常口未处理商品(0)`.

## Fault Tree

1. Confirm the blocked scan barcode.
   - The scan under diagnosis is `111116`.
   - The failure message is about unhandled multi-piece abnormal-mouth tasks.
2. Check whether the abnormal-mouth task belongs to another barcode.
   - Local screenshot shows barcode `111112` with 4 unhandled abnormal-mouth goods.
   - Video frame at `2026-04-02 15:16:39` shows barcode `111116` with abnormal-mouth unhandled goods `0`.
3. Inspect `countTrashBinMission` query scope.
   - Source visible analysis says the code was written wrong and queried all barcodes.
   - Source image alt identifies `countTrashBinMission` using `missionModel.count` and `missionModel.createMissionQuery(..., productBarcode, orderGroupUuid, isTrashBin: true, status in BUSY/READY)`.
4. Fault branch.
   - The abnormal-mouth mission count is not scoped tightly enough to the currently scanned `productBarcode`.
   - A pending abnormal-mouth task for `111112` incorrectly blocks locked-sowing scan of `111116`.
5. Fix branch.
   - Count trash-bin missions only for the current scanned barcode/order group/site context.
   - Do not use a global "any barcode has abnormal-mouth task" check to reject a different barcode.

## Diagnostic Rules

- When locked-sowing scan says there are unhandled multi-piece abnormal-mouth tasks, compare the blocked scan barcode with the barcode that actually owns the abnormal-mouth records.
- If current barcode has `异常口未处理商品(0)` but another barcode has abnormal-mouth tasks, suspect `countTrashBinMission` / trash-bin mission query scope.
- Preserve `productBarcode`, `orderGroupUuid`, `siteUuid`, `isTrashBin`, mission statuses `BUSY`/`READY`, and the scanned barcode shown in UI.
- The correct guard is per barcode and current order context; do not block all locked-sowing scans because any barcode has trash-bin missions.
- Treat the scanner as working if the UI opens the scanned barcode's SKU detail or records scan success; focus on backend validation/count query.

## Evidence Needed

- Raw frontend/backend logs for the `111116` scan and the rejection message.
- DB rows for trash-bin missions, including `productBarcode`, `orderGroupUuid`, `siteUuid`, `isTrashBin`, and status.
- Source diff proving `countTrashBinMission` now filters by current scanned barcode and order context.
- Post-fix retest proving `111116` can scan while `111112` still has unhandled abnormal-mouth goods.
- Original code screenshot for the `countTrashBinMission` diff is not local; only visible source alt text is local in the case markdown.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0029-Ofx5wl8DjinAPQk41CpcvKXenQH-2026-04-02-Mini-Plus-扫描同一SKU锁定播种模式下该条码无异常口包裹但是锁定播种扫码失败报存在有异常口包裹.md`.
- Local image: `assets/minisort-test-pt-0029/001-image-43247f19dc63.jpg`.
  - Shows barcode `111112`, `异常口未处理商品(4)`, operation desk 2 count `4`, `可投递量(194)`, current delivery count `4`, and remaining delivery count `48`.
- Local video: `assets/minisort-test-pt-0029/002-source-TCbmbFwceoO8hSxZpVscy8oXnAd.mp4`.
  - 14.372s H.264 MP4, 2560 x 1598.
  - AVFoundation frame at `0s` shows a `任务未找到` toast and scan records for `111112`.
  - AVFoundation frame at `8s` shows the operator selecting barcode `111116`.
  - AVFoundation frame at `14.2s` shows barcode `111116`, scan success toast, and `异常口未处理商品(0)`.
- Source-visible code clue: `countTrashBinMission`, `missionModel.count`, `missionCardScanQueryType`, `productBarcode`, `orderGroupUuid`, `isTrashBin: true`, `BUSY`, `READY`, and source note `写错代码了 查询了所有条码`.
- Search terms: `minisort-test-pt-0029`, `锁定播种`, `111116`, `111112`, `异常口未处理商品`, `有多件投递未处理的异常口任务`, `countTrashBinMission`, `missionCardScanQueryType`, `isTrashBin`, `查询了所有条码`.

## Likely Causes

- Trash-bin mission count was global or too broad, so any barcode's abnormal-mouth task blocked the current locked-sowing scan.
- The validation path mixed multi-piece abnormal-mouth task existence with the current barcode's locked-sowing scan eligibility.
- Less likely as primary cause: scanner hardware, because video shows barcode UI/scan handling, and the source analysis points to query code scope.

## Exclusion Checks

- Do not route to duplicate `add-barcode` unless logs show near-duplicate scan requests.
- Do not route to locked-sowing allocation/in-transit count mismatch unless quantities are off after allocation.
- Do not route to child abnormal-site cache unless abnormal-mouth ownership moves to the wrong side after redelivery/rescan.
- Do not treat a global abnormal-mouth task warning as valid until current `productBarcode` is matched against the trash-bin mission records.

## Confirmed Examples

- `minisort-test-pt-0029`: scan barcode `111116` was blocked by a message saying multi-piece abnormal-mouth tasks were unhandled, although source/video evidence shows `111116` has no abnormal-mouth goods and `111112` has unhandled abnormal-mouth goods. Source analysis says the code queried all barcodes.

## Unresolved Examples

- `minisort-test-pt-0029`: no raw logs, DB mission rows, original code screenshot file, source diff, automated regression test, or post-fix retest log is local.

## Specialist Routing

- Start with `scheduler-traffic` for locked-sowing validation, barcode/order group scope, and abnormal-mouth mission semantics.
- Add `embedded-software` for `countTrashBinMission` query implementation and regression tests.
- Add `vision-media` for UI screenshot/video confirmation.
