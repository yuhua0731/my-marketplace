# M133 Scanner Focus, Frontend Scan Result, and Convey-Fail Routing

## Scope

Use this when an M133 / OmniSort feeder case involves scanner miss, wrong scan-success UI, duplicate barcode handling, manual-scan barcode truncation, `SCAN OUT OF AREA`, `CONVEYOR_SCAN_BARCODE_EXISTS`, empty barcode, or parcels sent to a convey-fail / abnormal grid.

This pattern is not primarily a CAN fault unless raw CAN or conveyor-node evidence is present. Treat it as a scanner input, frontend result mapping, parcel-barcode association, and scheduler/convey-fail workflow issue first.

## Symptoms

- Barcode near the feeder is not scanned, but can be scanned when it is closer to the scanner head.
- Backend reports scan success while the UI displays a red popup or failure state.
- Continuous duplicate scan returns an error state instead of a clear "barcode already exists" state.
- Manual/fixed scanner mode shows a barcode scanned, but the event list or logs show the final valid character missing, such as active order `P 12mil 0.30mm abcde` queried as `P 12mil 0.30mm abcd`.
- Nonexistent or empty barcode causes parcels to be sent to the abnormal / convey-fail grid.
- Logs show `SCAN OUT OF AREA`, `CONVEYOR_SCAN_BARCODE_EXISTS`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, `LACK_PARAMS`, or `createMissionByConveyFailAndSet`.

## Fault Tree

- Physical scanner focus or distance mismatch: likely when small barcodes such as `L 08mil 0.20mm abcde` fail near the feeder but scan when the barcode is closer to the scanner head. Check focus, scan distance, barcode size, angle, motion speed, and lighting before changing conveyor logic.
- Frontend result mapping not aligned with backend scan result: confirmed when backend emits `formateSocketNotice` with `success:true` and `SCAN_SUCCESS`, but the UI shows a red popup or wrong failure state. In this case the source conclusion says the frontend needed the S311 merge.
- Duplicate barcode event displayed as generic error: confirmed when the second scan returns `CONVEYOR_SCAN_BARCODE_EXISTS`. This is a business/result-display path, not a scanner hardware miss.
- Manual scanner trailing-byte truncation: confirmed when raw/debug bytes decode to a full barcode such as `P 12mil 0.30mm abcde`, but unconditional `bytes.slice(0, bytes.length - 1)` changes it to `P 12mil 0.30mm abcd`. If `lastByte` is `101` (`0x65`, `e`), it is valid product data, not a terminator. For the reviewed one-byte policy, strip only a final `0x0d`, `0x0a`, or `0x00`; do not extend that rule to arbitrary whitespace, control bytes, or repeated terminators without the scanner protocol and tests.
- Nonexistent barcode to convey-fail: confirmed when a barcode such as `123458` is used for mission query and the order lookup returns `ORDER_NOT_FOUND_IN_ORDER_GROUP`, followed by `createMissionByConveyFailAndSet` and mission type `conveyFail`.
- Empty barcode after missed scan: confirmed when a parcel has `barcode:""`, hits `parcel scan timeout`, then mission creation fails with `LACK_PARAMS`, followed by `createMissionByConveyFailAndSet`.
- Barcode-pool or parcel association timing mismatch: likely when `rollerScan` reports one barcode but the arriving/leaving parcel carries a different barcode or empty barcode. Compare `push barcode to pool`, `pull barcode from pool`, parcel UUID, `finish scan`, `parcel arrive`, and `onParcelBeginLeaveEvent` timestamps.
- Scan result outside the active parcel acceptance window: likely when `rollerScan` reports a valid barcode before the next parcel's `send to rollerScan parcel` event and no validation, pool push, or socket notice follows. The barcode was physically decoded, so inspect handler/window gating before changing focus.

## Evidence Needed

