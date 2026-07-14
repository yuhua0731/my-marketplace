# WRS Multi-piece Timeout Partially Rolls Back On-the-way Count

source_set: `minisort-test-pt-0027`
case_count: 1 WRS multi-piece in-transit timeout rollback case
status: runtime routing rules for WRS return-box detail counters where a multi-piece scan adds several on-the-way parcels, no parcel lands in the box, and timeout rollback restores only one item instead of all in-transit quantity

## Symptoms

- M111 WRS / MiniSort test flow activates a return-box order and feeds parcels by scanning.
- Each successful scan automatically increases `在途中数量` / on-the-way delivery count.
- If the parcel does not land in the box, after about 4 minutes WRS should add the on-the-way quantity back to `剩余投递数量`.
- In multi-piece delivery, not all in-transit quantity is restored.
- Observed transition for `upc002`: `剩余投递数量 / 在途中数量` changes from `24 / 8` to `25 / 7`, so only 1 item was restored while 7 remain in transit.

## Fault Tree

1. Confirm the WRS counter symptom.
   - The return-box detail table has `计划数量`, `剩余投递数量`, `在途中数量`, `已录入数量`, and `异常数量`.
   - Local screenshot `001-image-ef36aba9f353.jpg` shows `upc002`: plan `50`, remaining `24`, on-the-way `8`, recorded `18`, abnormal `0`.
   - Local screenshot `002-image-df0be4be6102.jpg` shows `upc002`: plan `50`, remaining `25`, on-the-way `7`, recorded `18`, abnormal `0`.
2. Distinguish timeout rollback from exception handling.
   - Source text says if a parcel does not fall into the box, after 4 minutes the on-the-way quantity should be added back to remaining delivery quantity.
   - This is not a batch exception flow and does not show negative remaining.
3. Inspect multi-piece rollback cardinality.
   - Expected rollback should match the timed-out in-transit quantity for the scan/batch.
   - Actual rollback only changes by 1 despite multi-piece in-transit quantity being 8 before rollback.
4. Check whether timeout logic is item-based while the UI/business operation is multi-piece.
   - A single timer/job may decrement only one `on_the_way_quantity` even when the scan or delivery operation reserved multiple units.
   - The code fix is not local, but source says the issue was resolved by code change.

## Diagnostic Rules

- For WRS return-box counters after scan/feed timeout, compare before/after `剩余投递数量`, `在途中数量`, `已录入数量`, and `异常数量` for the same barcode row.
- In multi-piece mode, rollback must preserve count conservation for the whole timed-out quantity, not only one item.
- Route `24/8 -> 25/7`-style transitions to timeout rollback cardinality before batch exception accounting, scanner hardware, or robot dispatch.
- Check whether the timeout task stores quantity/count, or only stores a parcel/event id that maps to quantity `1`.
- Verify that all timed-out in-transit units are either restored to remaining quantity, converted to abnormal, or tied to still-live physical delivery proof.

## Evidence Needed

- Raw WRS logs around scan success, on-the-way increment, 4-minute timeout, and rollback.
- API/DB snapshots before and after timeout for return-box detail rows.
- Source code diff for the timeout rollback fix.
- Whether multi-piece scan creates one logical parcel record with quantity > 1 or several parcel records.
- Post-fix retest showing all in-transit quantity returns to remaining quantity when parcels do not land in the box.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0027-OdCbwx1PEiuUL5k49TpcpYkfnXc-2026-04-14-WRS系统供包时在途中数量没有全部扣减.md`.
- Local image: `assets/minisort-test-pt-0027/001-image-ef36aba9f353.jpg`.
  - 1598 x 938 JPEG.
  - Shows return-box detail list with `upc002`: plan `50`, remaining delivery `24`, on-the-way `8`, recorded `18`, abnormal `0`.
- Local image: `assets/minisort-test-pt-0027/002-image-df0be4be6102.jpg`.
  - 1294 x 768 JPEG.
  - Shows return-box detail list with `upc002`: remaining delivery `25`, on-the-way `7`, recorded `18`, abnormal `0`, highlighted by red box.
- Search terms: `minisort-test-pt-0027`, `WRS系统供包时在途中数量没有全部扣减`, `M111WRS`, `退货箱详情列表`, `upc002`, `剩余投递数量`, `在途中数量`, `已录入数量`, `异常数量`, `24-8`, `25-7`, `4分钟`, `多件投递`, `扫码成功`, `没有落箱`, `扣减`, `回滚`, `timeout`, `on_the_way_quantity`, `remaining_delivery_quantity`.

## Likely Causes

- Timeout rollback logic was written for single-piece delivery and restores only one in-transit unit per timeout event.
- Multi-piece scan/feed increments `on_the_way_quantity` by more than one, but the timeout rollback path lacks the same quantity.
- The return-box detail counters stay arithmetically conserved but semantically wrong: `remaining + on-the-way + recorded + abnormal` still equals plan, while seven timed-out units remain stuck in transit.

## Exclusion Checks

- Do not route to WRS batch exception negative remaining unless the flow includes shortage/exception handling or `remaining=-1`.
- Do not diagnose scanner/RFID hardware first when UI counters already show successful scan and on-the-way increments.
- Do not diagnose robot dispatch first unless logs prove a valid still-live physical delivery for the remaining in-transit quantity.
- Do not accept total count equality as proof; verify the semantic state of `在途中数量` after timeout.

## Confirmed Examples

- `minisort-test-pt-0027`: WRS return-box detail row `upc002` has plan `50`. Before timeout rollback it shows remaining `24`, on-the-way `8`, recorded `18`, abnormal `0`; after the timeout path it shows remaining `25`, on-the-way `7`, recorded `18`, abnormal `0`. Source says multi-piece delivery did not add all on-the-way quantity back to remaining, and the issue was resolved by code change.

## Unresolved Examples

- `minisort-test-pt-0027`: local evidence lacks raw logs, DB/API snapshots, source diff, exact quantity model, and post-fix retest proof.

## Specialist Routing

- Start with `scheduler-traffic` for WRS return-box detail counters, scan/feed timeout, and quantity rollback semantics.
- Add `embedded-software` only if WCS/device callbacks still claim a live parcel after WRS timeout.
- Add `vision-media` for UI screenshot inspection and before/after counter comparison.
