# Locked-Sowing Full-Box Abnormal-Mouth Post-Recovery Count Excess

source_set: `minisort-test-pt-0051`
case_count: 1 locked-sowing full-grid abnormal-mouth count case
status: evidence-gated runtime guidance; post-event UI count is observed, while the forced-refresh mechanism and remedy remain source claims

## Symptoms

- Mini Plus production mode; two feeder stations use locked sowing for the same SKU.
- Station 2 reports a full target grid and follows an abnormal-mouth recovery path.
- The source expects station 1 `0/59` and station 2 `0/60` after recovery, but reports station 2 `1/60`.
- The source-visible video starts with station 1 `0/59` and station 2 `1/60`. A popup says the grid is unavailable because it is full, naming robot `M004L`, wall `B-0`, grid `第1排2列`, and time `2026-03-31 14:32:38`.
- The clip does not show the count transition, parcel travel, feeder/lift state, abnormal-mouth acknowledgement, total-delivery-count change, or a post-fix result.

## Fault Tree

1. Confirm the post-event UI symptom.
   - Preserve station, SKU, locked-sowing state, popup reason, robot, wall/grid, count vector, and source timestamp.
   - A `1/60` screenshot proves the displayed post-state, not how it was produced.
2. Reconstruct the full recovery transaction.
   - Correlate full-grid detection, popup creation, operator recovery, parcel-state changes, abnormal-mouth acknowledgement, quantity reconciliation, projection refresh, commit, cache publication, and UI refresh.
   - Use station, parcel, exception, and operation IDs plus state versions.
3. Check parcel membership exactly once.
   - Separate first belt, lift, robot, abnormal mouth, completed, recoverable, locked, and total-delivery memberships.
   - Derive counters from parcel identities rather than independently incrementing projections.
4. Test premature projection and reconciliation order.
   - The source attributes the excess to forced locked-sowing refresh while another parcel is between first belt and lift.
   - Retain that as a high-value hypothesis until logs, state snapshots, or code prove the refresh and membership used.
5. Test duplicate, retry, and stale-version branches.
   - Recovery and refresh must be operation-ID idempotent.
   - Reject or reconcile stale versions and retries after partial commit.
6. Check publication-layer divergence.
   - Compare persisted ledger, service cache, API response, and browser state before calling the counter fixed.

## Diagnostic Rules

- Treat full-grid exception handling, abnormal-mouth movement, quantity reconciliation, and locked-count refresh as one correlated transaction.
- While any parcel is non-terminal between feeder and lift, or abnormal-mouth recovery is unreconciled, block or version-gate projections that assume terminal membership.
- Assert station count, aggregate total, parcel-owner/state set, and version before and after popup handling, abnormal-mouth acknowledgement, and refresh.
- A one-unit excess requires identity-ledger checks for double membership before scanner, sensor, or robot-motion diagnosis.
- Label first-belt/lift timing, forced refresh, and total-delivery-count increase as source claims until direct execution evidence confirms them.
- A Toast is operator guidance only; it does not prove transaction completion, counter reconciliation, deployment, or fix effectiveness.
- Regression must cover no extra parcel, a parcel at each feeder/lift boundary, duplicate callback, stale version, and retry after partial commit.

## Evidence Needed

- Frontend/backend logs for the popup, recovery action, parcel transition, abnormal-mouth acknowledgement, reconciliation, refresh, commit, cache publication, and UI update.
- Operation, exception, station, parcel, robot, wall/grid, and version identifiers across those events.
- DB/cache snapshots and a parcel ledger for first-belt, lift, robot, abnormal-mouth, completed, recoverable, locked, and total-delivery memberships.
- Authoritative numerator/denominator and total-delivery-count field definitions.
- Source diff, deployed build identity, and proof of any Toast behavior.
- An end-to-end post-fix retest proving station 2 remains `0/60`, aggregate totals are correct, and every parcel is counted exactly once.

## Logs And Files To Inspect

- `minisort-test-pt-0051`, `Mini Plus`, `扫描同一SKU`, `锁定播种`
- `格口满箱`, `异常口`, `检查完成并恢复`, `M004L`, `B-0`, `第1排2列`
- `0/59`, `0/60`, `1/60`, `锁定数`, `总投递次数`
- `第一段皮带`, `未上提升模组`, `强制刷新`, `异常口数量`, `Toast`
- `parcel_id`, `operation_id`, `version`, `idempotency`, `reconciliation`

## Likely Causes To Test

- A projection includes one parcel in both a non-terminal feeder/lift state and a deliverable/locked state.
- Locked-count refresh publishes before abnormal-mouth quantity is reconciled.
- A duplicate recovery callback, retry, stale version, or partial commit adds one unit.
- Browser state, service cache, and persisted parcel ledger diverge.

These are diagnostic branches, not confirmed root causes.

## Exclusion Checks

- Do not route to `full_box_exception_unload_delayed_move_slow_run` unless physical robot speed toward the abnormal mouth is the symptom.
- Do not route to full-box trigger-count configuration unless the failure is missing or failed trigger-number configuration.
- Do not diagnose scanner hardware from same-SKU/barcode text without scanner I/O evidence.
- Do not claim the video shows a first-belt/lift parcel, forced refresh, abnormal-mouth delivery, total-count increase, or the `0/60 -> 1/60` transition.
- Do not treat popup disappearance or a Toast as backend commit/reconciliation proof.
- Do not call refresh suppression, abnormal-mouth retrieval, and rescan a verified fix without code, deployed-build, and post-fix evidence.

## Confirmed Examples

- `minisort-test-pt-0051`: the current source-visible video directly shows the full-grid-unavailable popup and the post-event count vector `0/59 + 1/60`; `1/60` remains stable after the popup disappears.

## Unresolved Examples

- The source expects `0/60` after abnormal-mouth recovery and attributes `1/60` to forced refresh while another parcel is between first belt and lift.
- The source proposes suppressing refresh, retrieving abnormal-mouth quantity, rescanning, and adding a Toast.
- The actual writer, formula, event order, parcel membership, total-count change, code change, deployment identity, and post-fix outcome are unknown.

## Specialist Routing

- Start with `scheduler-traffic` for transaction correlation, parcel ownership/membership, reconciliation order, idempotency, and versions.
- Add `embedded-software` for refresh writers, state projections, persistence/cache/UI publication, and Toast implementation.
- Add `vision-media` to preserve the UI evidence boundary and verify any future end-to-end recording.
