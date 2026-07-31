# M123 Far-end Boot Homing Status Gate

source_set: `m123-pt-0140`
case_count: 1 M123 Mini Pro far-end startup case
status: operational guidance for far-end robots whose application-level homing
finishes but whose per-robot startup chain does not reach dispatch readiness

## Scope

Use this branch when an M123/Mini Pro robot placed near the end farthest from
the feeder is reported as `不回原点`, `初始化`, idle, or not auto-running, and
the logs contain both application-level homing completion and persistent
failure to progress from status `10` to startup-ready status `220`.

The route name is retained for compatibility. The status gate is a downstream
observation and protection boundary, not a confirmed initiating root cause.

## Symptoms

- System-level startup succeeds, but one or more far-end robots remain idle,
  `初始化`, or do not auto-run.
- The case may be described as `不回原点` even when application logs contain
  home END and `handleHomingSuccess`.
- The affected robot remains status `10` and does not complete start-target,
  `preStartPoint`, and `10 -> 220` progression within the same startup cycle.

## Safety Boundary

- Keep the travel corridor clear and E-stop available during reproduction.
- Do not add status `10` to the dispatch-eligible set or bypass the existing
  gate merely to make the robot move.
- A robot that has not completed its startup-position/state chain must remain
  inhibited until the missing stage is understood.

## First Checks

1. Mark one complete cycle from shutdown/init through boot result; never merge
   events across a later shutdown/init.
2. Record startup mode, robot IDs, track, initial position, and whether the
   robot was deliberately placed at the far end.
3. Trace each affected robot through these layers:
   - online/device-health and urgent-stop recovery;
   - home command start and END;
   - `handleHomingSuccess align origin successfully`;
   - current-state handling and `handleGotoTargetPositionWhileStarting`;
   - `arrive preStartPoint`;
   - `status change to :220, prev status: 10`;
   - startup dispatch and load-point movement.
4. Compare with a same-cycle robot that succeeds. Localize the first event
   present in the control and absent in the affected robot.
5. After every `status: 10, validStatus: 20,200,220`, inspect bounded follow-up
   through the cycle boundary. The same line can occur milliseconds before a
   successful `preStartPoint` and `10 -> 220` transition.

## Fault Tree

### Chain stops before home completion

Investigate robot connectivity, urgent-stop recovery, command acceptance,
motor/drive/CAN, DM/origin sensing, physical obstruction, and direction.

### Application says homing succeeded, but startup-target handling is absent

Prioritize:

- far-end coordinate, sensor, direction, physical-motion, or tolerance
  boundary;
- a homing-success predicate that does not prove calibrated physical arrival;
- same-floor pair coordination or state-machine/event ordering;
- delayed/lost robot-state event or communication timing;
- stale state across shutdown/init.

Do not call any branch confirmed without robot-side traces, state semantics,
physical/coordinate evidence, or a code-level causal link.

### Startup-target handling occurs, but `preStartPoint` or `10 -> 220` is absent

Inspect target acknowledgement, position tolerance, event delivery, status
transition ownership, and timeout/error paths before scheduler dispatch.

### `10 -> 220` succeeds, but no mission starts

Leave this branch and diagnose downstream mission generation, station state,
reservation, or dispatch. For shuttle-test partial auto-run with
`FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` and `has single origin point`, use the
dedicated single-origin/test-mission branch.

## Diagnostic Rules

- A home-command END proves command lifecycle, not physical homing.
- `handleHomingSuccess` proves an application predicate/event, not calibrated
  origin travel or complete startup readiness.
- `arrive preStartPoint` plus `10 -> 220` is stronger readiness evidence than
  frontend startup success or homing-success text alone.
- Status `10` at the eligibility check localizes an incomplete chain; it does
  not identify why the chain is incomplete.
- A later success after shutdown/init is a retry, not same-cycle recovery or a
  proven fix.
- System-level `startSystemResult success` does not prove every robot is ready.
- Far-end positions are reproduction conditions/correlations until sensor,
  coordinate, tolerance, and physical-motion evidence establishes causality.
- Compare the first divergent event between failure and success, not isolated
  keyword counts.