- Source symptom text, exact test barcode, feeder/site ID, and timestamp.
- Scanner result logs: `rollerScan`, `originalBuf`, `push barcode to pool`, `pull barcode from pool`.
- Scanner normalization code and debug output: `normalizeScannerData`, `rollerScanV2.js`, raw hex bytes, decoded `original`, decoded `afterSlice`, `lastByte`, `0x0d`, `0x0a`, `0x00`.
- Parser deployment identity and boundary tests: old/new commit or deployed hash, raw transport framing, and controlled printable-tail / CR / LF / NUL / no-terminator cases. Add mixed or repeated terminators only when the scanner protocol permits them.
- Frontend/backend result logs: `formateSocketNotice`, `SCAN_SUCCESS`, `CONVEYOR_SCAN_BARCODE_EXISTS`, UI screenshots.
- Parcel flow logs: parcel UUID, `parcel finish scan`, `parcel scan timeout`, `barcode`, `originalBarcode`, `onParcelBeginLeaveEvent`.
- Acceptance-window ordering: `rollerScan: scan result`, `send to rollerScan parcel`, `checkIfBarcodeLockInOtherSite`, `push barcode to pool`, `pull barcode from pool`, and `formateSocketNotice`.
- Mission flow logs: `ORDER_NOT_FOUND_IN_ORDER_GROUP`, `LACK_PARAMS`, `createMissionByConveyFailAndSet`, mission type, grid UUID.
- Video or screenshots showing barcode position, scanner distance, screen result, and abnormal-port behavior.

## Logs And Files To Inspect

- Case source text and screenshots around feeder tests, scanner UI, and abnormal-port behavior.
- Scanner logs and parser code: `rollerScan`, `originalBuf`, `normalizeScannerData`, `rollerScanV2.js`, `TextDecoder`, `lastByte`, `product barcode pool`, `push barcode to pool`, `pull barcode from pool`.
- Frontend/backend notice logs: `formateSocketNotice`, `SCAN_SUCCESS`, `CONVEYOR_SCAN_BARCODE_EXISTS`.
- Parcel and scheduler logs: `parcel finish scan`, `parcel scan timeout`, `onParcelBeginLeaveEvent`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, `LACK_PARAMS`, `createMissionByConveyFailAndSet`, `conveyFail`.
- Video evidence for barcode distance, focus, angle, label size, package motion, and screen state.

## Likely Causes

- Scanner focus or distance is wrong when small barcodes fail close to the feeder but read closer to the scanner.
- Frontend code is stale or missing the expected scan-result handling when backend `SCAN_SUCCESS` becomes a red popup.
- Duplicate-barcode UX is wrong when `CONVEYOR_SCAN_BARCODE_EXISTS` is surfaced as a generic scan failure.
- Manual-scan normalization strips a valid final character when code removes the last byte unconditionally instead of checking for trailing CR/LF/NUL terminators.
- Bad or missing barcode data is expected to become `conveyFail` when order lookup fails or mission creation lacks parameters.
- Barcode-pool timing or parcel association is suspect when a scan result and the parcel's `barcode` / `originalBarcode` disagree.
- A valid decoded result can be lost to parcel association when it arrives before the next parcel's active scan request and is not followed by validation, pool, or socket-notice processing.

## Diagnostic Rules

- Do not diagnose robot dispatch as the first cause when the feeder creates `conveyFail` missions from `ORDER_NOT_FOUND_IN_ORDER_GROUP` or `LACK_PARAMS`; the scheduler is carrying a feeder/business failure result.
- If backend reports `SCAN_SUCCESS` but the UI shows failure, check frontend version/merge state before adjusting scanner hardware.
- If duplicate scan returns `CONVEYOR_SCAN_BARCODE_EXISTS`, separate the expected duplicate-barcode UX from scanner recognition quality.
- If an order contains `abcde` but the event list, mission query, or failure log uses `abcd`, inspect scanner byte normalization before changing order data or scanner focus. A printable `lastByte` such as `101` (`0x65`, `e`) must be retained.
- For manual/fixed scanner mode, compare raw hex, full decoded barcode, post-normalization barcode, and `details.product.barcode` in the order lookup.
- Treat a proposed `normalizeScannerData` screenshot and `已解决，未复现` as source-reported closure until the deployed version and post-change test/log evidence are identified.
- If missed scan creates `barcode:""` and `LACK_PARAMS`, verify scanner placement/focus and package timing before investigating mission allocation.
- If a valid `rollerScan` result has no subsequent check/push/notice, align it with `send to rollerScan parcel`. Treat an out-of-window result as a handler/association branch, not proof of focus failure.
- If an invalid barcode goes to the abnormal grid, confirm whether that is expected `nofind` behavior rather than a fault.

