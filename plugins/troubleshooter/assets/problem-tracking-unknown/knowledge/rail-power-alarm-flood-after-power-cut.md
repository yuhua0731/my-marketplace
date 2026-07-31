# Rail Power Alarm Lifecycle After Power Cut Or Startup

status: runtime diagnostic rules for repeated or self-clearing rail-power alarms
product_line: OmniSort / 慧仓闪电播

## Symptoms

- Rail power supply 1 and/or 2 alarms appear during startup, after a commanded power transition, or while power is intentionally off.
- Alarms self-clear, recur after popup dismissal, or create many event-history rows.
- Two rail channels can alarm in the same second or form a short burst of duplicate-looking rows.
- UI history may conflict with operator descriptions of a fixed reporting interval.

## Fault Tree

1. **Identity and run correlation**
   - Confirm site, device, controller instance, software revision, clock, and run before merging screenshots, statements, and logs.
2. **Expected-state gate**
   - Determine charge-complete, system-started, startup-ready, commanded rail state, operating mode, and intentional-maintenance state.
3. **Physical rail and IO**
   - Verify separate voltage/current telemetry and power controls for rail 1/2; localize real low voltage, delayed restoration, wiring, mapping, or hardware faults.
4. **Trigger persistence**
   - Check continuous threshold duration, timer reset, startup initialization, hysteresis, and monotonic time.
5. **Active alarm lifecycle**
   - Trace one stable alarm key through pending-on, active, acknowledged/dismissed, pending-off, and cleared.
6. **Duplicate ownership**
   - Find the first duplicate create across evaluator, concurrent workers, retries, event bus, database, API, and UI rendering.
7. **Requirement/deployment skew**
   - Compare field software and configured threshold/clear semantics with the approved requirement revision.

## Evidence Needed

- One correlated site/device/run and authoritative source clock.
- Rail 1/2 raw voltage/current with exact timestamps and threshold comparisons.
- Charge-complete, system-started, ready, expected-on, commanded power, and maintenance/mode transitions.
- Alarm evaluator logs containing timer start/reset, stable alarm key, event ID, and create/update/acknowledge/clear decisions.
- Database/API rows, message IDs and retry headers, and frontend request/render evidence for the same key and window.
- Deployed software/configuration and requirement revisions.
- Before/after acceptance results for startup, real low rail, intentional off, threshold chatter, popup close, recovery, process restart, reconnect, and retry.

## Logs And Files To Inspect

- Rail telemetry and digital rail-power control/feedback logs.
- Startup and charge-complete state-machine logs.
- Alarm evaluator, active-alarm store, event history, and acknowledgement/clear logs.
- Event-bus producer/consumer logs with message and idempotency IDs.
- Frontend API responses and render state.
- UI screenshots only for exact text, timestamp, site label, page state, and row order; do not use them alone for ownership.
- Search terms: `导轨供电电源1异常`, `导轨供电电源2异常`, `导轨电压`, `25V`, `30秒`, `pending`, `active`, `ack`, `clear`, `alarm key`, `event id`, `dedup`, `expected-on`, `startup ready`.

## Diagnostic Rules

1. Treat the physical rail condition, expected-on state, active alarm, popup notification, acknowledgement/dismissal, clear transition, and history row as separate objects.
2. A rule such as rail voltage `<=25V` continuously for more than 30 seconds defines trigger persistence. It does not authorize creating an alarm every 30 seconds or every poll.
3. Reset pending-on when the signal recovers unless the approved requirement explicitly specifies cumulative timing; apply documented hysteresis around the threshold.
4. Maintain one active alarm per stable key, normally site/device/subsystem/rail/fault type. Polling, concurrent workers, retries, reconnects, and restarts must update idempotently.
5. Closing or acknowledging a popup changes notification state only. It must not fabricate physical recovery or clear an active alarm.
6. Clear the same logical alarm only after the rail remains normal for the documented recovery persistence, such as 30 continuous seconds.
7. Gate evaluation on explicit charge-complete/system-started/expected-on readiness. An intentional-off policy may suppress or downgrade only when the expected-state signal is authoritative; otherwise preserve one deduplicated active alarm.
8. Localize the first duplicate transition before assigning embedded, backend, database, network, or frontend ownership.
9. Test rail 1 and rail 2 independently and together; simultaneous alarms suggest a shared expected-state or common-power branch but do not prove it.

## Likely Causes

- Alarm evaluation begins before startup readiness or expected-on state is valid.
- Persistence timer is stale, cumulative, not reset, or uses incorrect threshold/hysteresis semantics.
- Every sample, worker, retry, reconnect, or popup dismissal creates a new event instead of updating one active alarm.
- Normal recovery is not held for the required clear duration or clear and acknowledgement states are conflated.
- Transport, storage, API, or frontend duplicates an otherwise correct evaluator transition.
- Rail power restoration, voltage/current input, connector, or channel mapping is genuinely abnormal.
- Field software or configuration does not implement the reviewed requirement revision.

## Exclusion Checks

- Repeated UI rows do not prove repeated physical faults or identify the producing layer.
- An auto-cleared alarm does not prove a false alarm; the condition may have recovered.
- Popup close is not alarm clear.
- A large event-table total is not the count of one alarm type.
- Do not interpret a persistence threshold as an emission cadence.
- Do not merge evidence from different sites or runs without correlation.
- Do not suppress a fault when the system authoritatively declares the rail expected-on.
- Do not assign scheduler, network, embedded, hardware, database, or frontend ownership from alarm text alone.

## Confirmed Examples

- A reviewed OmniSort requirement defines separate rail 1/2 telemetry, alarm trigger only after rail voltage remains `<=25V` for more than 30 seconds after charging completes and the system starts, popup close without direct alarm clear, continued operation after alarm, and automatic clear only after voltage remains normal for 30 seconds.

## Unresolved Examples

- Field evidence can show simultaneous rail 1/2 rows and a later burst of multiple rows per second while the source describes a fixed interval. Without one correlated site/run, raw telemetry, alarm IDs, evaluator decisions, and deployed revision, this supports lifecycle and duplicate-ownership checks but not a hardware or software root cause.

## Closure Criteria

1. Correlate one physical-condition and alarm-state timeline and identify the first incorrect transition or duplicate creation.
2. Apply a cause-directed correction to expected-state gating, persistence, idempotency, transport, storage, or rendering.
3. Prove one create and one clear per alarm key across real low rail, startup, intentional off, threshold chatter, popup dismissal, process restart, reconnect, and retry.
4. Prove popup dismissal does not clear an active physical fault.
5. Prove a genuine persistent expected-on fault still alarms at the documented threshold and clears only after the documented recovery condition.

## Specialist Routing

- `alarm-lifecycle`: expected-state gate, persistence, alarm key/idempotency, acknowledgement versus clear, duplicate ownership, and acceptance design.
- `embedded-software`: telemetry sampling, startup/charge state, timer implementation, IO mapping, and restart behavior.
- `hardware`: calibrated rail measurements, controls, connectors, restoration timing, and known-good comparison.
- `vision-media`: exact UI timestamps/site labels/row ordering and backend-versus-render comparison.
- Add `network-infra` or `scheduler-traffic` only when service, transport, or orchestration evidence supports those branches.
