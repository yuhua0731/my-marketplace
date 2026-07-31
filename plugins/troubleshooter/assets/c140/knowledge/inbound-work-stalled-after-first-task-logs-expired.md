# Consecutive Inbound Work Stalls After The First Task

## Symptoms

Use this for OmniFlow/C140 cases where consecutive inbound work is submitted,
one work progresses, another remains in `created` or otherwise does not start,
robots appear to charge/rest, and the remaining work later starts without a
known intervention. It is also the evidence-retention playbook when the event
logs have already rotated.

## Evidence Boundary

- A UI `已创建 Work` item proves persistence in that displayed category. It
  does not prove assignment attempts, candidate starvation, dispatch, loss, or
  retry behavior.
- `Charging`, `Production`, a rest-area position, or physical idleness does not
  prove scheduler eligibility. Preserve the event-time predicate values and
  rejection reason for every robot.
- Recent `Task failed`, `FUTURE_STATE_NOT_MATCH`, load-sensor, orientation, or
  mover-deviation notifications are clues. Bind them to the same work
  generation and scheduler/command result before calling them causal.
- A later autonomous pickup proves eventual progression, not which timer,
  state transition, fault clear, or refresh woke the work.
- If lifecycle logs have expired, root cause remains unknown. Distill the
  reproduction capture plan instead of selecting a plausible branch.

## Fault Tree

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

## Evidence Needed

Correlate one immutable work generation through:

`submission -> creation -> candidate inventory -> rejection per robot -> assignment/reservation -> command -> acknowledgement -> physical start -> terminal/cleanup`

At each candidate decision record robot ID, task/fault state, battery, charging
and rest state, heartbeat freshness, payload/load state, current mission,
area/reachability, reservations, policy/config revision, predicate results, and
one reason-coded rejection.

For every reevaluation record its generation and wake source. Do not compare a
claimed delay to configured retry/poll intervals until both the start timestamp
and the actual wake timestamp are authoritative.

## Logs And Files To Inspect

- RMS/RCS scheduler and work-service logs keyed by work generation, tote,
  workstation, robot, assignment, reservation, dispatch, retry, and terminal.
- Candidate snapshots containing every robot's predicate values and one
  reason-coded rejection.
- Robot event/NXP logs for charging/rest transitions, battery thresholds,
  heartbeat, mission, command/ack, `FUTURE_STATE_NOT_MATCH`, load sensor,
  orientation, `MOVER_MOTOR`, and position deviation.
- Effective scheduler, charging/rest policy, map, inventory, and route config,
  including source, revision, consuming build, and reload time.
- Timestamped topology/work views and synchronized video only as physical/UI
  sequence evidence; keep their clocks and capture windows explicit.

## Diagnostic Rules

- Separate persistence, eligibility, assignment, command, and physical action.
- Define the error surface and time range when a source says robots had no
  error; historical UI warnings may still exist without explaining the stall.
- Bind warnings to work ID/generation, command label, robot, timestamp, and
  scheduler rejection or terminal result.
- Keep tote, work, workstation, source/destination, area, route, inventory, and
  reservation identities on one timeline.
- Compare a failed run with a successful same-site/same-policy run and capture
  the exact scheduler, charging/rest policy, map/config, and software build.
- Close only when the first failed stage, reason, wake behavior, exact deployed
  correction or operational explanation, and repeated second-work completion
  are all proven.

## Likely Causes

These are reproduction branches, not conclusions:

- all candidate robots were temporarily ineligible due to charging, rest,
  mission, reservation, reachability, payload, heartbeat, or fault state;
- work criteria or stale ownership narrowed the candidate set unexpectedly;
- assignment/command handling failed after work creation;
- a robot-state change, reservation release, or periodic retry later woke the
  work.

## Exclusion Checks

- Do not name charging-pile hardware from a charging state alone.
- Do not name scheduler retry/backoff from a roughly similar delay alone.
- Do not name robot motion/future-state faults from historical notifications
  without work-generation correlation.
- Do not name workstation, tote, inventory, route, or map configuration without
  the evaluated criteria.
- Do not call the work lost when it is visibly persisted or later progresses.
- Do not call eventual pickup a fix or proof of healthy behavior.

## Confirmed Examples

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

## Unresolved Examples

In `c140-pt-0113`, the source says logs had been overwritten by May 18. The
screenshots do not identify candidate decisions, assignment/command stages, or
the wake source, so the root cause and fix remain unknown.

## Specialist Routing

- Start with `scheduler-traffic` for work lifecycle, candidate predicates,
  rejection reasons, assignment/reservation, and wake/retry behavior.
- Add `robot-motion` when a position-deviation event is correlated to the same
  work command or physical non-movement.
- Add `embedded-software` for robot command/future-state and charging/rest
  state-machine evidence.
- Add `vision-media` to establish UI or physical sequence boundaries only.

## Recovery Acceptance

- Full lifecycle and per-candidate predicates are captured before rotation.
- The initiating failure and wake source are reason-coded and correlated.
- The effective policy/config/build and any correction are identified.
- Repeated consecutive inbound tests finish both works within the documented
  service bound, with no unexplained created-state interval or stale ownership.
