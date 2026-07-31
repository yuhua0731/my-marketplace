# WRS Multi-piece Timeout Rollback Cardinality And Eligible Cohort

source_set: `minisort-test-pt-0027`
case_count: 1 M111 WRS return-box timeout/quantity case
status: runtime guidance for partial remaining/on-the-way counter transfer after a claimed multi-piece timeout, with strict eligible-cohort and evidence boundaries

## Symptoms

- A WRS return-box row changes after a claimed non-landing timeout, but only part of the expected on-the-way quantity appears to return to remaining delivery quantity.
- In the reviewed example, source-ordered UI snapshots show `upc002` changing from plan/remaining/on-the-way/recorded/abnormal `50/24/8/18/0` to `50/25/7/18/0`.
- Both snapshots conserve total `50`; the ordered aggregate delta is remaining `+1` and on-the-way `-1`.
- That delta proves one unit moved between counters. It does not prove the other seven units were expired, stale, or eligible for the same rollback.

## Fault Tree

1. Establish one correlated transition.
   - Preserve barcode, return-box/order ID, request/batch ID, scan quantity, parcel/ticket identities, row revision, and timestamps.
   - Align scan, increment/reservation, landing, timer scheduling/firing, rollback commit, cache/UI refresh, and screenshot.
   - Treat screenshot order and the claimed four-minute interval as source claims until logs or video confirm them.
2. Compute delta and invariants independently.
   - Record `(plan, remaining, on_the_way, recorded, abnormal)` before and after.
   - Check conservation and non-negative components separately.
   - Derive rollback delta only after excluding concurrent landing, exception, cancellation, and refresh changes.
3. Build the eligible timeout cohort.
   - Resolve every on-the-way unit to stable identity, creation time, deadline, state, owner, and callback generation.
   - At rollback commit, classify each as expired, landed, cancelled, superseded, or still live.
   - Compare rollback quantity with expired/cancelled units, not total aggregate on-the-way count.
4. Trace quantity and timer cardinality.
   - Preserve UI/request quantity through parsing, persistence record(s), timer job(s), and rollback operand.
   - Distinguish one `quantity=N` record, N unit records, a shared group timer, and repeated scans.
   - Check default quantity `1`, first-record-only handling, timer reset, serialization loss, and stale batch state.
5. Reconcile timeout with landing and retries.
   - Generation-fence timeout and successful-landing callbacks.
   - Make rollback idempotent under duplicate timers, retries, and restart.
   - Prevent late landing from consuming or restoring the same quantity twice.
6. Isolate backend and UI state.
   - Compare DB, API response, websocket/cache, and UI at one revision.
   - Do not infer backend rollback cardinality from untimestamped images alone.
7. Validate closure.
   - Capture exact change and deployed identity.
   - Test quantity `1` and `>1`, simultaneous/staggered deadlines, all/subset/none expired, boundary/late landing, duplicate timer, retry, restart, and normal landing.

## Diagnostic Rules

- Never infer that every aggregate on-the-way unit has expired; build the timestamped eligible cohort first.
- Compare rollback delta with `q_expired`, not total `on_the_way_before`, unless every unit is proven expired.
- `24/8 -> 25/7` proves a one-unit transfer under the source-provided order; it does not independently prove seven units remain incorrectly in transit.
- Preserve request quantity through service parsing, record cardinality, timer cardinality, and rollback operand.
- Explicitly distinguish one quantity-bearing record, multiple unit records, a group timer, and repeated scans.
- Check conservation, non-negative components, timeout eligibility, and per-unit ownership as independent invariants.
- Make rollback idempotent and generation-safe against late landing, duplicate timer, retry, and restart.
- Compare DB, API/cache, and UI at one revision before choosing backend or display branches.
- Treat source phrases `代码错误导致` and `修改代码后问题已解决` as claims until code and post-change evidence confirm them.

## Evidence Needed

- Original video or raw logs proving snapshot order, elapsed interval, and one request/session.
- Scan/request payload with quantity, parsed service quantity, return-box/order identity, parcel/ticket/batch IDs, and row versions.
- Per-unit or per-group creation times, timer deadlines, timeout events, landing/cancellation state, and callback generations.
- DB/API/cache/UI snapshots before and after rollback, tied to the same transaction and refresh.
- Exact contract for quantity-bearing versus per-unit records and timer-reset behavior.
- Source code/diff, tests, transaction/idempotency model, deployed build/config identity, and rollback behavior.
- Post-change all/subset/none-expired, late-landing, duplicate/retry/restart, and normal-path results.

## Logs And Files To Inspect

- Search: `upc002`, `return box`, `remaining_delivery_quantity`, `on_the_way_quantity`, `quantity`, `scan`, `landing`, `timeout`, `deadline`, `rollback`, `restore`, `timer`, `ticket`, `parcel`, `batch`, `generation`, `retry`, `idempotent`, `cache`, and `websocket`.
- Preserve exact vectors and deltas: `50/24/8/18/0`, `50/25/7/18/0`, remaining `+1`, on-the-way `-1`.
- Inspect WRS request/service logs, timer scheduler, ticket/parcel table, return-box/detail rows, API response, cache/websocket update, UI row revision, source diff, build identity, and regression output.

## Likely Causes

- A multi-piece event carries quantity greater than one, but timeout rollback defaults to one or consumes only one record.
- Repeated/per-unit scans created staggered deadlines and only one unit was actually eligible, making the visible one-unit rollback correct.
- A shared timer is reset by later activity, or group/member eligibility is calculated from the wrong timestamp.
- Quantity is lost between request, persistence, timer payload, and rollback operand.
- Landing, timeout, retry, or restart callbacks interleave without generation/idempotency protection.
- Backend state is correct but cache/UI is stale, or the two images are not consecutive revisions.

These are competing branches. The current evidence does not select an exact root cause.

## Exclusion Checks

- Do not call the remaining seven units stale or expired from aggregate `7` alone.
- Do not call the one-unit delta a confirmed cardinality bug before establishing expected expired quantity.
- Do not assume the visible scan quantity `1` in the second image was the earlier multi-piece request quantity.
- Do not infer screenshot order or a four-minute interval from two untimestamped JPEGs.
- Do not diagnose scanner/RFID hardware first when counters change; still verify request quantity and accepted barcode semantics.
- Do not diagnose robot/physical delivery first without mapping remaining units to live tickets and callbacks.
- Do not call it UI-only until DB/API/cache values are compared.
- Do not route to batch-exception negative remaining unless a batch exception operation or invalid negative component is present.
- Do not accept arithmetic conservation or source code/fix wording as semantic closure.

## Confirmed Examples

- `minisort-test-pt-0027`: revision `185` source claims a multi-piece timeout should restore more than one unit and says code modification resolved the issue. Two direct UI images show `upc002` vectors `50/24/8/18/0` and `50/25/7/18/0`; if ordered as the source states, the direct delta is one unit and both totals remain `50`. No timestamp, eligible cohort, timer, backend state, code, or post-change result is available.

## Unresolved Examples

- `minisort-test-pt-0027`: screenshot sequence/interval, original video, request quantity, record/timer cardinality, expired-versus-live units, DB/API/cache state, exact defect, deployed correction, and regression closure remain unresolved.

## Specialist Routing

- Start with `scheduler-traffic` for WRS order/ticket lifecycle, timeout eligibility, quantity accounting, persistence, and callback ordering.
- Add `embedded-software` for request quantity propagation, timer implementation, idempotency, and late WCS/device callbacks.
- Add `vision-media` for original UI-image inspection and strict snapshot boundaries.