## Exclusion Checks

- Exclude CAN as the main branch unless there are CAN heartbeat, SDO/PDO, node error, or conveyor-controller restart lines in the same failure window.
- Exclude robot motion/localization when the robot receives a deliberate `conveyFail` mission and successfully throws to the configured fail grid.
- Exclude order-system mismatch only after confirming the barcode exists in the active order group and query conditions match.
- Exclude scanner focus when raw/debug bytes contain the full barcode and only the normalized/query barcode loses the final character.
- Exclude frontend-only fault when the backend lacks `SCAN_SUCCESS` or the scanner never reports the barcode.

## Confirmed Examples

- `m133-pt-0099`: source reports four problems: close-to-feeder barcode scan miss, red popup after successful scan, duplicate scan not reported as existing barcode, and abnormal flow after test barcode `123458`. Evidence shows `17:39:07.550` backend `SCAN_SUCCESS` and `17:39:08.105` `CONVEYOR_SCAN_BARCODE_EXISTS`. `123458` is explicitly pushed/pulled, then fails active-order lookup and receives expected `conveyFail`. A later valid `L 09mil...abcde` result at `17:39:38.152` precedes the next parcel scan request at `17:39:38.659` and has no check/push/notice; two later parcels carry `barcode:""`, return `LACK_PARAMS`, and receive their own `conveyFail` missions. This supports a scan-window/parcel-association branch, not a claim that `123458` contaminated later missions.
- `m133-pt-0098`: manual scan mode used the automatic scanner as a fixed scanner. Screenshots show active order barcodes such as `P 12mil 0.30mm abcde` and `P 18mil 0.45mm abcde`, while scan-failure events and order queries use truncated values `P 12mil 0.30mm abcd` and `P 18mil 0.45mm abcd`. Debug evidence shows raw hex `502031326d696c20302e33306d6d206162636465` decodes to `P 12mil 0.30mm abcde`, but unconditional slicing removes `lastByte: 101` (`e`); log screenshots then show `ORDER_NOT_FOUND_IN_ORDER_GROUP` and `createMissionByConveyFailAndSet`. The proposed fix strips one final byte only for `0x0d`, `0x0a`, or `0x00`. The source says the issue was solved and did not recur, but deployment and post-fix behavior were not independently verified.

## Unresolved Examples

- `m133-pt-0099`: all three videos were fully decoded and full-span representative frames were inspected. Supplier focus-adjustment records, measured focus retest, exact S311 frontend diff/deployment proof, and scanner acceptance-window code were not present locally.
- `m133-pt-0098`: the `29.449s` video was fully decoded to 854 frames and 30 full-span samples plus event windows were inspected. It proves the manual/fixed-scanner operation, a physical `P 12mil 0.30mm abcde` label, parcel placement, and visible truncated UI records; it does not show raw scanner bytes, an unambiguous new failure for that exact parcel, the abnormal-port delivery, or post-fix behavior. Raw backend logs, exact `rollerScanV2.js` commit/deployment identity, transport framing, boundary tests, and post-fix production logs remain absent.

## Specialist Routing

- `scheduler-traffic`: parcel-barcode association, order lookup, `conveyFail` mission creation, abnormal-grid routing.
- `vision-media`: scanner distance/focus, barcode size and position, UI red popup, package movement near feeder.
- `embedded-software`: scanner input parsing, socket notice generation, backend scan-result event flow.
- `can-bus`: only if same-window evidence shows CAN heartbeat, SDO/PDO, or conveyor-node communication failures.
