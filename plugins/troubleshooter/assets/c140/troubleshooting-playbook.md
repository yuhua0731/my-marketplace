# C140 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Inbound Work Stalled After First Task With Expired Logs

Knowledge file: `docs/c140/knowledge/inbound-work-stalled-after-first-task-logs-expired.md`

### First Checks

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

### Evidence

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

### Exclusions

- Do not label charging pile hardware as root cause unless charging logs show an abnormal charging event that caused candidate exclusion.
- Do not label robot motion hardware as root cause solely from recent notifications unless command/NXP logs align with the stalled work window.
- Do not label workstation or tote data wrong unless work criteria and inventory/container state show mismatch.
- Do not treat the later A101 pickup as proof the system was healthy; it may be delayed retry after a transient unavailable state.

### Examples

- `c140-pt-0113`: after two inbound tasks for A101/A102 and totes `TOTE-H-100005` / `TOTE-H-100002`, A102 went charging, A101 went to rest after finishing the first task, one `TOTE_INBOUND` work remained created, and A101 moved to receive cargo about 20 minutes later. Local screenshots show A102 charging, A101/rest context, recent robot future-state/mover notifications, and the created work.

- `c140-pt-0113`: source states the logs were already overwritten by `2026-05-18`, so root cause is not confirmed. The durable training value is the reproduction and evidence-capture checklist for consecutive inbound work stalls.
