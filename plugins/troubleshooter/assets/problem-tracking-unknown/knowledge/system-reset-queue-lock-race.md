# System Reset Queue Lock Race Produces QUEUE RESET

source_set: `problem-tracking-unknown-pt-0176`
case_count: 1 system-reset / task-queue alarm case
status: runtime guidance for `QUEUE RESET` after deliberate power cut or reset

## Symptoms

- Shuttle-mode self-run or a test workflow is active.
- Incoming mains is deliberately cut and later restored.
- UI reports `异常：QUEUE RESET` and may offer `RETRY CREATE TEST ORDER`.
- Operators need to distinguish an expected test cancellation from an
  actionable production queue failure.

## Reviewed Evidence

- Current Feishu revision 91 has exactly one source-visible screenshot.
- The original 2818x1556 image shows `QUEUE RESET`, event time
  `2026-06-17 15:54:06`, and `RETRY CREATE TEST ORDER`.
- The UI header shows `16:26:04`, 31m58s after the event. This is later display
  context, not proof of reset duration.
- Source analysis claims reset clears queue data while a task may be entering
  queue lock, causing the lock to fail.
- No reset, queue, lock, scheduler, task-lifecycle, or recovery log is present;
  the source mechanism remains a claim rather than a confirmed backend trace.

## Logs And Files To Inspect

- Reset/power-cut and service startup logs around the event.
- Queue clear, enqueue, lock attempt/result, scheduler, RCS/RMS, database, and
  message-state logs for the same task and timestamp.
- Task/order identity and semantic test/production type.
- Queue/lock snapshots before reset, after restart, and after retry.
- UI/frontend event records and alarm-policy code/config diff.
- Search terms: `QUEUE RESET`, `RETRY CREATE TEST ORDER`, `断市电`, `重置系统`,
  `清空队列`, `锁定操作`, `queue clear`, `task lock`, `intentional reset`,
  `test order`, `orphan lock`, `duplicate task`.

## Fault Tree

1. Intentional reset overlaps a test-order enqueue/lock.
   - Source claims queue clear interrupts the in-flight lock.
   - UI shows a queue-reset alarm and test-order retry action.
2. Recovery succeeds but alarm policy is not test-aware.
   - A deliberate test may require cancellation/retry rather than a production
     exception popup.
3. Recovery is incomplete.
   - Orphan locks, duplicate tasks, stale rows, missing work, or non-idempotent
     retry can remain after restart.
4. Production queue failure.
   - Without intentional reset evidence, inspect persistence, scheduler restart,
     lifecycle races, duplicate locks, and cross-service state.
5. Unrelated domains.
   - CAN and network faults need aligned protocol or connectivity evidence.

## First Checks

1. Establish whether the reset/power cut was deliberate and whether the task is
   semantically a test task.
2. Align reset, queue clear, task enqueue/lock, lock result, and UI event time.
3. Reconcile queue rows, lock ownership, task/order state, and retry result after
   restart; check for orphan, duplicate, stale, or missing state.
4. Treat `RETRY CREATE TEST ORDER` as UI context only until backend task identity
   and type are confirmed.
5. If downgrading the UI alarm, require confirmed test context plus intentional
   reset correlation and successful recovery; preserve backend audit telemetry.
6. If no intentional reset exists, keep the alarm actionable and investigate the
   production queue lifecycle.

## Diagnostic Rules

- Five-marker correlation is the minimum evidence for expected reset behavior:
  intentional reset, queue clear, enqueue/lock attempt, lock result, and UI event.
- Event time and screenshot/header time are separate clocks; do not infer outage
  or recovery duration from a later screenshot.
- UI test-order wording does not prove backend task type or queue-lock mechanics.
- Alarm suppression must be semantic and scoped, never a global string filter.
- A downgraded test UI must still leave an auditable reset/cancellation event.
- Recovery is incomplete until queue, lock, task, and retry states reconcile.
- Production `QUEUE RESET` remains actionable without intentional-reset proof.

## Likely Causes

- Source-claimed overlap between queue clearing and a test-task lock attempt.
- Alarm policy does not distinguish expected deliberate-reset cancellation from
  production queue failure.
- Restart/retry path lacks sufficient reconciliation or idempotence.

## Evidence Needed

- Same-window reset, queue, task, lock, scheduler, and persistence logs.
- Stable task/order ID plus authoritative test/production classification.
- Before/after queue and lock snapshots and retry result.
- Alarm-policy implementation diff and retained audit event.
- Controlled validation for intentional test reset and production failure paths.

## Exclusion Checks

- Do not use the screenshot alone to prove queue clear, lock overlap, or root cause.
- Do not globally suppress `QUEUE RESET` by message string.
- Do not use `RETRY CREATE TEST ORDER` as proof of backend task classification.
- Do not call recovery complete without queue/lock/task reconciliation.
- Do not treat the 31m58s event-to-header difference as reset duration.
- Do not diagnose CAN without heartbeat, SDO, NMT, or bus-error evidence.
- Do not diagnose network/AP without disconnect, MQTT, ping, roaming, or
  service-communication evidence.
- Do not assign a product line or project from the visible `M141` marker alone.

## Confirmed Examples

- `problem-tracking-unknown-pt-0176`: revision 91 and its original screenshot
  confirm a `QUEUE RESET` event at `15:54:06` with a test-order retry action after
  the source-described deliberate mains cut. They do not confirm backend queue
  clear, lock overlap, or recovery consistency.

## Unresolved Examples

- `problem-tracking-unknown-pt-0176`: reset/queue/lock logs, task identity/type,
  recovery reconciliation, implementation diff, production-path validation,
  product line, and project remain unavailable.

## Specialist Routing

- Start with `scheduler-traffic` for queue, lock, task lifecycle, idempotence,
  and restart reconciliation.
- Add `embedded-software` for reset and service-startup ordering.
- Add `vision-media` for UI event and timestamp boundaries.
- Add `network-infra` only when actual service-connectivity evidence exists.
