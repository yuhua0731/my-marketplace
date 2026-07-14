# Inbound Work Stalled After First Task With Expired Logs

## Symptoms

- C140 / OmniFlow receives two consecutive inbound tasks, one task completes or appears to progress, but the second task remains created or delayed.
- Robots may enter charging or rest/standby without an obvious active alarm in the source description.
- The UI may still show a `TOTE_INBOUND` work in `已创建 Work`, with a container such as `TOTE-H-100005` at `ORPHANAGE` or a workstation criterion such as `WS001`.
- Robot recent notifications may include `FUTURE_STATE_NOT_MATCH`, `LoadSensor`, `Orientation`, `MOVER_MOTOR`, or `position deviation too large`.
- Original logs may already be rotated/overwritten by the time analysis starts.

## Fault Tree

- Confirmed branch: root cause is blocked when task and robot logs have expired.
  - In `c140-pt-0113`, the source analysis says that by `2026-05-18` the logs had been overwritten and the cause could not be investigated.
  - Only screenshots are local, so the exact scheduler decision, robot eligibility, and command lifecycle are not provable.
- Work lifecycle branch:
  - The remaining work may be stuck in created/unassigned state, blocked by criteria, delayed by retry/backoff, or waiting for a robot eligibility transition.
  - In `c140-pt-0113`, the visible work is `TOTE_INBOUND`, container `TOTE-H-100005`, location `ORPHANAGE`, workstation `WS001`, created `04-29 18:18:40`.
- Robot availability branch:
  - A102 is shown charging with 49% battery and recent `FUTURE_STATE_NOT_MATCH` notifications.
  - A101 is shown in production/rest-area context with 32% battery and recent `MOVER_MOTOR position deviation too large` notifications.
  - Either robot may have been excluded by charging/rest/fault state, but screenshot evidence alone cannot prove that exclusion.
- Delayed recovery branch:
  - The source says A101 automatically went to receive cargo about 20 minutes later without manual action.
  - This points to retry/backoff, polling, robot state recovery, or delayed candidate reevaluation, all of which require time-aligned logs.

## Evidence Needed

- Work/order lifecycle for both inbound tasks:
  - creation time;
  - work ID;
  - container ID;
  - workstation/source/destination criteria;
  - status transitions;
  - assignment/reassignment attempts.
- Scheduler/RMS/RCS logs across the full delay window, including candidate selection and rejection reasons.
- Robot timelines for A101 and A102:
  - task state;
  - charging/rest state;
  - battery and charging policy decision;
  - command labels and lifecycle;
  - `FUTURE_STATE_NOT_MATCH`, load-sensor, orientation, and mover faults.
- NXP/robot command logs for `MOVER_MOTOR position deviation too large` if robot-motion exclusion is suspected.
- Exact timestamp when A101 later started moving to the workstation, to correlate with scheduler retry interval or state recovery.

## Logs And Files To Inspect

- RMS/RCS/task service logs: search `TOTE_INBOUND`, work ID, `TOTE-H-100005`, `TOTE-H-100002`, `ORPHANAGE`, `WS001`, `A101`, `A102`, `candidate`, `assign`, `dispatch`, `retry`, `backoff`, `created`.
- Robot/event logs: search `FUTURE_STATE_NOT_MATCH`, `LoadSensor`, `Orientation`, `MOVER_MOTOR`, `position deviation too large`, task failed times, and command labels.
- Charging/rest logs: search `Charging`, `REST`, `rest area`, charging pile, battery threshold, robot unavailable, and eligibility flags.
- UI screenshots: record work state, robot state, battery, location, and recent notification timestamps, but treat them as snapshots only.

## Diagnostic Rules

- Do not diagnose "task lost" from a `已创建 Work` screenshot alone; reconstruct the work lifecycle and candidate-selection decisions.
- If a candidate robot is charging, verify charging policy and whether the scheduler immediately reevaluates other eligible robots.
- If a robot enters rest after completing the first task, verify whether rest/standby is an eligible dispatch state for the second task.
- If `FUTURE_STATE_NOT_MATCH` or `MOVER_MOTOR position deviation too large` appears near the delay window, check whether the scheduler excluded that robot because of the fault.
- A delayed self-recovery after about 20 minutes should trigger a search for retry timers, backoff intervals, polling loops, state refresh jobs, or robot fault clear events.
- When logs are already expired, mark root cause blocked and capture a reproduction checklist instead of inventing the scheduler decision.

## Likely Causes

- Scheduler candidate selection found no eligible robot because A102 was charging and A101 was in rest, fault, or temporary unavailable state.
- Robot command or future-state mismatch faults temporarily excluded a robot from assignment.
- Work status stayed in created state until a periodic retry or robot-state refresh reevaluated eligibility.
- Container/workstation criteria limited candidate robots more narrowly than expected.
- Root cause remains unconfirmed without logs.

## Exclusion Checks

- Do not label charging pile hardware as root cause unless charging logs show an abnormal charging event that caused candidate exclusion.
- Do not label robot motion hardware as root cause solely from recent notifications unless command/NXP logs align with the stalled work window.
- Do not label workstation or tote data wrong unless work criteria and inventory/container state show mismatch.
- Do not treat the later A101 pickup as proof the system was healthy; it may be delayed retry after a transient unavailable state.

## Confirmed Examples

- `c140-pt-0113`: after two inbound tasks for A101/A102 and totes `TOTE-H-100005` / `TOTE-H-100002`, A102 went charging, A101 went to rest after finishing the first task, one `TOTE_INBOUND` work remained created, and A101 moved to receive cargo about 20 minutes later. Local screenshots show A102 charging, A101/rest context, recent robot future-state/mover notifications, and the created work.

## Unresolved Examples

- `c140-pt-0113`: source states the logs were already overwritten by `2026-05-18`, so root cause is not confirmed. The durable training value is the reproduction and evidence-capture checklist for consecutive inbound work stalls.

## Specialist Routing

- Start with `scheduler-traffic` for work lifecycle, candidate selection, retry/backoff, and robot eligibility.
- Add `robot-motion` when `MOVER_MOTOR` / `position deviation too large` aligns with the stalled work window.
- Add `embedded-software` for robot command/future-state diagnostics.
- Add `vision-media` only to confirm UI state snapshots and map/robot locations.
