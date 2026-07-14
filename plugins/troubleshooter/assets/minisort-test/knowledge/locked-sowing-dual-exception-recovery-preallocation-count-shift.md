# Locked-Sowing Dual Exception Recovery Shifts Preallocated Count

source_set: `minisort-test-pt-0049`
case_count: 1 locked-sowing dual-station exception recovery case
status: runtime routing rules for Mini Plus locked-sowing mode where both stations enter exception handling, the first recovered side gains one deliverable unit, the later recovered side loses one, and total quantity remains correct

## Symptoms

- Mini Plus production mode has two stations in locked-sowing mode for the same SKU.
- Both stations have exception popups at nearly the same time.
- Station 1 exception is processed first, then station 2.
- Expected station locked counts remain `0/2` and `0/8`.
- Actual final counts become `0/3` and `0/7`.
- UI may show `锁定条码可投递数量发生变化` after recovery.
- The sum of both stations stays correct, but the ownership split is wrong.

## Fault Tree

1. Confirm the locked-sowing dual-station recovery precondition.
   - Case `minisort-test-pt-0049` source says both stations are in locked-sowing mode.
   - Video `frame-080.0s.jpg` shows both stations with exception popups.
2. Confirm this is post-exception recovery, not initial allocation.
   - Source says single-side exception recovery updates normally.
   - Source says the problem appears when both feeders trigger exceptions and are processed sequentially.
3. Compare station ownership before and after recovery.
   - Video `frame-095.0s.jpg` shows station 1 `0/2`, station 2 `0/8`.
   - Video `frame-145.0s.jpg` shows station 1 `0/3`, station 2 `0/7`.
4. Preserve semantic counters, not just total arithmetic.
   - Source says both sides' summed delivery quantity is accurate.
   - The defect is that the first processed side becomes total delivery quantity minus the later side's quantity while the later side still has an in-transit unit.
5. Check pre-allocation handling.
   - Source resolution says both sides should get a pre-allocated quantity when the allocation API is called.
   - A parcel reaching the grid should deduct pre-allocated quantity automatically.
   - Exception recovery should roll deliverable quantity directly back to pre-allocated quantity.

## Diagnostic Rules

- If final counts shift from expected `0/2 + 0/8` to `0/3 + 0/7`, route to dual exception recovery/pre-allocation before generic in-transit allocation.
- Total quantity equality is not proof of correctness; station ownership must remain stable across exception recovery.
- During recovery, preserve per-station `preAllocatedQty`, in-transit quantity, completed quantity, abnormal quantity, and station ownership.
- Do not recompute the first recovered station as `total - laterSideCurrentQty` while the later side still has a parcel in transit.
- Treat `锁定条码可投递数量发生变化` as a locked-sowing account/cache update signal that requires before/after station-count comparison.

## Evidence Needed

- Frontend/backend logs for both exception popups, recovery clicks, allocation API calls, and station cache refresh.
- Cache/DB snapshots for total quantity, pre-allocated quantity, in-transit quantity, abnormal quantity, completed quantity, `siteUuid`, and locked-sowing flags.
- Source diff showing pre-allocation storage and rollback behavior.
- Post-fix retest proving dual exception recovery preserves `0/2` and `0/8` while still deducting pre-allocation after grid delivery.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0049-CstlwAP7miSFDFkOnGMcmPCensf-2026-03-31-Mini-Plus-扫描同一SKU锁定播种模式下两站点都存在异常-异常处理后先处理异常的那侧数据会-1.md`.
- Local video: `assets/minisort-test-pt-0049/001-source-CDHJbiragoZUT0xMtmWcu3ncn3c.mp4`, 148.235s H.264/AAC MP4, 2560x1486, 32.3 MB.
- Extracted frames: `/tmp/minisort-test-pt-0049-frames/frame-080.0s.jpg`, `frame-095.0s.jpg`, `frame-100.0s.jpg`, `frame-120.0s.jpg`, `frame-145.0s.jpg`, and `contact-sheet.jpg`.
- Search terms: `minisort-test-pt-0049`, `两站点都存在异常`, `先处理异常`, `异常处理后先处理异常的那侧数据会+1`, `0/2`, `0/8`, `0/3`, `0/7`, `预分配数量`, `在途量`, `锁定条码可投递数量发生变化`.

## Likely Causes

- Exception recovery recalculates one station from aggregate remaining quantity instead of restoring that station's own pre-allocation.
- The later recovered side still has an in-transit unit, so the earlier recovered side receives one extra unit when the system computes `total - laterSideQty`.
- Pre-allocation is not stored or not used as the recovery rollback source of truth.

## Exclusion Checks

- Do not route this to scanner failure just because station 2 has `扫码失败:111112`; the primary symptom is locked-count ownership shift.
- Do not route to `locked_sowing_allocation_in_transit_count_not_excluded` unless the symptom is allocation-time `0/37` vs `0/38` while another side has an in-transit parcel.
- Do not route to WRS return-box timeout or batch exception branches unless evidence includes WRS return-box detail counters.
- Do not call the case fixed by total arithmetic equality; station-specific ownership is the invariant.
- Exclude this branch only after proving no dual exception recovery happened or after logs show each side restored from its own pre-allocation.

## Confirmed Examples

- `minisort-test-pt-0049`: two Mini Plus locked-sowing stations both enter exception handling. The source expects `0/2` and `0/8`; after processing station 1 first and station 2 second, final video evidence shows `0/3` and `0/7`, with `锁定条码可投递数量发生变化`. Source analysis says the first side is calculated from total delivery quantity minus the later side's quantity because an in-transit unit remains on the later side. Resolution is to maintain per-side pre-allocation and roll recovery back to that value.

## Unresolved Examples

- `minisort-test-pt-0049`: no raw logs, DB/cache snapshots, source diff, automated regression test, or post-fix retest is local.

## Specialist Routing

- Start with `scheduler-traffic` for locked-sowing station ownership, allocation API semantics, and in-transit/pre-allocation counters.
- Add `embedded-software` for frontend/backend code paths, cache updates, and recovery formula review.
- Add `vision-media` for UI video/frame confirmation.
