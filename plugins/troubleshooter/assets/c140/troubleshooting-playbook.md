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

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Consecutive Inbound Work Stalls After The First Task

Knowledge file: `docs/c140/knowledge/inbound-work-stalled-after-first-task-logs-expired.md`

### First Checks

1. Work lifecycle
   - submission not accepted;
   - accepted but work creation delayed;
   - created with no candidates;
   - candidates evaluated but all rejected;
   - assigned/reserved but no command issued;
   - command issued but not acknowledged or executed;
   - physical movement/terminal/cleanup delayed.
2. Robot eligibility
   - charging admission/exit or battery policy;
   - rest/standby policy;
   - current mission, reservation, payload, area, route, or reachability;
   - heartbeat, fault, future-state mismatch, or motion status.
3. Work criteria
   - tote/container ownership;
   - workstation/source/destination/area criteria;
   - map or inventory state;
   - stale reservation or route constraint.
4. Wake and retry
   - work-created event;
   - robot, battery, charge, rest, or fault-state transition;
   - reservation release;
   - periodic poll, retry, or backoff timer;
   - explicit operator/system refresh.
5. Evidence retention
   - missing correlation IDs or state snapshots;
   - unsynchronized UI captures;
   - log rotation before analysis.

### Evidence

Correlate one immutable work generation through:

`submission -> creation -> candidate inventory -> rejection per robot -> assignment/reservation -> command -> acknowledgement -> physical start -> terminal/cleanup`

At each candidate decision record robot ID, task/fault state, battery, charging
and rest state, heartbeat freshness, payload/load state, current mission,
area/reachability, reservations, policy/config revision, predicate results, and
one reason-coded rejection.

For every reevaluation record its generation and wake source. Do not compare a
claimed delay to configured retry/poll intervals until both the start timestamp
and the actual wake timestamp are authoritative.

### Exclusions

- Do not name charging-pile hardware from a charging state alone.
- Do not name scheduler retry/backoff from a roughly similar delay alone.
- Do not name robot motion/future-state faults from historical notifications
  without work-generation correlation.
- Do not name workstation, tote, inventory, route, or map configuration without
  the evaluated criteria.
- Do not call the work lost when it is visibly persisted or later progresses.
- Do not call eventual pickup a fix or proof of healthy behavior.

### Examples

In `c140-pt-0113`, current Feishu revision `183` says A102 went charging before
A101 completed one inbound, A101 then entered a rest area, one work remained,
and A101 moved to receive it about 20 minutes later without developer/tester
action. Original screenshots show:

- A102 in `Charging` with historical orientation/load-sensor future-state
  mismatch warnings;
- A101 in `Production` with historical mover position-deviation warnings;
- one created `TOTE_INBOUND` for `TOTE-H-100005`, `WS001`, `ORPHANAGE`, created
  at `04-29 18:18:40`.

These are the confirmed source/UI observations, not a confirmed causal chain.

In `c140-pt-0113`, the source says logs had been overwritten by May 18. The
screenshots do not identify candidate decisions, assignment/command stages, or
the wake source, so the root cause and fix remain unknown.
