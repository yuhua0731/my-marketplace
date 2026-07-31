# Same-SKU Split-line LockMission Order-group Miss And Nofind Fallback

source_set: `minisort-test-pt-0020`
case_count: 1 Mini Plus same-SKU split-line mission/order-group case
status: runtime guidance for popup-close/job-transfer reports where `matchSpecialMultiBarcode` reaches `ORDER_NOT_FOUND_IN_ORDER_GROUP`, then enters `createMissionByConveyFailAndSet` / nofind fallback

## Symptoms

- During same-SKU split-line or multi-piece delivery, the source may report that the mother-side popup closed, the child side received the mother jobs, and a parcel was left without pickup.
- Logs may show `begin send orderSplitMsg data`, manual split confirmation, a parcel arrival/leave event, `matchSpecialMultiBarcode`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, and `create mission fail`.
- A primary mission failure may be followed by `createMissionByConveyFailAndSet`, `errorType: nofind`, a successful insert acknowledgement, and another mission query whose terminal outcome must still be checked.

## Fault Tree

1. Correlate the event.
   - Align source/UI time with raw backend logs before treating nearby evidence as one transaction.
   - Preserve request/session IDs, parcel UUID/ID/index, barcode, site, order group, mission ID, and robot/route IDs.
2. Separate transport success from business-state success.
   - HTTP `200` proves request acceptance, not that split ownership, order state, or frontend popup state committed correctly.
   - Trace request handling, commit/queue events, websocket/UI updates, and rollback/error paths separately.
3. Reconstruct the primary lookup.
   - Preserve `siteUuid`, busy/order group, query type, barcode, `needSerialNo`, second-match values, and status filters.
   - Replay each predicate against timestamped order candidates and record which predicate removes each candidate.
4. Test ownership and event ordering.
   - Compare mother-to-child job transfer with the in-flight parcel's arrival/leave and mission-query events.
   - Treat a race or stale ownership/cache state as a hypothesis until DB, queue, or code evidence proves it.
5. Follow the nofind fallback.
   - Trace the inserted row through the next query, mission creation, dispatch, acknowledgement, timeout, cleanup, and physical parcel outcome.
   - Do not stop at the first `create mission fail` when a fallback was acknowledged.
6. Inspect physical handling only after mission state is known.
   - If a valid primary/fallback mission exists, then inspect lift occupancy, route, robot assignment, pickup, and acknowledgement.
   - A static scene cannot establish parcel identity, movement, timestamp, robot non-arrival, or causality.
7. Close against the exact failing predicate.
   - Record the code/data/configuration change, deployed identity, and repeated pre/post-split, in-flight, fallback, and normal-path tests.

## Diagnostic Rules

- Correlate stable IDs and clocks before combining source symptom, UI, log screenshot, and physical evidence.
- Treat HTTP `200` as request acceptance only; prove committed split-line semantics independently.
- Treat `ORDER_NOT_FOUND_IN_ORDER_GROUP` as a filtered query result, not as a cache, ownership, transaction, or root-cause label.
- Preserve the complete lookup tuple: site, busy/order group, parcel UUID/ID/index, barcode, query type, serial/second-match fields, and status filters.
- Replay filters against timestamped DB/order snapshots rather than inferring an absent order from the final error code.
- Test split ownership and in-flight parcel ordering explicitly; correlation between job transfer and lookup miss does not prove a race.
- Follow `createMissionByConveyFailAndSet` and the inserted nofind row to terminal mission, dispatch, physical, and cleanup states.
- Use static images and operator/UI statements only for what they directly show or claim.
- Require exact cause-directed correction plus repeated event-order regressions before closure.

## Evidence Needed

