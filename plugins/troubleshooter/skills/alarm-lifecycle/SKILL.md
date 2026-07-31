---
name: alarm-lifecycle
description: Diagnose repeated, transient, stale, auto-clearing, or incorrectly acknowledged alarms across device, backend, and UI layers. Use for alarm floods, duplicate event rows, startup grace/debounce, persistence and recovery timers, active-alarm deduplication, maintenance or expected-state gating, popup close versus fault clear, and event create/update/acknowledge/clear behavior.
---

# Alarm Lifecycle Specialist

## State Model

Separate the physical condition from its alarm representation:

1. **Expected-state gate**: decide whether the monitored resource should be
   active now from startup readiness, operating mode, maintenance state, and
   commanded power state.
2. **Pending-on**: condition is abnormal but has not continuously exceeded the
   trigger persistence threshold.
3. **Active**: one logical alarm exists for the stable alarm key after the
   persistence threshold is met.
4. **Acknowledged/dismissed**: the operator closed or acknowledged a popup; the
   underlying condition and active alarm still exist unless policy says
   otherwise.
5. **Pending-off**: condition appears normal but has not continuously exceeded
   the recovery persistence threshold.
6. **Cleared**: the measured condition is normal for the required duration and
   the same logical alarm receives one clear transition.

## Checks

1. Record the alarm key: tenant/site, device, subsystem, channel, fault type,
   severity, and source instance. Verify whether duplicates share or change the
   key and event ID.
2. Record raw measurements/status, expected-state inputs, sample timestamps,
   source clock/timezone, and the exact threshold comparison on one timeline.
3. Distinguish persistence duration from emission cadence. A requirement such
   as `value <= limit for 30 seconds` does not authorize a new alarm every
   30 seconds or every poll.
4. Verify timer semantics: continuous versus cumulative duration, reset on
   threshold crossing, monotonic clock use, startup initialization, and
   hysteresis around the threshold.
5. Trace one alarm through create, update, notify, acknowledge/dismiss,
   recovery-pending, clear, and history persistence. A popup close must not
   fabricate a condition clear.
6. Require idempotent create/update behavior for one active alarm key. Check
   process restarts, concurrent workers, message retries, reconnects, and UI
   pagination/rendering before assigning duplicate ownership.
7. Across restart, record the boot epoch and reconcile durable alarms by stable
   key/event ID. Determine whether startup restored the same active event,
   recreated it, duplicated it, silently dropped it, or resurrected a terminal
   event. Preserve a genuine active condition; clear only through the specified
   recovery transition.
8. Separate popup dismissal, acknowledgement, force-close, business processing,
   and physical clear. For each action, capture request, response, stored
   mutation, emitted event, API state, and rendered state; command success alone
   is not transition proof.
9. For startup, gate evaluation on explicit readiness and expected-on state,
   not only elapsed wall-clock time. Preserve genuine faults that remain after
   the system says the resource should be active.
10. For maintenance or intentional power-off, apply the documented policy:
   suppress/downgrade only when the expected-state signal is authoritative;
   otherwise keep one deduplicated active alarm rather than flooding history.
11. Resolve site/device identity conflicts before applying project thresholds or
   claiming one screenshot and one source statement describe the same run.

## Evidence

- raw sensor/telemetry and commanded/expected state;
- startup, mode, maintenance, and readiness transitions;
- alarm evaluator logs with condition, timer start/reset, key, event ID, and
  create/update/ack/clear decision;
- reset/startup logs with boot epoch plus pre-shutdown and post-startup alarm
  snapshots for the same stable key/event ID;
- database rows or API responses for the same key and time window;
- close/acknowledge/force-close request, response, audit record, and resulting
  storage/API/UI state;
- message IDs/retry headers when a bus or transport is involved;
- frontend request/response and render state to distinguish backend duplicates
  from display duplication;
- requirement revision and explicit trigger, clear, acknowledgement, severity,
  and deduplication semantics.

## Exclusions

- Repeated UI rows do not prove repeated physical faults.
- An auto-cleared alarm does not prove a false alarm; the condition may have
  recovered.
- An intentionally disabled resource does not by itself justify suppressing a
  fault when the system still declares it expected-on.
- A large table total does not prove all rows came from the investigated alarm.
- Do not diagnose scheduler, network, CAN, hardware, or frontend ownership from
  alarm text alone; localize the first duplicate or incorrect transition.

## Closure

1. Reproduce with one correlated condition/alarm timeline and identify the
   first wrong state transition or duplicate creation.
2. Apply a cause-directed correction to expected-state gating, timer logic,
   idempotency, transport handling, storage, or rendering.
3. Prove one create and one clear per logical alarm key across threshold
   chatter, startup, maintenance, process restart, reconnect, and retry tests.
4. Prove acknowledgement/dismissal does not clear an active physical fault.
5. Prove restart reconciliation for both a recovered condition and a still-active
   condition: no duplicate, silent disappearance, or terminal-event
   resurrection.
6. Prove force-close performs its documented transition exactly once and that
   storage, API, notification list, and popup converge.
7. Prove a genuine persistent fault still raises at the documented threshold
   and clears only after the documented recovery condition.

## Output

- physical-condition assessment: expected, abnormal, recovered, or unknown;
- lifecycle state and first incorrect transition;
- alarm key/event-ID and duplicate ownership;
- trigger/recovery timer evidence;
- acknowledgement versus clear behavior;
- exact missing telemetry, logs, requirement semantics, and acceptance tests.