## Search Terms

- `logShuttlesPosition`
- `status change to :10, prev status: 0`
- `recover from urgent stop result`
- `handleHomingStart`
- `homingFinishedCommandHandler`
- `handleHomingSuccess align origin successfully`
- `current state`
- `handleGotoTargetPositionWhileStarting`
- `arrive preStartPoint`
- `status: 10, validStatus: 20,200,220`
- `status change to :220, prev status: 10`
- `allShuttleGoToTargetAfterStart`
- `startSystemResult success`
- `TRIGGER_SHUTDOWN_SYSTEM_SUCCESS`
- `begin go to loadPoint`

## Evidence Boundary

The reviewed case establishes this pattern:

- two source-aligned cycles leave named far-end robots at status `10` after
  home-command END and application-level homing success;
- those cycles do not show current-state/start-target handling,
  `arrive preStartPoint`, or `10 -> 220` before shutdown;
- a separate retry cycle does show the complete chain and proceeds normally;
- the evidence does not reveal what changed between failure and retry.

Unknowns include status-code semantics, homing and pre-start predicates,
position/sensor calibration, same-time robot/CAN/MQTT traces, source diff,
deployed build, and a confirmed fix.

## Evidence Needed

- Synchronized application, robot-side, CAN, MQTT, position, sensor, and
  identifiable physical-motion records for one complete startup cycle.
- State-code dictionary and code predicates for homing completion,
  pre-start arrival, status transition, and dispatch eligibility.
- Exact build/config/diff and repeated before/after far-end tests.

## Logs And Files To Inspect

- Application/RCS logs from shutdown/init through per-robot dispatch.
- Robot/NXP logs covering command receipt, state generation, position, origin,
  and pre-start sensors.
- Raw CAN/MQTT records when response or event-delivery timing is disputed.
- Synchronized image/video only when robot IDs, physical travel, and time base
  are visible enough to support a specific observation.

## Likely Causes

These are open branches, not confirmed causes:

- far-end coordinate, direction, sensor, physical-motion, or tolerance edge;
- a homing-success predicate that is weaker than physical/pre-start readiness;
- same-floor coordination or state-machine/event ordering;
- delayed or lost robot-state event across CAN/MQTT/application layers;
- stale state across shutdown/init.

## Exclusion Checks

- Gray UI is not proof of `初始化`; interpret the visible legend and logs.
- `不回原点` wording alone is not a motor, DM, sensor, or mechanical diagnosis.
- Do not exclude physical homing failure solely because
  `handleHomingSuccess` exists.
- Do not call the valid-status check the root cause or weaken it without
  upstream completion proof.
- Do not treat a later retry success as proof of recovery, fix, or gate defect.
- Partial command exchange reduces the likelihood of total offline/discovery
  loss but does not exclude event loss or timing faults.
- Video without readable IDs, synchronized time, and visible travel is context,
  not motion proof.

## Confirmed Examples

- `m123-pt-0140`: two failed startup cycles contain home END and
  application-level homing success but no same-cycle start-target handling,
  `preStartPoint`, or `10 -> 220` before shutdown. A separate retry cycle
  completes the missing stages.

## Unresolved Examples

- `m123-pt-0140`: the initiating physical/software cause and the change between
  the failed and successful cycles remain unknown; no fix is independently
  verified.

## Acceptance Test

On an identified build, repeat multiple starts with robots deliberately placed
at the far end. For each robot, retain synchronized initial position/sensor
state, robot-side and application logs, every startup-chain event, and physical
motion evidence. Pass only when every run reaches `preStartPoint`, `10 -> 220`,
and dispatch without bypassing safety or eligibility checks.

## Specialist Routing

- Start with `robot-motion` for position, physical homing, origin/pre-start
  targets, and motion-state evidence.
- Add `embedded-software` for predicates, state transitions, callbacks, and
  event ordering.
- Add `scheduler-traffic` for the downstream eligibility check and dispatch
  only after upstream progression is reconstructed.
- Use `vision-media` to interpret UI legends and synchronized physical motion;
  unsynchronized media remains supporting context.