- Raw backend/frontend logs spanning the split request through the reported popup/parcel event, with stable cross-layer IDs.
- Order, order-group, mission, parcel, and split-cache snapshots before and after the primary and fallback queries.
- Per-predicate candidate counts for group, site, barcode, serial/second-match, and status filters.
- UI/websocket state proving popup closure and mother/child ownership commit timing.
- Code/build evidence for split transfer, `findValidOrder`, `matchSpecialMultiBarcode`, `createMissionByConveyFailAndSet`, and cleanup.
- Terminal state of the fallback row, resulting mission/dispatch, and timestamp-aligned parcel/robot state.
- Exact fix, deployment identity, repeated pre/post-split and in-flight tests, normal-path regression, and recurrence result.

## Logs And Files To Inspect

- Search: `orderSplitMsg`, `manual-confirm-sort-specification`, `matchSpecialMultiBarcode`, `findValidOrder`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, `create mission fail`, `create nofind mission`, `createMissionByConveyFailAndSet`, `errorType: nofind`, `busyOrderGroup`, `orderGroupUuid`, `productBarcodeList`, `needSerialNo`, `secondMatchValue`, `trackMission`, `parcel_begin_leave_event_queue`, `acknowledged`, and `insertedId`.
- Preserve timestamps and values around source-specific identifiers such as `M123-SITE-2-CONVEYOR`, group `260325130824`, barcode `111113`, parcel UUID `1774420484325-7`, parcel ID `7411785520611328`, and fallback row `69c382072b4b9721f59e05c5`.
- Check frontend request/response and websocket/event state, backend order/mission logs, database snapshots, queue entries, and physical dispatch/pickup events in the same correlated window.

## Likely Causes

- One or more primary-query predicates exclude every order candidate in the selected order group/site context.
- Split ownership/order-state commit ordering disagrees with the in-flight parcel query.
- The selected busy group, site, barcode/product identity, serial/second-match value, status, or database visibility is stale or incorrect.
- The nofind fallback inserts a row but later fails, times out, is cleaned up, or never reaches dispatch.
- After a mission is valid, a separate lift/route/robot problem can still block physical pickup.

These are branches, not confirmed causes. The error code and source phrase `Lockmission 失败了` do not select among them.

## Exclusion Checks

- Do not diagnose lift hardware or robot dispatch first while no valid mission/dispatch is shown; revisit after mission success.
- Do not diagnose scanner failure merely from mission failure when a barcode is present; still verify barcode/product correctness.
- Do not label the case a cache or ownership mismatch without timestamped query, DB, and transaction evidence.
- Do not treat HTTP `200` as proof of a successful split-line state transition.
- Do not conclude no recovery from the primary failure; the nofind fallback may have been acknowledged and continued.
- Do not align a screenshot and later source time without raw intervening logs.
- Do not infer parcel identity, counts, movement, robot non-arrival, or causality from a static scene.
- Do not route to popup-cache-key, duplicate add-barcode, quantity-arithmetic, full-box, or exception-mouth branches without their distinguishing evidence.
- Do not claim root cause or closure without the exact correction and post-change regression evidence.

## Confirmed Examples

- `minisort-test-pt-0020`: revision `71` source claims same-SKU split-line popup closure, child-side job transfer, and an uncollected lift parcel around `14:35:20`. A direct log screenshot at `14:34:46.061~14:34:47.035` shows parcel `1774420484325-7`, barcode `111113`, site `M123-SITE-2`, order group `260325130824`, a `matchSpecialMultiBarcode` miss with `ORDER_NOT_FOUND_IN_ORDER_GROUP`, then acknowledged nofind insertion and a second query cut off before its result. This confirms the lookup/fallback diagnostic path, not the exact cause or recovery outcome.

## Unresolved Examples

- `minisort-test-pt-0020`: the screenshot ends about `32.965` seconds before the source event time. Raw logs, frontend trace, DB snapshots, filter rejection details, fallback terminal state, physical parcel correlation, exact correction, and post-fix retest are absent.

## Specialist Routing

- Start with `scheduler-traffic` for split ownership, order-group lookup, mission/fallback lifecycle, and dispatch state.
- Add `embedded-software` for event ordering, query/state-machine implementation, transaction behavior, and cleanup.
- Add `vision-media` to preserve screenshot/static-scene evidence boundaries.
