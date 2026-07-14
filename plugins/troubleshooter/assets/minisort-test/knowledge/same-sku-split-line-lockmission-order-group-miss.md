# Same-SKU Split-line LockMission Misses Order Group

source_set: `minisort-test-pt-0020`
case_count: 1 Mini Plus same-SKU split-line LockMission/order-group case
status: runtime routing rules for same-SKU split-line or multi-piece delivery where the mother-side popup closes, child side receives jobs, a parcel remains on the lift, and mission creation fails with `ORDER_NOT_FOUND_IN_ORDER_GROUP`

## Symptoms

- Mini Plus / MiniSort production mode has two stations enabled for multi-piece delivery.
- Operators scan the same SKU in split-line mode and throw parcels from the mother-side station.
- During mother-side delivery, the split-line popup closes unexpectedly.
- The child side receives all mother-side jobs.
- A parcel remains on the lift module and no robot comes to receive it.
- The UI only shows an unknown error.

## Fault Tree

1. Confirm the business precondition.
   - Same SKU split-line or multi-piece delivery is active on both stations.
   - Mother side and child side share or transfer job ownership.
   - There is an in-flight parcel on the conveyor or lift when the popup closes.
2. Inspect order split and manual confirmation.
   - Local log screenshot shows `begin send orderSplitMsg data`.
   - It also shows `POST /api/order/manual-confirm-sort-specification HTTP/1.1` returning `200`.
3. Inspect parcel and mission lock flow.
   - The screenshot shows `parcel arrive`, `OnParcelArriveEvent`, and `parcel begin leave` for `M123-SITE-2-CONVEYOR`.
   - Mission creation enters `matchSpecialMultiBarcode` for barcode `111113`.
   - Logs show `mission-model: lock mission` and `product.productBarcodeList`.
4. Compare the current busy order group with the order query.
   - The screenshot shows `busyOrderGroup: 260325130824` and `siteUuid: M123-SITE-2`.
   - The failing query is filtered by `orderGroupUuid: 260325130824`, barcode `111113`, `needSerialNo`, and match fields.
5. Confirm the failure signature.
   - Logs show `order-model: errorReturn ORDER_NOT_FOUND_IN_ORDER_GROUP`.
   - Logs show `mission-model: create mission fail ... code: "ORDER_NOT_FOUND_IN_ORDER_GROUP"`.
   - Logs show conveyor-side `create mission fail` for barcode `111113`.

## Diagnostic Rules

- For same-SKU split-line popup auto-close with parcel stuck on the lift, inspect mission locking before mechanical lift, robot dispatch, or scanner hardware.
- Treat `ORDER_NOT_FOUND_IN_ORDER_GROUP` during `matchSpecialMultiBarcode` as an order-group/cache ownership mismatch until disproven.
- Preserve the tuple `siteUuid`, `busyOrderGroup.uuid`, `orderGroupUuid`, `barcode`, `parcel uuid`, `targetParcel`, and mission query type.
- Check whether the mother-to-child split transferred all jobs while an in-flight mother-side parcel still needs a mission.
- Check whether the valid-order query is too narrow after split-line transfer: barcode exists, but no valid order remains in the current order group for that site.
- Recovery should account for physical parcel state: a parcel left on the lift must not be lost when UI ownership/popup state changes.

## Evidence Needed

- Raw central-control logs around `2026-03-25 14:34:46~14:35:20`, not only screenshots.
- Order/order-group/mission DB snapshots before and after `orderSplitMsg`.
- UI state or frontend logs showing why the split-line popup closed.
- Source code for `matchSpecialMultiBarcode`, `lock mission`, `findValidOrder`, and split-line cache transfer.
- Post-fix retest proving the child side receives the intended jobs while the in-flight lift parcel still creates or recovers a mission.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0020-Jgflw9n70icyagkIuNbctsbunjd-2026-03-25-Mini-Plus-扫描同一SKU拆行模式下母侧投递过程中突然弹窗关闭.md`.
- Local image: `assets/minisort-test-pt-0020/001-image-ddf8fbce6d73.jpg`.
  - 1440 x 1080 JPEG.
  - Shows a Mini Plus station with a parcel on the lift/feeding area and a green tower light; monitor is present but text is not readable enough for diagnostic fields.
- Local image: `assets/minisort-test-pt-0020/002-image-14a7439d5e25.png`.
  - 1920 x 774 PNG.
  - Shows `begin send orderSplitMsg data`, `POST /api/order/manual-confirm-sort-specification`, `matchSpecialMultiBarcode`, `busyOrderGroup: 260325130824`, `siteUuid: M123-SITE-2`, barcode `111113`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, and `create mission fail`.
- Search terms: `minisort-test-pt-0020`, `Mini Plus`, `扫描同一SKU`, `拆行模式`, `母侧`, `子侧`, `JOB`, `提升模组`, `Lockmission`, `LockMission`, `orderSplitMsg`, `manual-confirm-sort-specification`, `matchSpecialMultiBarcode`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, `create mission fail`, `busyOrderGroup`, `orderGroupUuid`, `M123-SITE-2-CONVEYOR`, `barcode: 111113`.

## Likely Causes

- Split-line order ownership moved to the child side while the mother-side or conveyor-side in-flight parcel still attempted to create a mission from the current busy order group.
- The mission query filtered by the current `orderGroupUuid` and barcode could not find a valid order after split transfer.
- The UI popup close, child-side job takeover, and physical lift parcel state became inconsistent.
- Less likely as primary cause: lift mechanical fault or robot no-show, because the screenshot points to mission creation failure before dispatch can proceed.

## Exclusion Checks

- Do not diagnose lift hardware first when logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP` in mission creation.
- Do not diagnose scanner failure if the barcode is present in the mission query and order lookup.
- Do not route to full-box or exception-mouth branches unless the symptom includes full-box recovery or exception-mouth movement.
- Do not close from `Lockmission 失败` alone; require order group, barcode, site, and mission query context.
- Do not ignore the physical parcel on the lift; software ownership recovery must still clear or missionize that parcel.

## Confirmed Examples

- `minisort-test-pt-0020`: in Mini Plus same-SKU split-line mode, the mother-side popup closed during delivery, the child side received all jobs, and a parcel remained on the lift with no robot pickup. Local log screenshot shows order split confirmation, then `LockMission` / `matchSpecialMultiBarcode` fails with `ORDER_NOT_FOUND_IN_ORDER_GROUP` for barcode `111113` under `busyOrderGroup: 260325130824`.

## Unresolved Examples

- `minisort-test-pt-0020`: no raw logs, DB snapshots, frontend state trace, source code diff, exact fix, or post-fix retest is local.

## Specialist Routing

- Start with `scheduler-traffic` for order group, mission lock, split-line ownership, and child/mother job transfer.
- Add `embedded-software` only after confirming whether conveyor/lift state machine still has an in-flight parcel needing a mission.
- Add `vision-media` for screenshot and physical parcel-on-lift confirmation.
